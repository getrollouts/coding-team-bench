"""Fee computation module (T04)."""
from __future__ import annotations
from datetime import date as _date_type
from datetime import date
from decimal import Decimal
from .data_types import Member, FeeRecord, MemberChange, round_half_up


def compute_fees(
    members: list[Member],
    config_year: int,
    annual_fees: dict[str, int],
    family_cap: int,
    discounts: list[dict],
) -> list[FeeRecord]:
    """Compute fees for all members (R-20, R-21, R-22, R-23, F-10).

    Args:
        members: List of current members (after applying changes). Each member may have
            _status_history and _original_status attributes attached by the caller.
        config_year: The billed year.
        annual_fees: Fee amounts by class from config.
        family_cap: Maximum total family fee per year.
        discounts: List of discount records from discounts.csv.

    Returns:
        List of fee records for members who owe at least one half.
    """
    # Build discount lookup: member_id -> percent
    discount_map: dict[str, int] = {}
    for d in discounts:
        if d["member_id"] not in discount_map:
            discount_map[d["member_id"]] = d["percent"]

    # Step 1: Determine fee class and membership for each half for each member
    fee_records = []
    for member in members:
        member_in_h1 = _is_member_in_half(member, f"{config_year}-01-01", f"{config_year}-06-30")
        member_in_h2 = _is_member_in_half(member, f"{config_year}-07-01", f"{config_year}-12-31")

        if not member_in_h1 and not member_in_h2:
            continue

        # Get status history and original status from member attributes
        member_status_history = getattr(member, "_status_history", [])
        member_original = getattr(member, "_original_status", member.status)
        joined_date = _date_type.fromisoformat(member.joined)

        class_h1 = ""
        fee_h1 = Decimal("0.00")
        if member_in_h1:
            first_h1_day = _find_first_member_day(member, f"{config_year}-01-01", f"{config_year}-06-30")
            class_h1 = _determine_fee_class_from_timeline(
                member_original, member_status_history, member.birth_date,
                first_h1_day, joined_date
            )
            annual_fee_h1 = annual_fees.get(class_h1, 0)
            fee_h1 = Decimal(str(annual_fee_h1)) / Decimal("2")

        class_h2 = ""
        fee_h2 = Decimal("0.00")
        if member_in_h2:
            first_h2_day = _find_first_member_day(member, f"{config_year}-07-01", f"{config_year}-12-31")
            class_h2 = _determine_fee_class_from_timeline(
                member_original, member_status_history, member.birth_date,
                first_h2_day, joined_date
            )
            annual_fee_h2 = annual_fees.get(class_h2, 0)
            fee_h2 = Decimal(str(annual_fee_h2)) / Decimal("2")

        year_fee = fee_h1 + fee_h2

        discount_pct = discount_map.get(member.member_id, 0)
        discount = round_half_up(year_fee * discount_pct / Decimal("100"))
        year_fee_after_discount = year_fee - discount

        fee_records.append({
            "member": member,
            "member_id": member.member_id,
            "year": config_year,
            "class_h1": class_h1,
            "class_h2": class_h2,
            "fee_h1": fee_h1,
            "fee_h2": fee_h2,
            "discount": discount,
            "family_reduction": Decimal("0.00"),
            "year_fee_after_discount": year_fee_after_discount,
        })

    _apply_family_cap(fee_records, family_cap)

    result = []
    for rec in fee_records:
        member = rec["member"]
        final_fee = rec["year_fee_after_discount"] - rec["family_reduction"]
        result.append(FeeRecord(
            member_id=member.member_id,
            year=config_year,
            class_h1=rec["class_h1"],
            class_h2=rec["class_h2"],
            fee_h1=rec["fee_h1"],
            fee_h2=rec["fee_h2"],
            discount=rec["discount"],
            family_reduction=rec["family_reduction"],
            fee=final_fee,
        ))

    result.sort(key=lambda r: r.member_id)
    return result


def _is_member_in_half(member: Member, half_start: str, half_end: str) -> bool:
    """Check if a member is active on at least one day in the half-year period."""
    joined = _date_type.fromisoformat(member.joined)
    half_start_date = _date_type.fromisoformat(half_start)
    half_end_date = _date_type.fromisoformat(half_end)

    # If left < joined, the member is never a member
    left = member.left
    if left:
        left_date = _date_type.fromisoformat(left)
        if left_date < joined:
            return False

    if joined > half_end_date:
        return False

    if left:
        left_date = _date_type.fromisoformat(left)
        if left_date < half_start_date:
            return False

    return True


def _apply_family_cap(records: list[dict], family_cap: int) -> None:
    """Apply family cap (R-23)."""
    families: dict[str, list[dict]] = {}
    for rec in records:
        family_id = rec["member"].family_id
        if family_id:
            if family_id not in families:
                families[family_id] = []
            families[family_id].append(rec)

    for family_id, family_records in families.items():
        total = Decimal("0.00")
        for rec in family_records:
            total += rec["year_fee_after_discount"]

        if total <= Decimal(str(family_cap)):
            continue

        # Sort by youngest first (latest birth date), then higher member_id first
        family_records.sort(key=lambda r: (r["member"].birth_date, r["member_id"]), reverse=True)

        remaining = total - Decimal(str(family_cap))

        for rec in family_records:
            if remaining <= Decimal("0.00"):
                break
            member_fee = rec["year_fee_after_discount"]
            available = member_fee - rec["family_reduction"]
            reduction = min(remaining, available)
            rec["family_reduction"] += reduction
            remaining -= reduction


def _determine_fee_class_from_timeline(
    original_status: str,
    status_history: list[tuple[str, str]],
    birth_date: str,
    date_str: str,
    joined_date: date,
) -> str:
    """Determine fee class from the original status and status changes.
    
    Only status changes on or after the joined_date are considered,
    because changes before the member joined should not apply.
    """
    check_date = _date_type.fromisoformat(date_str)
    birth = _date_type.fromisoformat(birth_date)

    effective_status = original_status
    for change_date_str, change_status in status_history:
        change_date = _date_type.fromisoformat(change_date_str)
        # Only consider changes that happened on or after the member joined
        if change_date >= joined_date and change_date <= check_date:
            effective_status = change_status
        elif change_date > check_date:
            break

    if effective_status == "honorary":
        return "honorary"

    age_on_date = _compute_age(birth, check_date)
    if age_on_date < 18:
        return "youth"

    if effective_status == "student":
        return "student"

    if effective_status == "pensioner" or age_on_date >= 65:
        return "pensioner"

    return "adult"


def determine_fee_class(
    member: Member,
    status_history: list[tuple[str, str]],
    birth_date: str,
    date: str,
) -> str:
    """Determine the fee class for a member on a given date (R-20).

    This is a public function that uses the member's final status.
    """
    check_date = _date_type.fromisoformat(date_str := date)
    birth = _date_type.fromisoformat(birth_date)

    effective_status = member.status
    for change_date_str, change_status in status_history:
        if change_date_str <= check_date.isoformat():
            effective_status = change_status
        else:
            break

    if effective_status == "honorary":
        return "honorary"

    age_on_date = _compute_age(birth, check_date)
    if age_on_date < 18:
        return "youth"

    if effective_status == "student":
        return "student"

    if effective_status == "pensioner" or age_on_date >= 65:
        return "pensioner"

    return "adult"


def _compute_age(birth_date: date, on_date: date) -> int:
    """Compute the age of a person on a given date."""
    age = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def is_member_on_date(member: Member, date: str) -> bool:
    """Check if a member is active on a given date (R-21)."""
    check_date = _date_type.fromisoformat(date)
    joined = _date_type.fromisoformat(member.joined)

    if check_date < joined:
        return False

    left = member.left
    if left:
        left_date = _date_type.fromisoformat(left)
        if check_date > left_date:
            return False

    return True


def _find_first_member_day(member: Member, half_start: str, half_end: str) -> str:
    """Find the first day the member is active within a half-year period."""
    joined = _date_type.fromisoformat(member.joined)
    half_start_date = _date_type.fromisoformat(half_start)
    half_end_date = _date_type.fromisoformat(half_end)

    # If left < joined, the member is never a member
    left = member.left
    if left:
        left_date = _date_type.fromisoformat(left)
        if left_date < joined:
            return ""

    first_day = max(joined, half_start_date)

    if first_day > half_end_date:
        return ""

    if left:
        left_date = _date_type.fromisoformat(left)
        first_day = min(first_day, left_date)

    if first_day > half_end_date:
        return ""

    return first_day.isoformat()
