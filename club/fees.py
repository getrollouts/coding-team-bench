"""
Fee computation (T04).
"""
import math
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Tuple, Optional

from club.data import Member, Fee, Discount, Change


def round_half_up(value: float) -> float:
    """Round a float to 2 decimals using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def compute_fees(original_members: List[Member], updated_members: List[Member],
                 config, discounts: List[Discount], changes: List[Change] = None) -> List[Fee]:
    """Compute yearly fees for all members (R-20 to R-23, F-10).

    original_members: the original members (before changes) - used for status on specific dates
    updated_members: the members after changes - used for left/joined/family_id/etc.
    config: configuration
    discounts: discount list
    changes: the original changes (used to determine status on specific dates)
    """
    from collections import defaultdict

    year = config.year
    fees_map = config.fees
    family_cap = config.family_cap

    # Build lookup: member_id -> updated member
    updated_lookup = {m.member_id: m for m in updated_members}

    # Build discount lookup: (member_id, year) -> percent
    discount_lookup = {}
    for d in discounts:
        discount_lookup[(d.member_id, d.year)] = d.percent

    # Collect status changes per member_id
    status_changes = defaultdict(list)
    if changes:
        for c in changes:
            if c.field == 'status' and c.new_value:
                status_changes[c.member_id].append((date.fromisoformat(c.date), c.new_value))

    # Sort status changes by date for each member
    for mid in status_changes:
        status_changes[mid].sort(key=lambda x: x[0])

    # First half: 01-01 to 06-30, Second half: 07-01 to 12-31
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    results = []

    for member in original_members:
        mid = member.member_id
        # Use updated member for left/joined/family_id/etc.
        updated = updated_lookup.get(mid, member)
        joined = date.fromisoformat(updated.joined)
        left = date.fromisoformat(updated.left) if updated.left else None
        family_id = updated.family_id
        birth_date = date.fromisoformat(updated.birth_date)

        # Check H1: member owes H1 if they are a member on at least one day of H1
        owes_h1 = joined <= h1_end and (left is None or left >= h1_start)
        # Check H2: member owes H2 if they are a member on at least one day of H2
        owes_h2 = joined <= h2_end and (left is None or left >= h2_start)

        # Skip members who owe nothing
        if not owes_h1 and not owes_h2:
            continue

        # Get status changes for this member
        member_status_changes = status_changes.get(mid, [])

        # Determine the first day of the half the member is a member
        if owes_h1:
            first_day_h1 = max(joined, h1_start)
            class_h1 = _get_fee_class(member, first_day_h1.isoformat(), member_status_changes)
        else:
            class_h1 = ''

        if owes_h2:
            first_day_h2 = max(joined, h2_start)
            class_h2 = _get_fee_class(member, first_day_h2.isoformat(), member_status_changes)
        else:
            class_h2 = ''

        # Calculate half fees
        if class_h1:
            annual_fee_h1 = fees_map.get(class_h1, 0)
            fee_h1 = round_half_up(annual_fee_h1 / 2)
        else:
            fee_h1 = 0.00

        if class_h2:
            annual_fee_h2 = fees_map.get(class_h2, 0)
            fee_h2 = round_half_up(annual_fee_h2 / 2)
        else:
            fee_h2 = 0.00

        total_fee = round_half_up(fee_h1 + fee_h2)

        # Apply discount (R-22)
        key = (mid, year)
        if key in discount_lookup:
            percent = discount_lookup[key]
            discount = round_half_up(total_fee * percent / 100)
        else:
            discount = 0.00

        fee_after_discount = round_half_up(total_fee - discount)

        # Store intermediate data for family cap processing
        results.append({
            'member_id': mid,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.00,
            'fee': fee_after_discount,
            'birth_date': updated.birth_date,
            'family_id': family_id,
            'fee_after_discount': fee_after_discount,
            # Track if the member's fee is 0 due to honorary status on the fee date
            # A member is "honorary for cap purposes" if their fee is 0 and it's because
            # they are honorary on the fee date (class_h1 == 'honorary' and class_h2 == 'honorary')
            'is_honorary': class_h1 == 'honorary' and class_h2 == 'honorary',
        })

    # Apply family cap (R-23)
    families = defaultdict(list)
    for r in results:
        if r['family_id']:
            families[r['family_id']].append(r)

    for family_id, family_members in families.items():
        # Honorary members count as 0 - exclude them from the cap calculation
        # A member is honorary for cap purposes if their fee is 0 due to honorary status on the fee date
        non_honorary = [r for r in family_members if not r['is_honorary']]
        if not non_honorary:
            continue

        total = sum(r['fee_after_discount'] for r in non_honorary)

        if total > family_cap:
            # Sort by youngest first (latest birth_date), ties: higher member_id first
            non_honorary.sort(key=lambda r: (r['birth_date'], r['member_id']), reverse=True)

            remaining_reduction = round_half_up(total - family_cap)

            for r in non_honorary:
                if remaining_reduction <= 0:
                    break
                # Reduce at most to 0
                max_reduction = r['fee_after_discount']
                actual_reduction = min(max_reduction, remaining_reduction)
                actual_reduction = round_half_up(actual_reduction)
                r['family_reduction'] = actual_reduction
                r['fee'] = round_half_up(r['fee'] - actual_reduction)
                remaining_reduction = round_half_up(remaining_reduction - actual_reduction)

    # Build final Fee objects, sorted by member_id
    final_fees = []
    for r in results:
        fee = Fee(
            member_id=r['member_id'],
            year=r['year'],
            class_h1=r['class_h1'],
            class_h2=r['class_h2'],
            fee_h1=r['fee_h1'],
            fee_h2=r['fee_h2'],
            discount=r['discount'],
            family_reduction=r['family_reduction'],
            fee=r['fee'],
        )
        final_fees.append(fee)

    # Sort by member_id ascending
    final_fees.sort(key=lambda f: f.member_id)

    return final_fees


def _get_fee_class(member: Member, date_str: str, status_changes: list) -> str:
    """Determine the fee class for a member on a given date (R-20)."""
    return _get_fee_class_internal(member, date_str, status_changes)


def _get_fee_class_internal(member: Member, date_str: str, status_changes: list) -> str:
    """Determine the fee class for a member on a given date (R-20)."""
    birth_date = date.fromisoformat(member.birth_date)
    check_date = date.fromisoformat(date_str)

    # Calculate age on the check date
    age = check_date.year - birth_date.year
    if (check_date.month, check_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    # Determine the status on the check date
    status = _get_status_on_date(member, date_str, status_changes)

    if status == 'honorary':
        return 'honorary'
    elif age < 18:
        return 'youth'
    elif status == 'student':
        return 'student'
    elif status == 'pensioner' or age >= 65:
        return 'pensioner'
    else:
        return 'adult'


def _get_status_on_date(member: Member, date_str: str, status_changes: list) -> str:
    """Determine the status of a member on a given date.

    status_changes is a list of (date, new_status) tuples for status changes,
    sorted by date. The member.status is the ORIGINAL status before any changes.

    To find the status on a date:
    1. Find the latest status change on or before the date -> that's the status
    2. If no status changes on or before the date, the status is the original status
    """
    check_date = date.fromisoformat(date_str)

    # Find the latest status change on or before check_date
    latest_change = None
    for change_date, new_status in status_changes:
        if change_date <= check_date:
            latest_change = (change_date, new_status)

    if latest_change:
        return latest_change[1]
    else:
        # No status changes on or before check_date
        # The status is the original status
        return member.status
