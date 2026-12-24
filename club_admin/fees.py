"""Fee computation: half-year fees, discounts, family cap.

Tickets: T05 (fee class, half-year), T06 (discounts, family cap).

All business logic is implemented by the respective ticket developers.
This module provides the function signatures and stubs.
"""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from datetime import date
from typing import List, Dict, Tuple, Optional, Any
from .data_types import Member, FeeRecord, Discount, Change


def round_half_up(value: float) -> str:
    """Round a float to 2 decimal places using half-up rounding (R-01).

    Args:
        value: The value to round.

    Returns:
        String representation with exactly 2 decimal places.
    """
    d = Decimal(str(value))
    rounded = d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return str(rounded)


def _calculate_age(birth_date_str: str, on_date_str: str) -> int:
    """Calculate age in years on a given date.

    Age changes on the birthday. A member born 2008-03-10 is 18 from 2026-03-10.

    Args:
        birth_date_str: Birth date as YYYY-MM-DD.
        on_date_str: Date as YYYY-MM-DD.

    Returns:
        Age in completed years.
    """
    birth_date = date.fromisoformat(birth_date_str)
    on_date = date.fromisoformat(on_date_str)
    age = on_date.year - birth_date.year
    # Subtract 1 if birthday hasn't occurred yet in the year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def _get_status_at_date(member: Member, on_date_str: str, changes: List[Change]) -> str:
    """Get the status of a member on a specific date, considering changes.

    Args:
        member: The member object.
        on_date_str: Date as YYYY-MM-DD.
        changes: List of changes for this member.

    Returns:
        The status of the member on the given date.
    """
    on_date = date.fromisoformat(on_date_str)

    # Get the original status (saved by apply_changes)
    original_status = getattr(member, '_original_status', member.status)

    # Get all status changes for this member, sorted by date
    status_changes = [
        c for c in changes
        if c.member_id == member.member_id and c.field == 'status'
    ]
    status_changes.sort(key=lambda c: (c.date, c.change_id))

    # Start with original status and apply changes up to the target date
    current_status = original_status
    for change in status_changes:
        change_date = date.fromisoformat(change.date)
        if change_date <= on_date:
            current_status = change.new_value
        else:
            break

    return current_status


def determine_fee_class_at_date(
    member: Member,
    date_str: str,
) -> str:
    """Determine the fee class for a member on a given date (R-20).

    Args:
        member: The member object (with changes applied).
        date_str: Date as YYYY-MM-DD.

    Returns:
        Fee class: 'honorary', 'youth', 'student', 'pensioner', or 'adult'.

    Implemented by: T05
    """
    status = member.status
    age = _calculate_age(member.birth_date, date_str)

    # R-20 priority order:
    # 1. honorary if status is honorary
    if status == 'honorary':
        return 'honorary'
    # 2. youth if < 18 on that day
    if age < 18:
        return 'youth'
    # 3. student if status is student
    if status == 'student':
        return 'student'
    # 4. pensioner if status is pensioner or age >= 65
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    # 5. else adult
    return 'adult'


def member_owes_half(member: Member, half: str, year: int) -> bool:
    """Check if a member owes a half-year fee (R-21).

    A member owes a half if they are a member on at least one day of that half.
    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.

    Args:
        member: The current member object (with changes applied).
        half: 'H1' or 'H2'.
        year: The year.

    Returns:
        True if the member owes this half.

    Implemented by: T05
    """
    joined = date.fromisoformat(member.joined)

    # Determine half period
    if half == 'H1':
        half_start = date(year, 1, 1)
        half_end = date(year, 6, 30)
    else:  # H2
        half_start = date(year, 7, 1)
        half_end = date(year, 12, 31)

    # Member is present from joined to left (inclusive)
    # Empty left means still a member (use a far future date)
    if member.left:
        left = date.fromisoformat(member.left)
        member_end = left
    else:
        member_end = date(9999, 12, 31)

    # Check if member period overlaps with half period
    # Overlap exists if: joined <= half_end AND member_end >= half_start
    return joined <= half_end and member_end >= half_start


def compute_fees(
    members: List[Member],
    config_fees: Dict[str, int],
    year: int,
    discounts: List[Discount],
    family_cap: float,
    changes: Optional[List[Change]] = None,
) -> List[FeeRecord]:
    """Compute fees for all members who owe at least one half (R-20, R-21, R-22, R-23).

    Args:
        members: Current member list (with changes applied).
        config_fees: Fee table from config (adult, youth, student, pensioner, honorary).
        year: The billing year.
        discounts: List of discount records.
        family_cap: Maximum total fee per family.
        changes: Optional list of changes to reconstruct status on specific dates.

    Returns:
        List of FeeRecord objects.

    Implemented by: T05, T06
    """
    if changes is None:
        changes = []

    # Determine half periods
    h1_start = date(year, 1, 1)
    h2_start = date(year, 7, 1)

    # First pass: compute fee_h1, fee_h2, class_h1, class_h2 for each member
    member_records = []  # list of dicts with intermediate data

    for member in members:
        # Check if member owes H1
        owes_h1 = member_owes_half(member, 'H1', year)
        owes_h2 = member_owes_half(member, 'H2', year)

        # Only include members who owe at least one half
        if not owes_h1 and not owes_h2:
            continue

        # Determine fee class and fee for each half
        if owes_h1:
            # Find the first day of H1 that the member is a member
            member_joined = date.fromisoformat(member.joined)
            if member_joined > h1_start:
                first_day_h1 = member_joined
            else:
                first_day_h1 = h1_start

            # Get the status on the specific date, considering changes
            status_h1 = _get_status_at_date(member, first_day_h1.isoformat(), changes)
            # Temporarily modify member.status for determine_fee_class_at_date
            original_status = member.status
            member.status = status_h1
            class_h1 = determine_fee_class_at_date(member, first_day_h1.isoformat())
            member.status = original_status
            fee_h1 = round_half_up(config_fees[class_h1] / 2)
        else:
            class_h1 = ''
            fee_h1 = '0.00'

        if owes_h2:
            # Find the first day of H2 that the member is a member
            member_joined = date.fromisoformat(member.joined)
            if member_joined > h2_start:
                first_day_h2 = member_joined
            else:
                first_day_h2 = h2_start

            # Get the status on the specific date, considering changes
            status_h2 = _get_status_at_date(member, first_day_h2.isoformat(), changes)
            original_status = member.status
            member.status = status_h2
            class_h2 = determine_fee_class_at_date(member, first_day_h2.isoformat())
            member.status = original_status
            fee_h2 = round_half_up(config_fees[class_h2] / 2)
        else:
            class_h2 = ''
            fee_h2 = '0.00'

        member_records.append({
            'member': member,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'owes_h1': owes_h1,
            'owes_h2': owes_h2,
            'discount': '0.00',
            'family_reduction': '0.00',
        })

    # R-22: Apply discounts
    # Build a lookup for discounts: member_id -> list of Discount
    discount_lookup = {}
    for d in discounts:
        if d.member_id not in discount_lookup:
            discount_lookup[d.member_id] = []
        discount_lookup[d.member_id].append(d)

    for rec in member_records:
        member = rec['member']
        member_id = member.member_id

        # Check if there's a discount for this member and year
        if member_id in discount_lookup:
            for d in discount_lookup[member_id]:
                if d.year == year:
                    # year_fee = sum of both halves
                    year_fee = float(rec['fee_h1']) + float(rec['fee_h2'])
                    # discount = year_fee * percent / 100, rounded per R-01
                    discount_amount = round_half_up(year_fee * d.percent / 100.0)
                    rec['discount'] = discount_amount
                    break

    # R-23: Family cap
    # Group members by family_id
    family_groups = {}
    for rec in member_records:
        member = rec['member']
        family_id = member.family_id
        if family_id:  # non-empty family_id
            if family_id not in family_groups:
                family_groups[family_id] = []
            family_groups[family_id].append(rec)

    for family_id, group in family_groups.items():
        # Calculate total fee before family reduction
        # fee after discount = fee_h1 + fee_h2 - discount
        # Honorary members count with 0
        total_fee = 0.0
        for rec in group:
            member = rec['member']
            if member.status == 'honorary':
                # Honorary members count with 0
                rec['effective_fee'] = 0.0
            else:
                rec['effective_fee'] = float(rec['fee_h1']) + float(rec['fee_h2']) - float(rec['discount'])
            total_fee += rec['effective_fee']

        if total_fee > family_cap:
            # Need to reduce fees
            # Sort by birth date descending (youngest first), then by member_id descending
            group.sort(key=lambda r: (r['member'].birth_date, r['member'].member_id), reverse=True)

            remaining = total_fee - family_cap
            for rec in group:
                if remaining <= 0:
                    break
                member = rec['member']
                if member.status == 'honorary':
                    # Honorary members have 0 fee, nothing to reduce
                    continue

                effective = rec['effective_fee']
                reduction = min(remaining, effective)
                rec['family_reduction'] = round_half_up(reduction)
                remaining -= reduction

            # Any remaining members that weren't touched still have 0.00 from init
        # else: all members already have family_reduction = '0.00' from init

    # Build final FeeRecord list
    records = []
    for rec in member_records:
        member = rec['member']
        fee_h1 = rec['fee_h1']
        fee_h2 = rec['fee_h2']
        discount = rec['discount']
        family_reduction = rec['family_reduction']

        # fee = fee_h1 + fee_h2 - discount - family_reduction
        fee = round_half_up(float(fee_h1) + float(fee_h2) - float(discount) - float(family_reduction))

        record = FeeRecord(
            member_id=member.member_id,
            year=year,
            class_h1=rec['class_h1'],
            class_h2=rec['class_h2'],
            fee_h1=fee_h1,
            fee_h2=fee_h2,
            discount=discount,
            family_reduction=family_reduction,
            fee=fee,
        )
        records.append(record)

    # Sort by member_id (R-02)
    records.sort(key=lambda r: r.member_id)

    return records
