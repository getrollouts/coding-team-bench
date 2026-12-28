"""Fee computation (T06).

Implements R-20, R-21, R-22, R-23: Computing member fees.
"""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict


def round_amount(value):
    """Round a value to 2 decimals using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def format_amount(value):
    """Format an amount with exactly 2 decimals and a dot."""
    return f"{round_amount(value):.2f}"


def _get_class_on_day(member, config, day, status_overrides=None):
    """Determine the fee class for a member on a specific day (R-20).
    
    Priority: honorary > youth (<18) > student > pensioner (>=65 or status=pensioner) > adult
    
    Args:
        member: Member dict with at least 'status' and 'birth_date'
        config: Config dict
        day: The date to check
        status_overrides: dict of member_id -> list of (date, new_status) for changes
    
    Returns:
        One of: 'honorary', 'youth', 'student', 'pensioner', 'adult'
    """
    member_id = member["member_id"]
    birth_date = date.fromisoformat(member["birth_date"])
    
    # Determine the effective status on the given day
    effective_status = member.get("status", "regular")
    
    # Apply status changes that occurred on or before the given day
    if status_overrides and member_id in status_overrides:
        for change_date, new_status in status_overrides[member_id]:
            if change_date <= day:
                effective_status = new_status
    
    # 1. honorary (highest priority) - based on status
    if effective_status == "honorary":
        return "honorary"
    
    # 2. youth - under 18 on that day
    turns_18 = date(birth_date.year + 18, birth_date.month, birth_date.day)
    if day < turns_18:
        return "youth"
    
    # 3. student - based on status
    if effective_status == "student":
        return "student"
    
    # 4. pensioner - status=pensioner OR age >= 65
    turns_65 = date(birth_date.year + 65, birth_date.month, birth_date.day)
    if effective_status == "pensioner" or day >= turns_65:
        return "pensioner"
    
    # 5. adult - default
    return "adult"


def compute_fees(members, config, discounts=None):
    """Compute fees for all members.

    Args:
        members: List of member dicts (as of today, F-01)
        config: Config dict from config.json
        discounts: Optional list of discount dicts from discounts.csv

    Returns:
        List of fee dicts sorted by member_id ascending.
        Each dict has keys: member_id, year, class_h1, class_h2, fee_h1, fee_h2,
        discount, family_reduction, fee

    Rules:
        R-20: Fee class per day - honorary > youth (<18) > student > pensioner
              (>=65 or status=pensioner) > adult
        R-21: Half-year rules - H1=01-01 to 06-30, H2=07-01 to 12-31
        R-22: Discount from discounts.csv reduces the year fee
        R-23: Family cap - members with same family_id pay at most family_cap
    """
    year = config["year"]
    fees_config = config["fees"]
    family_cap = config["family_cap"]
    
    # Build discount lookup: member_id -> percent
    discount_map = {}
    if discounts:
        for d in discounts:
            if str(d.get("year", "")) == str(year):
                discount_map[d["member_id"]] = float(d["percent"])
    
    # Half-year boundaries
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)
    
    # Fee table
    fee_table = {
        "adult": fees_config.get("adult", 120),
        "youth": fees_config.get("youth", 60),
        "student": fees_config.get("student", 80),
        "pensioner": fees_config.get("pensioner", 80),
        "honorary": fees_config.get("honorary", 0),
    }
    
    # First pass: compute raw fees for each member
    member_fees = []
    
    for member in members:
        member_id = member["member_id"]
        joined = date.fromisoformat(member["joined"])
        left_str = member.get("left", "")
        left = date.fromisoformat(left_str) if left_str else None
        
        fee_record = {
            "member_id": member_id,
            "year": year,
            "class_h1": "",
            "class_h2": "",
            "fee_h1": 0.0,
            "fee_h2": 0.0,
            "discount": 0.0,
            "family_reduction": 0.0,
            "fee": 0.0,
            "_total_after_discount": 0.0,
            "_family_id": member.get("family_id", ""),
        }
        
        # Determine H1: find the first day in H1 when member is a member
        first_h1_day = max(h1_start, joined)
        if first_h1_day <= h1_end and (left is None or first_h1_day <= left):
            h1_class = _get_class_on_day(member, config, first_h1_day)
            fee_record["class_h1"] = h1_class
            fee_record["fee_h1"] = round_amount(fee_table.get(h1_class, 0) / 2)
        
        # Determine H2: find the first day in H2 when member is a member
        first_h2_day = max(h2_start, joined)
        if first_h2_day <= h2_end and (left is None or first_h2_day <= left):
            h2_class = _get_class_on_day(member, config, first_h2_day)
            fee_record["class_h2"] = h2_class
            fee_record["fee_h2"] = round_amount(fee_table.get(h2_class, 0) / 2)
        
        # Total before discount
        total_fee = fee_record["fee_h1"] + fee_record["fee_h2"]
        
        # Apply discount (R-22)
        if member_id in discount_map:
            percent = discount_map[member_id]
            discount_amount = round_amount(total_fee * percent / 100)
            fee_record["discount"] = discount_amount
            total_after_discount = round_amount(total_fee - discount_amount)
        else:
            fee_record["discount"] = 0.0
            total_after_discount = total_fee
        
        fee_record["_total_after_discount"] = total_after_discount
        member_fees.append(fee_record)
    
    # Apply family cap (R-23)
    # Group by family_id
    family_groups = defaultdict(list)
    for fee_record in member_fees:
        family_groups[fee_record["_family_id"]].append(fee_record)
    
    for fid, fee_records in family_groups.items():
        if not fid:
            continue
        
        # Sort by birth date descending (youngest first), then by member_id descending
        member_birth = {}
        for m in members:
            member_birth[m["member_id"]] = m["birth_date"]
        
        fee_records.sort(
            key=lambda r: (member_birth.get(r["member_id"], ""), r["member_id"]),
            reverse=True
        )
        
        # Calculate total after discount
        total = 0.0
        for fr in fee_records:
            total += fr["_total_after_discount"]
        
        if total > family_cap:
            remaining_reduction = round_amount(total - family_cap)
            for fr in fee_records:
                if remaining_reduction <= 0:
                    break
                # Honorary members count with 0, so no reduction
                if fr["class_h1"] == "honorary" and fr["class_h2"] == "honorary":
                    continue
                # Reduce this member's fee, at most to 0
                current_fee = fr["_total_after_discount"]
                can_reduce = current_fee  # can reduce to 0
                actual_reduction = min(can_reduce, remaining_reduction)
                actual_reduction = round_amount(actual_reduction)
                fr["family_reduction"] = actual_reduction
                remaining_reduction = round_amount(remaining_reduction - actual_reduction)
    
    # Final pass: compute final fee
    for fee_record in member_fees:
        total = fee_record["_total_after_discount"]
        family_reduction = fee_record["family_reduction"]
        final_fee = round_amount(total - family_reduction)
        fee_record["fee"] = final_fee
    
    # Sort by member_id
    member_fees.sort(key=lambda r: r["member_id"])
    
    # Format amounts as strings and clean up internal fields
    result = []
    for fr in member_fees:
        result.append({
            "member_id": fr["member_id"],
            "year": fr["year"],
            "class_h1": fr["class_h1"],
            "class_h2": fr["class_h2"],
            "fee_h1": format_amount(fr["fee_h1"]),
            "fee_h2": format_amount(fr["fee_h2"]),
            "discount": format_amount(fr["discount"]),
            "family_reduction": format_amount(fr["family_reduction"]),
            "fee": format_amount(fr["fee"]),
        })
    
    return result
