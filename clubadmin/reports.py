"""Report generation for the club administration system.

Implements T14:
- T14: Produce report.json (F-70)
- C12: Include passive class in report members_by_class
- C24: Add donations field to report.json
"""

from typing import List, Dict, Any, Optional
from collections import defaultdict

from clubadmin.members import get_fee_class


def generate_report(members: List[Dict[str, str]], fees: List[Dict[str, str]],
                    allocations: List[Dict[str, str]], open_items: List[Dict[str, str]],
                    journal: List[Dict[str, str]], config: Dict[str, Any]) -> Dict[str, Any]:
    """Generate the annual report.

    F-70: Produce report.json as of today.

    Args:
        members: List of current member dictionaries.
        fees: List of fee dictionaries.
        allocations: List of allocation dictionaries.
        open_items: List of open item dictionaries.
        journal: List of journal entry dictionaries.
        config: Configuration dictionary.

    Returns:
        Report dictionary for report.json.
    """
    year = config["year"]
    today = config["today"]

    # members_total and members_by_class: count members who are members on today
    # (class per R-20 on today)
    members_by_class = defaultdict(int)
    members_total = 0
    joined_in_year = 0
    left_in_year = 0

    for m in members:
        # Check if member is still a member on today
        joined = m.get("joined", "")
        left = m.get("left", "")
        # Member is active if joined <= today and (left is empty or left >= today)
        if joined and joined <= today:
            if left == "" or left >= today:
                members_total += 1
                fee_class = get_fee_class(m.get("status", ""), m.get("birth_date", ""), today)
                members_by_class[fee_class] += 1

    # Count joined/left in year
    for m in members:
        joined = m.get("joined", "")
        left = m.get("left", "")
        if joined and joined.startswith(str(year)):
            joined_in_year += 1
        if left and left.startswith(str(year)):
            left_in_year += 1

    # fees_billed = sum of F-10 fee
    fees_billed = 0.0
    for f in fees:
        fees_billed += float(f.get("fee", 0))

    # fees_collected = sum of F-20 amounts for items of kind fee of the billed year
    # (including R-47 and R-48)
    fees_collected = 0.0
    for a in allocations:
        if a.get("item_year") == year and a.get("item_kind") == "fee":
            fees_collected += float(a.get("amount", 0))

    # open_total = sum of F-23 (sum of all open amounts)
    open_total = 0.0
    open_previous_years = 0.0
    for item in open_items:
        amt = float(item.get("amount_open", 0))
        if amt > 0:
            open_total += amt
            if item.get("year", 0) < year:
                open_previous_years += amt

    # event_income = sum of amounts where credit account is 3200
    event_income = 0.0
    for entry in journal:
        if entry["credit"] == "3200":
            event_income += float(entry["amount"])

    # unassigned_receipts = sum of amounts where credit account is 2100
    unassigned_receipts = 0.0
    for entry in journal:
        if entry["credit"] == "2100":
            unassigned_receipts += float(entry["amount"])

    # donations = sum of amounts where credit account is 3300
    donations = 0.0
    for entry in journal:
        if entry["credit"] == "3300":
            donations += float(entry["amount"])

    # Build members_by_class with all classes
    result = {
        "year": year,
        "members_total": members_total,
        "members_by_class": {
            "adult": members_by_class.get("adult", 0),
            "youth": members_by_class.get("youth", 0),
            "student": members_by_class.get("student", 0),
            "pensioner": members_by_class.get("pensioner", 0),
            "honorary": members_by_class.get("honorary", 0),
            "passive": members_by_class.get("passive", 0),
        },
        "joined_in_year": joined_in_year,
        "left_in_year": left_in_year,
        "fees_billed": round(fees_billed, 2),
        "fees_collected": round(fees_collected, 2),
        "open_total": round(open_total, 2),
        "open_previous_years": round(open_previous_years, 2),
        "event_income": round(event_income, 2),
        "unassigned_receipts": round(unassigned_receipts, 2),
        "donations": round(donations, 2),
    }

    return result
