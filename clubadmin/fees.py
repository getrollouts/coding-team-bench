"""
Fee computation (T04).
"""
from __future__ import annotations

import csv
import os
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from clubadmin.data_types import Member, Change


def fmt_amount(val: float) -> str:
    return f"{val:.2f}"


def round2(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def compute_fee_class(status, birth_date, check_date):
    """Determine fee class for a given day (R-20)."""
    if status == "honorary":
        return "honorary"
    birth = date.fromisoformat(birth_date)
    age = check_date.year - birth.year - (
        (check_date.month, check_date.day) < (birth.month, birth.day)
    )
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"


def is_member_on_day(member, check_date):
    """Check if member is a member on the given day (R-21)."""
    joined = date.fromisoformat(member.joined)
    if member.left:
        left = date.fromisoformat(member.left)
        return joined <= check_date <= left
    else:
        return joined <= check_date


def get_status_on_date(member, changes, check_date, original_members=None):
    """Get the member status on a specific date, considering all changes up to that date."""
    status_changes = []
    for c in changes:
        if c.member_id == member.member_id and c.field == "status":
            status_changes.append((date.fromisoformat(c.date), c.new_value))
    
    # Get original status if available
    orig_status = None
    if original_members and member.member_id in original_members:
        orig_status = original_members[member.member_id].status
    
    # Filter to changes on or before check_date
    relevant = [(d, v) for d, v in status_changes if d <= check_date]
    
    if relevant:
        # Use the latest status change on or before check_date
        relevant.sort()
        return relevant[-1][1]
    else:
        # No status changes on or before check_date
        # Return the original status if available, else member.status
        if orig_status is not None:
            return orig_status
        return member.status


def compute_class_for_half(member, changes, year, half, original_members=None):
    """Compute the fee class for a half-year."""
    if half == 1:
        half_start = date(year, 1, 1)
        half_end = date(year, 6, 30)
    else:
        half_start = date(year, 7, 1)
        half_end = date(year, 12, 31)
    current = half_start
    while current <= half_end:
        if is_member_on_day(member, current):
            status_on_day = get_status_on_date(member, changes, current, original_members)
            fee_class = compute_fee_class(status_on_day, member.birth_date, current)
            return fee_class, True
        current += timedelta(days=1)
    return "", False


def read_discounts(input_dir):
    """Read discounts.csv if it exists."""
    path = os.path.join(input_dir, "discounts.csv")
    if not os.path.exists(path):
        return {}
    discounts = {}
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row["member_id"], int(row["year"]))
            discounts[key] = float(row["percent"])
    return discounts


def compute_fees(members, config, input_dir=None, changes=None, original_members=None):
    """Compute fees for all members (R-20, R-21, R-22, R-23)."""
    year = config.get("year", 2026)
    fees_config = config.get("fees", {})
    family_cap = config.get("family_cap", 260)
    discounts = {}
    if input_dir:
        discounts = read_discounts(input_dir)
    if changes is None:
        changes = []
    raw_fees = []
    for m in members:
        class_h1, owes_h1 = compute_class_for_half(m, changes, year, 1, original_members)
        class_h2, owes_h2 = compute_class_for_half(m, changes, year, 2, original_members)
        if not owes_h1 and not owes_h2:
            continue
        if owes_h1 and class_h1:
            fee_h1 = round2(fees_config.get(class_h1, 0) / 2)
        else:
            fee_h1 = 0.0
        if owes_h2 and class_h2:
            fee_h2 = round2(fees_config.get(class_h2, 0) / 2)
        else:
            fee_h2 = 0.0
        total = round2(fee_h1 + fee_h2)
        discount_key = (m.member_id, year)
        if discount_key in discounts:
            discount_pct = discounts[discount_key]
            discount = round2(total * discount_pct / 100)
        else:
            discount = 0.0
        fee_after_discount = round2(total - discount)
        raw_fees.append({
            "member_id": m.member_id,
            "year": year,
            "class_h1": class_h1 if class_h1 else "",
            "class_h2": class_h2 if class_h2 else "",
            "fee_h1": fee_h1,
            "fee_h2": fee_h2,
            "discount": discount,
            "family_reduction": 0.0,
            "fee": fee_after_discount,
            "birth_date": m.birth_date,
            "family_id": m.family_id,
            "fee_after_discount": fee_after_discount,
        })
    families = {}
    for rf in raw_fees:
        fid = rf["family_id"]
        if fid:
            families.setdefault(fid, []).append(rf)
    for fid, members_in_family in families.items():
        members_in_family.sort(
            key=lambda x: (x["birth_date"], x["member_id"]),
            reverse=True
        )
        total_after_discount = sum(m["fee_after_discount"] for m in members_in_family)
        if total_after_discount > family_cap:
            remaining_reduction = round2(total_after_discount - family_cap)
            for member in members_in_family:
                if remaining_reduction <= 0:
                    break
                can_reduce = member["fee_after_discount"]
                actual_reduction = round2(min(can_reduce, remaining_reduction))
                member["family_reduction"] = round2(member["family_reduction"] + actual_reduction)
                member["fee"] = round2(member["fee"] - actual_reduction)
                remaining_reduction = round2(remaining_reduction - actual_reduction)
    result = []
    for rf in raw_fees:
        result.append({
            "member_id": rf["member_id"],
            "year": rf["year"],
            "class_h1": rf["class_h1"],
            "class_h2": rf["class_h2"],
            "fee_h1": rf["fee_h1"],
            "fee_h2": rf["fee_h2"],
            "discount": rf["discount"],
            "family_reduction": rf["family_reduction"],
            "fee": rf["fee"],
        })
    result.sort(key=lambda x: x["member_id"])
    return result
