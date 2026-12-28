"""Fee computation with discounts and family cap (T08).

Implements R-22, R-23: Apply discounts and family cap.
"""
import math
from datetime import date, datetime
import pandas as pd
import numpy as np


def _safe_str(val):
    """Convert a value to string, handling NaN/None."""
    if val is None:
        return ""
    if isinstance(val, float) and np.isnan(val):
        return ""
    return str(val)


def _round_half_up(value):
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return 0.0
    import decimal
    d = decimal.Decimal(str(float(value)))
    rounded = d.quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP)
    return float(rounded)


def _compute_fee_class(member, day):
    """Determine the fee class of a member on a given day (R-20).
    
    Args:
        member: dict with member data including status, birth_date
        day: date object for the day to check
    
    Returns:
        str: fee class - one of "honorary", "youth", "student", "pensioner", "adult"
    """
    status = member.get("status", "") or ""
    birth_date_str = member.get("birth_date", "") or ""
    
    if not birth_date_str:
        return "adult"
    
    # Honorary takes priority
    if status == "honorary":
        return "honorary"
    
    # Calculate age on the given day
    birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
    age = day.year - birth_date.year - ((day.month, day.day) < (birth_date.month, birth_date.day))
    
    # Youth if younger than 18 (age < 18)
    if age < 18:
        return "youth"
    
    # Student if status is student
    if status == "student":
        return "student"
    
    # Pensioner if status is pensioner or age >= 65
    if status == "pensioner" or age >= 65:
        return "pensioner"
    
    return "adult"


def _member_owes_half(member, year, half):
    """Check if a member owes a given half of the year.
    
    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.
    A member owes a half if on at least one day of that half.
    
    Args:
        member: dict with member data
        year: int, the billed year
        half: 1 or 2
    
    Returns:
        bool: True if member owes this half
    """
    joined_str = _safe_str(member.get("joined", ""))
    left_str = _safe_str(member.get("left", ""))
    
    if not joined_str:
        return False
    
    try:
        joined = datetime.strptime(joined_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return False
    
    if half == 1:
        half_end = date(year, 6, 30)
    else:
        half_end = date(year, 12, 31)
    
    # Member must be active on at least one day of the half
    if joined > half_end:
        return False
    
    if left_str:
        try:
            left = datetime.strptime(left_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return False
        if half == 1:
            half_start = date(year, 1, 1)
        else:
            half_start = date(year, 7, 1)
        if left < half_start:
            return False
    
    return True


def _compute_half_fees(member, year, config):
    """Compute half-year fees for a member (R-21).
    
    Args:
        member: dict with member data
        year: int, the billed year
        config: dict with config values including fees dict
    
    Returns:
        dict with keys: class_h1, class_h2, fee_h1, fee_h2
    """
    fees = config.get("fees", {})
    
    result = {
        "class_h1": "",
        "class_h2": "",
        "fee_h1": 0.0,
        "fee_h2": 0.0,
    }
    
    for half in [1, 2]:
        if not _member_owes_half(member, year, half):
            continue
        
        # Find the first day the member is a member in this half
        joined_str = _safe_str(member.get("joined", ""))
        try:
            joined = datetime.strptime(joined_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue
        
        if half == 1:
            half_start = date(year, 1, 1)
        else:
            half_start = date(year, 7, 1)
        
        # The first day of membership in this half
        first_day = max(joined, half_start)
        
        # Determine fee class on that day
        fee_class = _compute_fee_class(member, first_day)
        
        # Calculate the half fee (half the annual fee)
        annual_fee = fees.get(fee_class, 0.0)
        half_fee = _round_half_up(annual_fee / 2.0)
        
        if half == 1:
            result["class_h1"] = fee_class
            result["fee_h1"] = half_fee
        else:
            result["class_h2"] = fee_class
            result["fee_h2"] = half_fee
    
    return result


def compute_fees(members_df: pd.DataFrame, year: int, config: dict,
                 discounts_df: pd.DataFrame = None) -> pd.DataFrame:
    """Compute fees with discounts and family cap.

    Args:
        members_df: DataFrame of members after changes applied
        year: int, the billed year
        config: dict with config values including fees, family_cap
        discounts_df: DataFrame of discounts with columns:
            member_id, year, percent (may be None/empty)

    Returns:
        DataFrame with columns: member_id, year, class_h1, class_h2,
        fee_h1, fee_h2, discount, family_reduction, fee
        Only members who owe at least one half.
        fee = fee_h1 + fee_h2 - discount - family_reduction.

    Rules:
        R-01: All amounts rounded half-up to 2 decimals.
        R-02: Sorted by member_id.
        R-03: Member id format M followed by 4 digits.
        R-22: Discount reduces year fee by percent, rounded per R-01.
        R-23: Family cap - members with same family_id pay at most
              family_cap per year after discounts. Reduce from youngest
              first (latest birth date, then higher member_id), each to 0.
              Honorary members count with 0.
    """
    if members_df is None:
        raise NotImplementedError("compute_fees not yet implemented")
    
    family_cap = config.get("family_cap", 0.0)
    
    # Process each member
    member_data = {}
    
    for _, member_row in members_df.iterrows():
        member = {
            "member_id": _safe_str(member_row.get("member_id")),
            "first_name": _safe_str(member_row.get("first_name")),
            "last_name": _safe_str(member_row.get("last_name")),
            "birth_date": _safe_str(member_row.get("birth_date")),
            "family_id": _safe_str(member_row.get("family_id")),
            "status": _safe_str(member_row.get("status")),
            "joined": _safe_str(member_row.get("joined")),
            "left": _safe_str(member_row.get("left")),
        }
        
        mid = member["member_id"]
        if not mid:
            continue
        
        # Compute half fees
        half_result = _compute_half_fees(member, year, config)
        
        fee_h1 = half_result["fee_h1"]
        fee_h2 = half_result["fee_h2"]
        
        # Honorary members: always include with 0.00 fees
        # Other members: skip if they don't owe any half
        status = member["status"]
        if status == "honorary":
            class_h1 = "honorary"
            class_h2 = "honorary"
            fee_h1 = 0.0
            fee_h2 = 0.0
        elif fee_h1 == 0.0 and fee_h2 == 0.0:
            continue
        else:
            class_h1 = half_result["class_h1"]
            class_h2 = half_result["class_h2"]
        
        # Year fee before discount
        year_fee_before = _round_half_up(fee_h1 + fee_h2)
        
        # Apply discount (R-22)
        discount = 0.0
        if discounts_df is not None and len(discounts_df) > 0:
            disc_rows = discounts_df[
                (discounts_df["member_id"].astype(str) == mid) & 
                (discounts_df["year"].astype(str) == str(year))
            ]
            if len(disc_rows) > 0:
                percent = disc_rows.iloc[0]["percent"]
                try:
                    percent = float(_safe_str(percent))
                except (ValueError, TypeError):
                    percent = 0.0
                discount = _round_half_up(year_fee_before * percent / 100.0)
        
        # Year fee after discount
        year_fee_after_discount = _round_half_up(year_fee_before - discount)
        
        member_data[mid] = {
            "member_id": mid,
            "year": year,
            "class_h1": class_h1,
            "class_h2": class_h2,
            "fee_h1": fee_h1,
            "fee_h2": fee_h2,
            "discount": discount,
            "family_reduction": 0.0,
            "fee_after_discount": year_fee_after_discount,
            "birth_date": member["birth_date"],
            "family_id": member["family_id"],
            "status": status,
        }
    
    # Apply family cap (R-23)
    # Group by family_id
    families = {}
    for mid, data in member_data.items():
        fid = data["family_id"]
        if fid and fid.strip():
            if fid not in families:
                families[fid] = []
            families[fid].append(mid)
    
    for fid, member_ids in families.items():
        # Calculate total year_fee_after_discount for this family
        # Honorary members count with 0
        total = sum(member_data[mid]["fee_after_discount"] for mid in member_ids)
        
        if total <= family_cap + 0.005:  # Small tolerance for floating point
            # No reduction needed
            continue
        
        # Non-honorary members only for reduction
        non_honorary = [mid for mid in member_ids if member_data[mid]["status"] != "honorary"]
        
        # Sort: youngest first (latest birth_date), then higher member_id first
        sorted_members = sorted(
            non_honorary,
            key=lambda mid: (member_data[mid]["birth_date"], member_data[mid]["member_id"]),
            reverse=True
        )
        
        # Now apply reductions
        excess = _round_half_up(total - family_cap)
        
        for mid in sorted_members:
            if excess <= 0.005:
                break
            current_fee = member_data[mid]["fee_after_discount"]
            if current_fee <= 0:
                continue
            reduction = min(excess, current_fee)
            reduction = _round_half_up(reduction)
            member_data[mid]["family_reduction"] = reduction
            member_data[mid]["fee_after_discount"] = _round_half_up(current_fee - reduction)
            excess = _round_half_up(excess - reduction)
    
    # Build output rows
    rows = []
    for mid, data in member_data.items():
        fee = _round_half_up(
            data["fee_h1"] + data["fee_h2"] - data["discount"] - data["family_reduction"]
        )
        rows.append({
            "member_id": data["member_id"],
            "year": data["year"],
            "class_h1": data["class_h1"],
            "class_h2": data["class_h2"],
            "fee_h1": f"{data['fee_h1']:.2f}",
            "fee_h2": f"{data['fee_h2']:.2f}",
            "discount": f"{data['discount']:.2f}",
            "family_reduction": f"{data['family_reduction']:.2f}",
            "fee": f"{fee:.2f}",
        })
    
    # Sort by member_id (R-02)
    rows.sort(key=lambda r: r["member_id"])
    
    if not rows:
        return pd.DataFrame(columns=[
            "member_id", "year", "class_h1", "class_h2",
            "fee_h1", "fee_h2", "discount", "family_reduction", "fee"
        ])
    
    return pd.DataFrame(rows)
