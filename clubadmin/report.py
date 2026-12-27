"""Report generation module (T16)."""
from typing import List, Dict, Any
from collections import Counter

from clubadmin.data_types import Report


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def generate_report(
    members: List[Dict[str, Any]],
    fees: List[Dict[str, Any]],
    allocations: List[Dict[str, Any]],
    owed_list: List[Dict[str, Any]],
    open_items: List[Dict[str, Any]],
    journal: List[Dict[str, Any]],
    config: Dict[str, Any],
    today: str,
    year: int,
    unmatched_list: List[Dict[str, Any]] = None,
) -> Report:
    """Generate the annual report."""
    members_total = 0
    members_by_class = Counter({
        "adult": 0, "youth": 0, "student": 0,
        "pensioner": 0, "honorary": 0, "passive": 0,
    })
    joined_in_year = 0
    left_in_year = 0

    for m in members:
        status = _get(m, "status", "")
        joined = _get(m, "joined", "")
        left = _get(m, "left", "")
        birth_date = _get(m, "birth_date", "")

        is_member_on_today = True
        if left and left <= today:
            is_member_on_today = False
        if joined and joined > today:
            is_member_on_today = False

        if is_member_on_today:
            members_total += 1

            # Classify by status for honorary/passive only
            # All others classified by birth_date
            if status == "honorary":
                members_by_class["honorary"] += 1
            elif status == "passive":
                members_by_class["passive"] += 1
            elif birth_date:
                try:
                    by = int(birth_date[:4])
                    bm = int(birth_date[5:7])
                    bd = int(birth_date[8:10])
                    ty = int(today[:4])
                    tm = int(today[5:7])
                    td = int(today[8:10])
                    age = ty - by
                    if (tm, td) < (bm, bd):
                        age -= 1
                    if age < 18:
                        members_by_class["youth"] += 1
                    elif status == "student":
                        members_by_class["student"] += 1
                    elif status == "pensioner" or age >= 65:
                        members_by_class["pensioner"] += 1
                    else:
                        members_by_class["adult"] += 1
                except (ValueError, IndexError):
                    members_by_class["adult"] += 1
            else:
                members_by_class["adult"] += 1

        # Count joined/left in year
        if joined and joined.startswith(str(year)):
            joined_in_year += 1
        if left and left.startswith(str(year)):
            left_in_year += 1

    # Calculate fees_billed
    fees_billed = 0.0
    for f in fees:
        if _get(f, "year") == year:
            fees_billed += float(_get(f, "fee", 0))

    # Calculate fees_collected from allocations
    # fees_collected = sum of F-20 amounts for items of kind `fee` of the billed year
    # (including R-47 and R-48)
    fees_collected = 0.0
    for a in allocations:
        rule = _get(a, "rule", "")
        if rule in ("R-40", "R-41", "R-42", "R-43", "R-45", "R-47", "R-48"):
            amount = float(_get(a, "amount", 0))
            if amount > 0:
                item_kind = _get(a, "item_kind", "")
                if item_kind == "fee" and _get(a, "item_year") == year:
                    fees_collected += amount

    # Calculate open_total = sum of all open amounts (F-23)
    # open_previous_years = open amount of items of earlier years
    open_total = 0.0
    open_previous_years = 0.0
    for oi in open_items:
        amount_open = float(_get(oi, "amount_open", 0))
        if amount_open > 0:
            open_total += amount_open
            oi_year = _get(oi, "year")
            if oi_year != year:
                open_previous_years += amount_open

    # Calculate event_income = credit - debit of account 3200 from journal
    event_income = 0.0
    for j in journal:
        debit_acc = _get(j, "debit", "")
        credit_acc = _get(j, "credit", "")
        if debit_acc == "3200" or credit_acc == "3200":
            amount = float(_get(j, "amount", 0))
            if credit_acc == "3200":
                event_income += amount
            else:
                event_income -= amount

    # Calculate unassigned_receipts from unmatched bank lines
    unassigned_receipts = 0.0
    for a in allocations:
        if _get(a, "rule") == "R-46":
            unassigned_receipts += float(_get(a, "amount", 0))
    # Also count unmatched bank lines as unassigned
    if unmatched_list:
        for u in unmatched_list:
            unassigned_receipts += abs(float(_get(u, "amount", 0)))

    return Report(
        year=year,
        members_total=members_total,
        members_by_class=dict(members_by_class),
        joined_in_year=joined_in_year,
        left_in_year=left_in_year,
        fees_billed=round(fees_billed, 2),
        fees_collected=round(fees_collected, 2),
        open_total=round(open_total, 2),
        open_previous_years=round(open_previous_years, 2),
        event_income=round(event_income, 2),
        unassigned_receipts=round(unassigned_receipts, 2),
    )
