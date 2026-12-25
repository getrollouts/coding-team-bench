"""Module T12: Reports.

Implements:
- create_report: Section 11, F-70
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date

from club_admin.models import Allocation, Fee, JournalEntry, Member, OpenItem


def get_member_class(member: Member, on_date: str) -> str:
    """Get the fee class of a member on a given date (R-20, R-24)."""
    status = member.status
    birth_date = member.birth_date
    try:
        on_dt = date.fromisoformat(on_date)
        bd = date.fromisoformat(birth_date)
        # Calculate age on on_date
        birthday_in_on_year = bd.replace(year=on_dt.year)
        if birthday_in_on_year > on_dt:
            age = on_dt.year - bd.year - 1
        else:
            age = on_dt.year - bd.year
    except:
        age = 0

    if status == "honorary":
        return "honorary"
    if status == "passive":
        return "passive"
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"


def create_report(
    config: Config,
    members: list[Member],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    journal: list[JournalEntry],
) -> dict:
    """Create report.json."""
    year = config.year
    today = config.today

    # members_total and members_by_class: count members who are members on today
    # A member is a member on today if:
    # - joined <= today (or no joined date)
    # - left is empty or left >= today
    members_total = 0
    members_by_class = {"adult": 0, "youth": 0, "student": 0, "pensioner": 0, "honorary": 0, "passive": 0}

    for m in members:
        # Check if member is a member on today
        # Must have joined on or before today
        joined = m.joined or ""
        left = m.left or ""
        
        # If joined is after today, they are not yet a member
        if joined and joined > today:
            continue
        # If left is before today, they are no longer a member
        if left and left < today:
            continue
        
        members_total += 1
        cls = get_member_class(m, today)
        members_by_class[cls] = members_by_class.get(cls, 0) + 1

    # joined_in_year / left_in_year
    joined_in_year = 0
    left_in_year = 0
    for m in members:
        if m.joined and m.joined[:4] == str(year):
            joined_in_year += 1
        if m.left and m.left[:4] == str(year):
            left_in_year += 1

    # fees_billed = sum of F-10 fee
    fees_billed = sum(f.fee for f in fees)

    # fees_collected = sum of F-20 amounts for items of kind fee of the billed year
    fees_collected = 0.0
    for alloc in allocations:
        if alloc.item_kind == "fee" and alloc.item_year == year:
            fees_collected += alloc.amount

    # open_total = sum of F-23 (total open amount)
    open_total = sum(item.amount_open for item in open_items if item.amount_open > 0)

    # open_previous_years = open amount of items of earlier years
    open_previous_years = sum(
        item.amount_open for item in open_items
        if item.amount_open > 0 and item.year < year
    )

    # event_income = credit - debit of 3200
    event_income = 0.0
    for e in journal:
        if e.credit == "3200":
            event_income += e.amount
        elif e.debit == "3200":
            event_income -= e.amount

    # unassigned_receipts = credit - debit of 2100
    unassigned_receipts = 0.0
    for e in journal:
        if e.credit == "2100":
            unassigned_receipts += e.amount
        elif e.debit == "2100":
            unassigned_receipts -= e.amount

    # donations = sum of all donations from journal (credit 3300)
    donations = 0.0
    for e in journal:
        if e.credit == "3300":
            donations += e.amount

    return {
        "year": year,
        "members_total": members_total,
        "members_by_class": members_by_class,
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
