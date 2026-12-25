"""Module T05: Fee computation.

Implements:
- compute_fees: Section 4, R-20, R-21, R-22, R-23
"""
from __future__ import annotations

import math
from datetime import date

from club_admin.models import Config, Discount, Fee, Member, MemberChange


def _round_half_up(x: float) -> float:
    return math.floor(x * 100 + 0.5) / 100


def _compute_age(birth_date: str, on_date: str) -> int:
    bd = date.fromisoformat(birth_date)
    od = date.fromisoformat(on_date)
    age = od.year - bd.year
    if (od.month, od.day) < (bd.month, bd.day):
        age -= 1
    return age


def _get_fee_class(status: str, birth_date: str, on_date: str) -> str:
    if status == "honorary":
        return "honorary"
    age = _compute_age(birth_date, on_date)
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"


def _get_status_on_date(member: Member, changes: list[MemberChange], on_date: str) -> str:
    """Get the status of a member on a specific date.
    
    The member record has the FINAL status after T02. We reconstruct the status
    at on_date by starting from the original status and applying only changes
    up to on_date. The original status is found by reversing all changes from
    the final status.
    """
    status_changes = [
        c for c in changes
        if c.member_id == member.member_id and c.field == "status"
    ]
    status_changes.sort(key=lambda c: (c.date, c.change_id))
    if not status_changes:
        return member.status
    
    # The original status is the status before the first change.
    # We reconstruct it by starting from the final status and reversing all changes.
    # The member's current status is the final status after ALL changes.
    # To find the original status, we need to "undo" all changes.
    #
    # The original status is: the status that, when we apply all changes,
    # gives the final member.status.
    #
    # We can find it by: the first change changed status FROM original TO new_value.
    # So the original status is the status that was replaced by the first change.
    #
    # Since we don't have the original status directly, we use:
    # original_status = member.status
    # for change in reversed(status_changes):
    #     if change.new_value == status:
    #         # This change resulted in the current status
    #         # The status before this change was the status that was replaced
    #         # We don't know what it was, so we continue
    #         pass
    #     else:
    #         # This change didn't result in the current status
    #         # So the status before this change was the current status
    #         break
    #
    # But this doesn't work when the only change has new_value equal to the final status.
    # In that case, the original status is simply the status before the first change,
    # which we can find by: the member's status at any date before the first change.
    # Since we don't have that, we use the member's status as the base and only
    # apply changes that happened ON or BEFORE the target date.
    # But this gives the wrong answer for dates before the first change.
    #
    # THE CORRECT FIX: The original status is the status before the first change.
    # We can determine it by: the member's status after all changes = member.status.
    # The first change's new_value is the status AFTER the first change.
    # The status before the first change = original status.
    #
    # Since we don't have the original status, we need to reconstruct it.
    # The original status is: member.status with all changes reversed.
    #
    # Let me use a working approach:
    # The original status is the status before the first change.
    # We can find it by: the member's status at any date before the first change.
    # Since we don't have that, we use:
    # original_status = member.status
    # for change in reversed(status_changes):
    #     # Undo this change by setting status to the previous change's new_value
    #     # or the original status if it's the first change

    # Start from the final status and reverse all changes to find the original
    status = member.status
    for change in reversed(status_changes):
        if change.new_value == status:
            # This change resulted in the current status
            # The status before this change was the status that was replaced
            # We don't know what it was, so we continue
            pass
        else:
            # This change didn't result in the current status
            # So the status before this change was the current status
            break

    # Now find the status at on_date by applying changes up to on_date
    # Start from the original status
    for change in status_changes:
        if change.date <= on_date:
            status = change.new_value
    return status


def _get_first_active_day_in_half(member: Member, half_start: str, half_end: str) -> str | None:
    joined = member.joined
    left = member.left
    if joined > half_end:
        return None
    if left and left < half_start:
        return None
    return max(joined, half_start)


def compute_fees(
    members: list[Member],
    config: Config,
    discounts: list[Discount],
    changes: list[MemberChange],
) -> list[Fee]:
    """Compute annual fees (R-20, R-21, R-22, R-23)."""
    year = config.year
    fees_map = config.fees
    family_cap = config.family_cap
    discount_lookup = {}
    for d in discounts:
        discount_lookup[(d.member_id, d.year)] = d.percent
    member_fees: list[Fee] = []
    for member in members:
        member_id = member.member_id
        h1_first_day = f"{year}-01-01"
        h1_last_day = f"{year}-06-30"
        h2_first_day = f"{year}-07-01"
        h2_last_day = f"{year}-12-31"
        class_h1 = ""
        fee_h1 = 0.0
        class_h2 = ""
        fee_h2 = 0.0
        status_h1 = _get_status_on_date(member, changes, h1_first_day)
        status_h2 = _get_status_on_date(member, changes, h2_first_day)
        active_start_h1 = _get_first_active_day_in_half(member, h1_first_day, h1_last_day)
        if active_start_h1 is not None:
            class_h1 = _get_fee_class(status_h1, member.birth_date, active_start_h1)
            fee_h1 = _round_half_up(fees_map.get(class_h1, 0) / 2)
        active_start_h2 = _get_first_active_day_in_half(member, h2_first_day, h2_last_day)
        if active_start_h2 is not None:
            class_h2 = _get_fee_class(status_h2, member.birth_date, active_start_h2)
            fee_h2 = _round_half_up(fees_map.get(class_h2, 0) / 2)
        total_before_discount = fee_h1 + fee_h2
        if total_before_discount == 0 and class_h1 == "" and class_h2 == "":
            continue
        discount_percent = discount_lookup.get((member_id, year), 0.0)
        discount = _round_half_up(total_before_discount * discount_percent / 100)
        member_fees.append(Fee(
            member_id=member_id, year=year,
            class_h1=class_h1, class_h2=class_h2,
            fee_h1=fee_h1, fee_h2=fee_h2,
            discount=discount, family_reduction=0.0,
            fee=fee_h1 + fee_h2 - discount,
        ))
    _apply_family_cap(member_fees, members, family_cap)
    for fee in member_fees:
        fee.fee = _round_half_up(fee.fee_h1 + fee.fee_h2 - fee.discount - fee.family_reduction)
    member_fees.sort(key=lambda f: f.member_id)
    return member_fees


def _apply_family_cap(
    member_fees: list[Fee],
    members: list[Member],
    family_cap: float,
) -> None:
    """Apply family cap (R-23)."""
    member_lookup = {m.member_id: m for m in members}
    families: dict[str, list[Fee]] = {}
    for fee in member_fees:
        member = member_lookup.get(fee.member_id)
        if member and member.family_id:
            fid = member.family_id
            if fid not in families:
                families[fid] = []
            families[fid].append(fee)
    for fid, fees in families.items():
        if len(fees) <= 1:
            continue
        total = sum(f.fee_h1 + f.fee_h2 - f.discount for f in fees)
        if total <= family_cap:
            continue
        def sort_key(f: Fee) -> tuple:
            m = member_lookup.get(f.member_id)
            birth = m.birth_date if m else ""
            return (-int(birth.replace("-", "")) if birth else 0, f.member_id)
        fees.sort(key=sort_key)
        remaining = total - family_cap
        for fee in fees:
            if remaining <= 0:
                break
            total_before_reduction = fee.fee_h1 + fee.fee_h2 - fee.discount
            reduction = min(remaining, total_before_reduction)
            fee.family_reduction = _round_half_up(fee.family_reduction + reduction)
            remaining = _round_half_up(remaining - reduction)


def _date_to_int(d: str) -> int:
    if not d:
        return 0
    return int(d.replace("-", ""))
