#!/usr/bin/env python3
"""Full pipeline implementation including apply_changes, duplicates, and fees."""
import sys
import os
import csv
import re
import math
import unicodedata
from typing import List, Tuple, Dict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

# Add repo root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.input import read_config, read_members, read_member_changes, read_discounts
from src.audit import write_audit
from src.data_types import Config, Member, MemberChange, FeeRecord, RejectedChange, AuditLine, DuplicatePair


def round2(val):
    """Round to 2 decimal places, half up."""
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


MEMBER_FIELDS = [
    'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
    'email', 'iban', 'family_id', 'status', 'joined', 'left'
]


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11)."""
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    name = unicodedata.normalize('NFD', name)
    name = ''.join(c for c in name if unicodedata.category(c) != 'Mn')
    name = name.lower()
    name = ''.join(c if c in 'abcdefghijklmnopqrstuvwxyz ' else ' ' for c in name)
    name = re.sub(r' +', ' ', name).strip()
    return name


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]


def get_left_date_at_date(member: Member, changes: List[MemberChange], check_date: date) -> str:
    """Get the member's left date at a specific date, considering all changes."""
    left_date_str = member.left
    for change in changes:
        if change.member_id != member.member_id:
            continue
        if change.field != 'left':
            continue
        try:
            change_date = date.fromisoformat(change.date)
        except (ValueError, TypeError):
            continue
        if change_date <= check_date:
            left_date_str = change.new_value
    return left_date_str


def is_member_at_date(member: Member, changes: List[MemberChange], check_date: date) -> bool:
    """Check if a member is active (joined and not left) on a given date.
    
    A member is active on check_date if:
    - joined <= check_date (joined before or on the date)
    - left > check_date (left after the date, or not left yet)
    """
    try:
        joined = date.fromisoformat(member.joined)
    except (ValueError, TypeError):
        return False

    if joined > check_date:
        return False

    # Check if member has left before or on the check date
    left_str = get_left_date_at_date(member, changes, check_date)
    if left_str:
        try:
            left_date = date.fromisoformat(left_str)
            if left_date <= check_date:
                return False
        except (ValueError, TypeError):
            pass

    return True


def owes_half(member: Member, changes: List[MemberChange], half_start: date, half_end: date) -> bool:
    """Check if a member owes a half-year.
    
    A member owes a half if they are a member on at least one day of that half.
    This means: joined <= half_end AND left > half_start - 1 day
    (i.e., the member hasn't left before the half starts)
    """
    try:
        joined = date.fromisoformat(member.joined)
    except (ValueError, TypeError):
        return False

    if joined > half_end:
        return False

    # Check if member has left before the half starts
    # left > half_start - 1 day means the member is still a member on half_start
    left_str = get_left_date_at_date(member, changes, half_end)
    if left_str:
        try:
            left_date = date.fromisoformat(left_str)
            if left_date < half_start:
                return False
        except (ValueError, TypeError):
            pass

    return True


def apply_changes(
    members: List[Member],
    changes: List[MemberChange],
    today: str,
) -> Tuple[List[Member], List[RejectedChange], List[AuditLine]]:
    """Apply member changes and produce outputs (R-10)."""
    working_members = [Member(
        member_id=m.member_id,
        first_name=m.first_name,
        last_name=m.last_name,
        birth_date=m.birth_date,
        street=m.street,
        zip=m.zip,
        city=m.city,
        email=m.email,
        iban=m.iban,
        family_id=m.family_id,
        status=m.status,
        joined=m.joined,
        left=m.left,
    ) for m in members]

    member_lookup = {m.member_id: m for m in working_members}
    sorted_changes = sorted(changes, key=lambda c: (c.date, c.change_id))

    rejected: List[RejectedChange] = []
    audit_lines: List[AuditLine] = []

    for change in sorted_changes:
        if change.date > today:
            continue

        if change.member_id not in member_lookup:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason='unknown_member',
            ))
            continue

        if change.field == 'member_id' or change.field not in MEMBER_FIELDS:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason='unknown_field',
            ))
            continue

        member = member_lookup[change.member_id]
        old_value = getattr(member, change.field)

        if change.field == 'status':
            member.status = change.new_value
        elif change.field == 'left':
            member.left = change.new_value
        else:
            setattr(member, change.field, change.new_value)

        audit_lines.append(AuditLine(
            date=change.date,
            change_id=change.change_id,
            member_id=change.member_id,
            field=change.field,
            old_value=old_value,
            new_value=change.new_value,
        ))

    return working_members, rejected, audit_lines


def write_members_current(members: List[Member], output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "members_current.csv")
    headers = [
        'member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
        'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'
    ]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for m in members:
            writer.writerow([
                m.member_id, m.first_name, m.last_name, m.birth_date,
                m.street, m.zip, m.city, m.email, m.iban, m.family_id,
                m.status, m.joined, m.left
            ])


def write_rejected_changes(rejected: List[RejectedChange], output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "rejected_changes.csv")
    headers = ['change_id', 'member_id', 'field', 'reason']
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for r in rejected:
            writer.writerow([r.change_id, r.member_id, r.field, r.reason])


def detect_duplicates(members: List[Member]) -> List[DuplicatePair]:
    """Detect probable duplicate members (R-12)."""
    duplicates: List[DuplicatePair] = []
    seen_pairs = set()

    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            m1 = members[i]
            m2 = members[j]

            # Check by email (case-insensitive, not empty)
            if m1.email and m2.email and m1.email.lower() == m2.email.lower():
                mid_a = min(m1.member_id, m2.member_id)
                mid_b = max(m1.member_id, m2.member_id)
                pair_key = (mid_a, mid_b, 'email')
                if pair_key not in seen_pairs:
                    seen_pairs.add(pair_key)
                    duplicates.append(DuplicatePair(
                        member_id_a=mid_a,
                        member_id_b=mid_b,
                        reason='email',
                    ))
                continue

            # Check by name and birth date
            if m1.birth_date == m2.birth_date:
                n1 = normalize_name(f"{m1.first_name} {m1.last_name}")
                n2 = normalize_name(f"{m2.first_name} {m2.last_name}")
                if levenshtein_distance(n1, n2) <= 2:
                    mid_a = min(m1.member_id, m2.member_id)
                    mid_b = max(m1.member_id, m2.member_id)
                    pair_key = (mid_a, mid_b, 'name_birth')
                    if pair_key not in seen_pairs:
                        seen_pairs.add(pair_key)
                        duplicates.append(DuplicatePair(
                            member_id_a=mid_a,
                            member_id_b=mid_b,
                            reason='name_birth',
                        ))

    # Sort by member_id_a, then member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return duplicates


def write_duplicates(duplicates: List[DuplicatePair], output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "duplicates.csv")
    headers = ['member_id_a', 'member_id_b', 'reason']
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for d in duplicates:
            writer.writerow([d.member_id_a, d.member_id_b, d.reason])


def get_status_at_date(member: Member, changes: List[MemberChange], check_date: date) -> str:
    """Get the member's status at a specific date, considering all changes.

    For field=status, the change takes effect from the change date.
    Uses the ORIGINAL status of the member (before any changes are applied).
    """
    status = member.status
    for change in changes:
        if change.member_id != member.member_id:
            continue
        if change.field != 'status':
            continue
        try:
            change_date = date.fromisoformat(change.date)
        except (ValueError, TypeError):
            continue
        if change_date <= check_date:
            status = change.new_value
    return status


def compute_fee_class(member: Member, changes: List[MemberChange], check_date: date) -> str:
    """Compute the fee class for a member on a given day (R-20)."""
    # Get the status at the check date
    status = get_status_at_date(member, changes, check_date)

    # Honorary takes priority
    if status == 'honorary':
        return 'honorary'

    # Youth: under 18 on the check date
    try:
        birth = date.fromisoformat(member.birth_date)
        age = (check_date - birth).days // 365
        if age < 18:
            return 'youth'
    except (ValueError, TypeError):
        pass

    # Student status
    if status == 'student':
        return 'student'

    # Pensioner: status=pensioner or age >= 65
    if status == 'pensioner':
        return 'pensioner'
    try:
        birth = date.fromisoformat(member.birth_date)
        age = (check_date - birth).days // 365
        if age >= 65:
            return 'pensioner'
    except (ValueError, TypeError):
        pass

    return 'adult'


def compute_half_fee(member: Member, config: Config, half: str, changes: List[MemberChange]) -> Tuple[str, float]:
    """Compute the fee for a half-year (R-21).

    A member owes a half if they are a member on at least one day of that half.
    The fee is half the annual fee of the class valid on the FIRST DAY OF THAT HALF
    on which the member is a member.
    """
    year = config.year

    if half == 'H1':
        half_start = date(year, 1, 1)
        half_end = date(year, 6, 30)
    else:  # H2
        half_start = date(year, 7, 1)
        half_end = date(year, 12, 31)

    # Member joined
    try:
        joined = date.fromisoformat(member.joined)
    except (ValueError, TypeError):
        return ('', 0.00)

    # Check if member is present on at least one day of the half
    if joined > half_end:
        return ('', 0.00)

    # Check if member has left before the half starts
    left_str = get_left_date_at_date(member, changes, half_end)
    if left_str:
        try:
            left_date = date.fromisoformat(left_str)
            if left_date < half_start:
                return ('', 0.00)
        except (ValueError, TypeError):
            pass

    # Find the first day of the half on which the member is a member
    first_day = max(joined, half_start)

    # Compute the class on that first day
    class_on_first_day = compute_fee_class(member, changes, first_day)

    # Fee is half the annual fee of that class
    annual_fee = config.fees.get(class_on_first_day, 0)
    half_fee = round2(annual_fee / 2.0)

    return (class_on_first_day, half_fee)


def compute_fees(
    members: List[Member],
    config: Config,
    discounts: List[dict],
    changes: List[MemberChange],
) -> Tuple[List[FeeRecord], List[FeeRecord]]:
    """Compute all fees (R-20, R-21, R-22, R-23)."""
    today = date.fromisoformat(config.today)
    year = config.year

    # Build discount lookup: member_id -> {year: percent}
    discount_map: Dict[str, Dict[int, float]] = {}
    for d in discounts:
        mid = d['member_id']
        yr = d['year']
        pct = d['percent']
        if mid not in discount_map:
            discount_map[mid] = {}
        discount_map[mid][yr] = pct

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    # Compute fees before family reduction
    fees_before: List[FeeRecord] = []

    for m in members:
        # Check if member has joined by end of year
        try:
            joined = date.fromisoformat(m.joined)
            if joined > date(year, 12, 31):
                continue
        except (ValueError, TypeError):
            continue

        # Check if member owes at least one half
        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)

        owes_h1 = owes_half(m, changes, h1_start, h1_end)
        owes_h2 = owes_half(m, changes, h2_start, h2_end)

        if not owes_h1 and not owes_h2:
            continue

        # Compute H1 and H2 fees
        h1_class, h1_fee = compute_half_fee(m, config, 'H1', changes)
        h2_class, h2_fee = compute_half_fee(m, config, 'H2', changes)

        # If half is not owed, class and fee should be empty/0
        if not owes_h1:
            h1_class = ''
            h1_fee = 0.00
        if not owes_h2:
            h2_class = ''
            h2_fee = 0.00

        total_fee = h1_fee + h2_fee

        # Get discount
        discount_pct = 0.0
        if m.member_id in discount_map and year in discount_map[m.member_id]:
            discount_pct = discount_map[m.member_id][year]

        discount_amount = round2(total_fee * discount_pct / 100.0)
        fee_after_discount = round2(total_fee - discount_amount)

        fees_before.append(FeeRecord(
            member_id=m.member_id,
            year=year,
            class_h1=h1_class,
            class_h2=h2_class,
            fee_h1=h1_fee,
            fee_h2=h2_fee,
            discount=discount_amount,
            family_reduction=0.0,
            fee=fee_after_discount,
        ))

    # Family cap (R-23)
    # Group by family_id (non-empty only)
    family_groups: Dict[str, List[FeeRecord]] = {}
    for fr in fees_before:
        m = member_lookup.get(fr.member_id)
        if m and m.family_id:
            fid = m.family_id
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(fr)

    # Apply family cap
    final_fees: List[FeeRecord] = list(fees_before)
    for fid, records in family_groups.items():
        # Filter out honorary members (they count as 0)
        non_honorary = [r for r in records if r.member_id in member_lookup
                       and member_lookup[r.member_id].status != 'honorary']

        if not non_honorary:
            continue

        total_family_fee = sum(r.fee for r in non_honorary)
        cap = config.family_cap

        if total_family_fee <= cap:
            continue

        # Need to reduce
        reduction_needed = round2(total_family_fee - cap)

        # Sort by youngest first (latest birth date, then higher member_id first)
        def sort_key(r):
            m = member_lookup[r.member_id]
            try:
                birth = date.fromisoformat(m.birth_date)
            except (ValueError, TypeError):
                birth = date.min
            return (-birth.toordinal(), -int(r.member_id[1:]))

        non_honorary.sort(key=sort_key)

        # Reduce each member's fee, at most to 0
        remaining = reduction_needed
        for r in non_honorary:
            if remaining <= 0:
                break
            can_reduce = r.fee  # can reduce at most to 0
            actual_reduction = min(can_reduce, remaining)
            actual_reduction = round2(actual_reduction)
            r.family_reduction = actual_reduction
            r.fee = round2(r.fee - actual_reduction)
            remaining = round2(remaining - actual_reduction)

    # Sort by member_id
    final_fees.sort(key=lambda r: r.member_id)

    return fees_before, final_fees


def write_fees(fees: List[FeeRecord], output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "fees.csv")
    headers = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
               'discount', 'family_reduction', 'fee']
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for fr in fees:
            writer.writerow([
                fr.member_id, fr.year, fr.class_h1, fr.class_h2,
                f"{fr.fee_h1:.2f}", f"{fr.fee_h2:.2f}",
                f"{fr.discount:.2f}", f"{fr.family_reduction:.2f}",
                f"{fr.fee:.2f}"
            ])


def main():
    if len(sys.argv) < 3:
        print("Usage: python run_pipeline.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    os.makedirs(output_dir, exist_ok=True)

    config = read_config(input_dir)
    members = read_members(input_dir)
    changes = read_member_changes(input_dir)
    discounts = read_discounts(input_dir)

    # Step 1: Apply member changes
    updated_members, rejected, audit_lines = apply_changes(members, changes, config.today)
    write_members_current(updated_members, output_dir)
    write_rejected_changes(rejected, output_dir)

    # Step 2: Detect duplicates
    duplicates = detect_duplicates(updated_members)
    write_duplicates(duplicates, output_dir)

    # Step 3: Audit log
    write_audit(audit_lines, output_dir)

    # Step 4: Compute fees using ORIGINAL members (before changes) for correct date-based status
    _, final_fees = compute_fees(members, config, discounts, changes)
    write_fees(final_fees, output_dir)


if __name__ == "__main__":
    main()
