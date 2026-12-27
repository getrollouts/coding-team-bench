"""Fee computation module (T05)."""
import math
from typing import List, Dict, Any, Union
from datetime import date

from clubadmin.data_types import Member, Fee, Config


def _attr(obj, key, default=None):
    """Get attribute from an object or dict, supporting both."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def compute_fees(
    members: List[Member],
    config: Union[Config, Dict[str, Any]],
    discounts: List[Dict[str, Any]],
    changes: List = None,
    original_status: Dict[str, str] = None,
) -> List[Fee]:
    """Compute fees for all members.

    Args:
        members: The current member list (after applying changes).
        config: The application configuration.
        discounts: List of discount records.
        changes: List of member changes.
        original_status: Dict mapping member_id to original status before changes.

    Returns:
        A list of Fee objects.
    """
    if isinstance(config, Config):
        year = config.year
        fees_config = config.fees
        family_cap = config.family_cap
    else:
        year = config["year"]
        fees_config = config["fees"]
        family_cap = config["family_cap"]

    if changes is None:
        changes = []
    if original_status is None:
        original_status = {}

    # Build discount lookup: (member_id, year) -> percent
    discount_map = {}
    for d in discounts:
        key = (d["member_id"], d["year"])
        discount_map[key] = d["percent"]

    # For each member, determine fee for H1 and H2
    member_fees = []
    for m in members:
        h1_class = get_fee_class_for_period(
            m, year, date(year, 1, 1), date(year, 6, 30),
            changes, original_status
        )
        h2_class = get_fee_class_for_period(
            m, year, date(year, 7, 1), date(year, 12, 31),
            changes, original_status
        )

        h1_owed = h1_class is not None
        h2_owed = h2_class is not None

        if not h1_owed and not h2_owed:
            continue

        h1_fee = round_half_up(fees_config.get(h1_class, 0) / 2.0) if h1_owed else 0.0
        h2_fee = round_half_up(fees_config.get(h2_class, 0) / 2.0) if h2_owed else 0.0

        member_fees.append({
            "member_id": m.member_id,
            "year": year,
            "class_h1": h1_class if h1_owed else "",
            "class_h2": h2_class if h2_owed else "",
            "fee_h1": h1_fee,
            "fee_h2": h2_fee,
            "h1_owed": h1_owed,
            "h2_owed": h2_owed,
            "family_id": m.family_id,
            "birth_date": m.birth_date,
            "status": m.status,
            "family_reduction": 0.0,
        })

    # Apply discounts (R-22)
    for mf in member_fees:
        key = (mf["member_id"], mf["year"])
        if key in discount_map:
            pct = discount_map[key]
            year_fee = mf["fee_h1"] + mf["fee_h2"]
            mf["discount"] = round_half_up(year_fee * pct / 100.0)
        else:
            mf["discount"] = 0.0

    # Apply family cap (R-23)
    family_groups = {}
    for mf in member_fees:
        fid = mf["family_id"]
        if fid:
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(mf)

    for fid, group in family_groups.items():
        total_after_discount = sum(
            mf["fee_h1"] + mf["fee_h2"] - mf["discount"] for mf in group
        )

        if total_after_discount <= family_cap:
            for mf in group:
                mf["family_reduction"] = 0.0
        else:
            non_honorary = [
                mf for mf in group if mf["status"] != "honorary"
            ]

            if non_honorary:
                non_honorary.sort(
                    key=lambda x: (x["birth_date"], x["member_id"]),
                    reverse=True
                )
                current_total = sum(
                    mf["fee_h1"] + mf["fee_h2"] - mf["discount"]
                    for mf in non_honorary
                )
                reduction_needed = current_total - family_cap

                for mf in non_honorary:
                    if reduction_needed <= 0:
                        mf["family_reduction"] = 0.0
                        continue
                    current_fee = mf["fee_h1"] + mf["fee_h2"] - mf["discount"]
                    can_reduce = current_fee
                    reduce_amount = min(reduction_needed, can_reduce)
                    mf["family_reduction"] = round_half_up(reduce_amount)
                    reduction_needed -= reduce_amount
                    reduction_needed = max(reduction_needed, 0)

    # Build final Fee objects
    result = []
    for mf in member_fees:
        fee_h1 = mf["fee_h1"] if mf["h1_owed"] else 0.0
        fee_h2 = mf["fee_h2"] if mf["h2_owed"] else 0.0
        total = round_half_up(
            fee_h1 + fee_h2 - mf["discount"] - mf["family_reduction"]
        )

        result.append(Fee(
            member_id=mf["member_id"],
            year=mf["year"],
            class_h1=mf["class_h1"],
            class_h2=mf["class_h2"],
            fee_h1=fee_h1,
            fee_h2=fee_h2,
            discount=mf["discount"],
            family_reduction=mf["family_reduction"],
            fee=total,
        ))

    result.sort(key=lambda f: f.member_id)
    return result


def get_status_on_date(
    member: Member,
    changes: List,
    check_date: date,
    original_status: Dict[str, str] = None,
) -> str:
    """Get the member's status on a given date, considering changes.

    Args:
        member: The member.
        changes: List of member changes.
        check_date: The date to check.
        original_status: Dict mapping member_id to original status.

    Returns:
        The status on the given date.
    """
    if original_status is None:
        original_status = {}

    # Get the original status before any changes
    if member.member_id in original_status:
        base_status = original_status[member.member_id]
    else:
        base_status = member.status

    # Collect all status changes for this member, sorted by date then change_id
    status_changes = [
        c for c in changes
        if _attr(c, 'member_id') == member.member_id and _attr(c, 'field') == "status"
    ]
    status_changes.sort(key=lambda c: (_attr(c, 'date', ''), _attr(c, 'change_id', '')))

    if not status_changes:
        return base_status

    # Find the last status change on or before check_date
    relevant_changes = [
        c for c in status_changes
        if _attr(c, 'date', '') <= check_date.isoformat()
    ]

    if relevant_changes:
        return _attr(relevant_changes[-1], 'new_value', base_status)
    else:
        return base_status


def get_fee_class_for_period(
    member: Member,
    year: int,
    start: date,
    end: date,
    changes: List = None,
    original_status: Dict[str, str] = None,
) -> str:
    """Determine the fee class for a member during a period (R-21)."""
    if changes is None:
        changes = []
    if original_status is None:
        original_status = {}

    joined = date.fromisoformat(member.joined) if member.joined else date(year, 1, 1)
    if member.left:
        left = date.fromisoformat(member.left)
    else:
        left = date(year, 12, 31)

    active_start = max(start, joined)
    active_end = min(end, left)

    if active_start > active_end:
        return None

    return get_fee_class(
        member, active_start.isoformat(), changes, original_status
    )


def get_fee_class(
    member: Member,
    date_str: str,
    changes: List = None,
    original_status: Dict[str, str] = None,
) -> str:
    """Determine the fee class for a member on a given date (R-20)."""
    if changes is None:
        changes = []
    if original_status is None:
        original_status = {}

    check_date = date.fromisoformat(date_str)
    status = get_status_on_date(
        member, changes, check_date, original_status
    )

    if status == "honorary":
        return "honorary"

    if status == "passive":
        return "passive"

    birth_date = date.fromisoformat(member.birth_date)
    age = check_date.year - birth_date.year
    if (check_date.month, check_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    if age < 18:
        return "youth"

    if status == "student":
        return "student"

    if status == "pensioner" or age >= 65:
        return "pensioner"

    return "adult"

def round_half_up(x: float) -> float:
    """Round to 2 decimal places, half up (0.005 becomes 0.01)."""
    return math.floor(x * 100 + 0.5) / 100
