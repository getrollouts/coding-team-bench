"""Fee computation (F-10)."""
import csv
import os
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Tuple
from clubadmin.data_types import Member, Config, FeeRecord, MemberChange


def _round2(value: float) -> float:
    """Round a value to 2 decimal places, half up (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _age_on_date(birth_date: str, date: str) -> int:
    """Calculate age in years on a given date.

    Age changes on the birthday: a member born 2008-03-10 is 18 from 2026-03-10.

    Args:
        birth_date: Birth date as YYYY-MM-DD.
        date: Date as YYYY-MM-DD.

    Returns:
        Age in years.
    """
    by, bm, bd = map(int, birth_date.split('-'))
    dy, dm, dd = map(int, date.split('-'))
    age = dy - by
    if (dm, dd) < (bm, bd):
        age -= 1
    return age


def _get_status_on_date(original_status: str, changes: List[MemberChange], member_id: str, date: str) -> str:
    """Get the status of a member on a specific date, considering changes.

    Args:
        original_status: The member's original status from members.csv.
        changes: List of MemberChange objects.
        member_id: Member ID.
        date: The date to check (YYYY-MM-DD).

    Returns:
        The status on that date.
    """
    # Find all status changes for this member with date <= the target date
    status_changes = []
    for c in changes:
        if c.member_id == member_id and c.field == 'status':
            if c.date <= date:
                status_changes.append(c)
    # Sort by date, then change_id
    status_changes.sort(key=lambda c: (c.date, c.change_id))
    if status_changes:
        return status_changes[-1].new_value
    # No status changes before this date, use original status
    return original_status


def compute_fee_class(birth_date: str, status: str, date: str) -> str:
    """Determine fee class for a member on a given day (R-20).

    Args:
        birth_date: Member's birth date (YYYY-MM-DD).
        status: Member's status on that day.
        date: The date to check (YYYY-MM-DD).

    Returns:
        Fee class: honorary, youth, student, pensioner, or adult.
    """
    if status == 'honorary':
        return 'honorary'
    age = _age_on_date(birth_date, date)
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def compute_half_fee(
    member: Member,
    config: Config,
    half: str,
    changes: List[MemberChange],
    original_statuses: Dict[str, str],
) -> tuple:
    """Compute fee for a half-year.

    Args:
        member: The Member object (from members_current after applying changes).
        config: Program configuration.
        half: 'H1' or 'H2'.
        changes: List of MemberChange objects.
        original_statuses: Map from member_id to original status from members.csv.

    Returns:
        Tuple of (class, fee) or ('', 0.0) if not owed.
    """
    year = config.year
    if half == 'H1':
        half_start = f'{year}-01-01'
        half_end = f'{year}-06-30'
    else:
        half_start = f'{year}-07-01'
        half_end = f'{year}-12-31'

    joined = member.joined
    left = member.left

    # A member is a member from joined to left (inclusive), empty left = still a member
    effective_start = max(joined, half_start)
    if left:
        effective_end = min(left, half_end)
    else:
        effective_end = half_end

    # Check if the member is actually a member during this half
    if effective_start > effective_end:
        return ('', 0.0)

    # The fee class is determined on the first day of the half the member is a member
    first_day = effective_start

    # Get the original status
    original_status = original_statuses.get(member.member_id, member.status)

    # Get the status on the first day (considering changes)
    status = _get_status_on_date(original_status, changes, member.member_id, first_day)

    fee_class = compute_fee_class(member.birth_date, status, first_day)

    # Get the annual fee for this class
    annual_fee = config.fees.get(fee_class, 0)
    half_fee = _round2(annual_fee / 2.0)

    return (fee_class, half_fee)


def apply_discount(
    fee: float,
    discounts: List[Dict[str, str]],
    member_id: str,
    year: int,
) -> float:
    """Apply discount from discounts.csv (R-22).

    Args:
        fee: The fee before discount (total year fee = fee_h1 + fee_h2).
        discounts: List of discount records.
        member_id: Member ID.
        year: The billed year.

    Returns:
        Discounted fee.
    """
    for d in discounts:
        if d.get('member_id') == member_id and d.get('year') == str(year):
            percent = float(d.get('percent', 0))
            discount_amount = _round2(fee * percent / 100.0)
            return _round2(fee - discount_amount)
    return fee


def _compute_discount_amount(
    fee: float,
    discounts: List[Dict[str, str]],
    member_id: str,
    year: int,
) -> float:
    """Compute the discount amount for a member."""
    for d in discounts:
        if d.get('member_id') == member_id and d.get('year') == str(year):
            percent = float(d.get('percent', 0))
            return _round2(fee * percent / 100.0)
    return 0.0


def apply_family_cap(
    fee_records: List[FeeRecord],
    config: Config,
    members: List[Member],
) -> List[FeeRecord]:
    """Apply family cap (R-23).

    Args:
        fee_records: List of FeeRecord objects before family cap.
        config: Program configuration.
        members: List of Member objects (to get family_id).

    Returns:
        List of FeeRecord objects after family cap application.
    """
    family_cap = config.family_cap

    # Build a map from member_id to index in fee_records
    member_to_idx: Dict[str, int] = {}
    for i, fr in enumerate(fee_records):
        member_to_idx[fr.member_id] = i

    # Build a map from member_id to Member
    member_map: Dict[str, Member] = {m.member_id: m for m in members}

    # Group by family_id
    family_groups: Dict[str, List[str]] = {}  # family_id -> list of member_ids
    for m in members:
        fid = m.family_id
        if fid and m.member_id in member_to_idx:
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(m.member_id)

    # Apply family cap per family
    for fid, member_ids in family_groups.items():
        # Compute total fee (after discount) for all members in this family
        # Honorary members count with 0
        total_fee = 0.0
        member_fees: Dict[str, float] = {}
        for mid in member_ids:
            fr = fee_records[member_to_idx[mid]]
            # fee_after_discount = fee_h1 + fee_h2 - discount
            member_fee = _round2(fr.fee_h1 + fr.fee_h2 - fr.discount)
            # Honorary members count with 0
            if fr.class_h1 == 'honorary' and fr.class_h2 == 'honorary':
                member_fee = 0.0
            member_fees[mid] = member_fee
            total_fee += member_fee

        if total_fee > family_cap:
            excess = _round2(total_fee - family_cap)

            # Sort members: youngest first (latest birth date), then higher member_id first
            sorted_ids = sorted(
                member_ids,
                key=lambda mid: (member_map[mid].birth_date, int(member_map[mid].member_id[1:])),
                reverse=True
            )

            remaining_excess = excess
            for mid in sorted_ids:
                if remaining_excess <= 0:
                    break
                fr = fee_records[member_to_idx[mid]]
                member_fee = member_fees[mid]
                reduction = min(member_fee, remaining_excess)
                reduction = _round2(reduction)
                fr.family_reduction = _round2(fr.family_reduction + reduction)
                remaining_excess = _round2(remaining_excess - reduction)

    return fee_records


def compute_fees(
    members: List[Member],
    config: Config,
    discounts: List[Dict[str, str]],
    changes: List[MemberChange] = None,
    original_members: List[Member] = None,
) -> List[FeeRecord]:
    """Compute fees for all members.

    Args:
        members: List of Member objects (from members_current after applying changes).
        config: Program configuration.
        discounts: List of discount records.
        changes: List of MemberChange objects (for status determination on specific dates).
        original_members: Original members list (to get original statuses).

    Returns:
        List of FeeRecord objects.
    """
    year = config.year
    if changes is None:
        changes = []

    # Build original statuses map
    original_statuses: Dict[str, str] = {}
    if original_members:
        for m in original_members:
            original_statuses[m.member_id] = m.status

    # Compute half fees for all members
    records = []
    for m in members:
        class_h1, fee_h1 = compute_half_fee(m, config, 'H1', changes, original_statuses)
        class_h2, fee_h2 = compute_half_fee(m, config, 'H2', changes, original_statuses)

        # Total before discount
        total_before_discount = _round2(fee_h1 + fee_h2)

        # Compute discount amount
        discount_amount = _compute_discount_amount(
            total_before_discount, discounts, m.member_id, year
        )

        # Only include members who owe at least one half, or are honorary
        is_honorary = (class_h1 == 'honorary' or class_h2 == 'honorary')
        if fee_h1 == 0.0 and fee_h2 == 0.0 and not is_honorary:
            continue

        records.append(FeeRecord(
            member_id=m.member_id,
            year=year,
            class_h1=class_h1,
            class_h2=class_h2,
            fee_h1=fee_h1,
            fee_h2=fee_h2,
            discount=discount_amount,
            family_reduction=0.0,
            fee=0.0,
        ))

    # Apply family cap
    apply_family_cap(records, config, members)

    # Compute final fee: fee = fee_h1 + fee_h2 - discount - family_reduction
    for fr in records:
        fr.fee = _round2(fr.fee_h1 + fr.fee_h2 - fr.discount - fr.family_reduction)

    return records


def write_fees(
    fee_records: List[FeeRecord],
    output_dir: str,
) -> None:
    """Write fees.csv to output_dir.

    Args:
        fee_records: List of FeeRecord objects.
        output_dir: Path to the output directory.
    """
    output_path = os.path.join(output_dir, 'fees.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'year', 'class_h1', 'class_h2',
                         'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
        for fr in sorted(fee_records, key=lambda r: r.member_id):
            writer.writerow([
                fr.member_id,
                fr.year,
                fr.class_h1,
                fr.class_h2,
                f"{fr.fee_h1:.2f}",
                f"{fr.fee_h2:.2f}",
                f"{fr.discount:.2f}",
                f"{fr.family_reduction:.2f}",
                f"{fr.fee:.2f}",
            ])
