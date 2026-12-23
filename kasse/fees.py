"""Module for computing member fees."""

from datetime import date
from typing import List
from kasse.models import Member


def compute_member_fee(member: Member, reference_year: int = 2026) -> float:
    """
    Compute the raw annual fee for a single member.
    - Honorary: 0
    - Under 18 (as of reference_year): 60
    - Student/Pensioner (18+): 80
    - Regular (18+): 120
    - Joined on or after July 1 of reference_year: half the above fee.
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Calculate age as of reference_year
    age = reference_year - member.birth_date.year
    if (member.birth_date.month > reference_year) or \
       (member.birth_date.month == reference_year and member.birth_date.day > reference_year):
        age -= 1

    # Under 18: fixed 60 CHF regardless of status
    if age < 18:
        base_fee = 60.0
    elif member.status == "student":
        base_fee = 80.0
    elif member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "regular":
        base_fee = 120.0
    else:
        raise ValueError(f"Unknown status: {member.status}")

    # Half-year rule: joined on or after July 1 of reference_year
    if member.joined >= date(reference_year, 7, 1):
        base_fee = base_fee / 2.0

    return base_fee


def compute_family_cap(family_members: List[Member], reference_year: int = 2026) -> float:
    """
    Return the capped total fee for a family (max 260).
    Sums individual fees; if > 260, returns 260.
    """
    total = sum(compute_member_fee(m, reference_year) for m in family_members)
    return min(total, 260.0)


def compute_all_fees(members: List[Member], reference_year: int = 2026) -> dict:
    """
    Return a dict mapping member_id -> raw_fee (float).
    Honorary members get 0.0.
    """
    return {m.member_id: compute_member_fee(m, reference_year) for m in members}
