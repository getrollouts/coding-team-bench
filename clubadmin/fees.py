"""Fee computation with discounts and family cap (T08).

Implements R-22, R-23: Apply discounts and family cap.
"""
import decimal
from datetime import date, datetime
import pandas as pd


def _safe_str(val):
    """Convert a value to string, handling NaN/None."""
    if val is None:
        return ""
    if isinstance(val, float) and (val != val):  # NaN check
        return ""
    return str(val)


def _round_half_up(value):
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    if value is None or (isinstance(value, float) and value != value):
        return 0.0
    d = decimal.Decimal(str(float(value)))
    rounded = d.quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP)
    return float(rounded)


def _get_status_at_date(member, changes, target_date, original_members):
    """Determine the status of a member at a specific date by applying changes up to that date."""
    mid = member.get("member_id", "")
    # Get original status from original members DataFrame
    if original_members is not None and not original_members.empty and mid:
        orig_rows = original_members[original_members["member_id"] == mid]
        if len(orig_rows) > 0:
            status = orig_rows.iloc[0].get("status", "") or ""
        else:
            status = member.get("status", "") or ""
    else:
        status = member.get("status", "") or ""
    
    if changes is None or changes.empty:
        return status
    
    # Filter changes for this member only
    member_changes = changes[changes["member_id"] == mid].copy()
    if member_changes.empty:
        return status
    
    target_dt = datetime.strptime(target_date, "%Y-%m-%d").date()
    
    # Sort by date then change_id
    member_changes["_sort_date"] = pd.to_datetime(member_changes["date"], errors="coerce")
    member_changes["_sort_change_id"] = member_changes["change_id"]
    member_changes = member_changes.sort_values(["_sort_date", "_sort_change_id"])
    
    for _, change in member_changes.iterrows():
        try:
            change_dt = datetime.strptime(change.get("date", ""), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue
        if change_dt > target_dt:
            break
        if change.get("field") == "status":
            new_val = change.get("new_value", "") or ""
            if new_val:
                status = new_val
    return status


def _compute_fee_class(member, day, config):
    """Determine the fee class of a member on a given day (R-20)."""
    status = _get_status_at_date(member, config.get("_changes_df"), day.strftime("%Y-%m-%d"), config.get("_original_members"))
    birth_date_str = member.get("birth_date", "") or ""

    if status == "honorary":
        return "honorary"

    if not birth_date_str:
        return "adult"

    birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
    age = day.year - birth_date.year - ((day.month, day.day) < (birth_date.month, birth_date.day))

    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"


def _member_owes_half(member, year, half):
    """Check if a member owes a given half of the year (R-21)."""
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
    """Compute half-year fees for a member (R-21)."""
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

        joined_str = _safe_str(member.get("joined", ""))
        try:
            joined = datetime.strptime(joined_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            continue

        if half == 1:
            half_start = date(year, 1, 1)
        else:
            half_start = date(year, 7, 1)

        first_day = max(joined, half_start)
        fee_class = _compute_fee_class(member, first_day, config)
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
    """Compute fees with discounts and family cap (R-01, R-02, R-03, R-22, R-23)."""
    if members_df is None:
        raise NotImplementedError("compute_fees not yet implemented")

    family_cap = config.get("family_cap", 0.0)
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

        half_result = _compute_half_fees(member, year, config)
        fee_h1 = half_result["fee_h1"]
        fee_h2 = half_result["fee_h2"]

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
    families = {}
    for mid, data in member_data.items():
        fid = data["family_id"]
        if fid and fid.strip():
            if fid not in families:
                families[fid] = []
            families[fid].append(mid)

    for fid, member_ids in families.items():
        total = sum(member_data[mid]["fee_after_discount"] for mid in member_ids)

        if total <= family_cap + 0.005:
            continue

        non_honorary = [mid for mid in member_ids if member_data[mid]["status"] != "honorary"]

        def sort_key(mid):
            bd = member_data[mid]["birth_date"]
            try:
                bd_parsed = datetime.strptime(bd, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                bd_parsed = date.min
            return (bd_parsed, mid)

        sorted_members = sorted(non_honorary, key=sort_key, reverse=True)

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

    # Build output rows - return numeric values (floats)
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
            "fee_h1": data["fee_h1"],
            "fee_h2": data["fee_h2"],
            "discount": data["discount"],
            "family_reduction": data["family_reduction"],
            "fee": fee,
        })

    rows.sort(key=lambda r: r["member_id"])

    if not rows:
        return pd.DataFrame(columns=[
            "member_id", "year", "class_h1", "class_h2",
            "fee_h1", "fee_h2", "discount", "family_reduction", "fee"
        ])

    return pd.DataFrame(rows)
