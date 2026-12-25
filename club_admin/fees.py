"""Module T05: Fee computation.

Implements:
- compute_fees: Section 4, R-20, R-21, R-22, R-23, R-24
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
    if status == "passive":
        return "passive"
    age = _compute_age(birth_date, on_date)
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"


def _get_status_on_date(original_member: Member, changes: list[MemberChange], on_date: str) -> str:
    """Get the status of a member on a specific date.

    Uses the original member (before changes) as the base status,
    then applies only status changes up to on_date.
    """
    status_changes = [
        c for c in changes
        if c.member_id == original_member.member_id and c.field == "status"
    ]
    status_changes.sort(key=lambda c: (c.date, c.change_id))

    status = original_member.status
    for change in status_changes:
        if change.date <= on_date:
            status = change.new_value

    return status


def _get_first_active_day_in_half(member: Member, half_start: str, half_end: str) -> str | None:
    joined = member.joined
    left = member.left
    # If the member left before joining, they were never active
    if left and left < joined:
        return None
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
    original_members: list[Member] | None = None,
) -> list[Fee]:
    """Compute annual fees (R-20, R-21, R-22, R-23)."""
    year = config.year
    fees_map = config.fees
    family_cap = config.family_cap
    discount_lookup = {}
    for d in discounts:
        discount_lookup[(d.member_id, d.year)] = d.percent

    # Build lookup of original members by member_id
    orig_lookup = {}
    if original_members:
        for m in original_members:
            orig_lookup[m.member_id] = m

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

        # Use original member for status reconstruction
        orig_member = orig_lookup.get(member_id, member)
        status_h1 = _get_status_on_date(orig_member, changes, h1_first_day)
        status_h2 = _get_status_on_date(orig_member, changes, h2_first_day)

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
