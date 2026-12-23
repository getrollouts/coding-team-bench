"""
Fee calculation module: determine how much each member owes.
"""

from datetime import date
from decimal import Decimal
from typing import Dict, List

from .models import Member


def _calculate_age(birth_date: str, year: int) -> int:
    """Calculate age as of the member's birthday in `year`.
    Uses Dec 31 of `year` as the reference date, effectively calculating
    'age turning this year' for all members.
    """
    parts = birth_date.split("-")
    birth_year = int(parts[0])
    birth_month = int(parts[1])
    birth_day = int(parts[2])
    birthday_this_year = date(year, birth_month, birth_day)
    ref_date = date(year, 12, 31)
    age = year - birth_year
    if birthday_this_year > ref_date:
        age -= 1
    return age


def _get_base_fee(status: str, age: int) -> Decimal:
    """Determine base fee from status and age."""
    if status == "honorary":
        return Decimal("0")
    if status == "student":
        return Decimal("80")
    if status == "pensioner":
        return Decimal("80")
    # regular
    if age < 18:
        return Decimal("60")
    return Decimal("120")

def _half_year_rule(joined: str, year: int) -> bool:
    """Check if member joined after June 30 of the given year.
    Only applies if the member joined in the same year as the reference year."""
    parts = joined.split("-")
    joined_year = int(parts[0])
    joined_month = int(parts[1])
    joined_day = int(parts[2])
    # Only apply half-year rule if joined in the same year as the reference year
    if joined_year != year:
        return False
    # joined > 2026-06-30 means after June 30
    if joined_month > 6:
        return True
    if joined_month == 6 and joined_day > 30:
        return True
    return False

def calculate_fees(members: List[Member], year: int) -> Dict[str, Decimal]:
    """Calculate how much each member owes for the given year.

    Args:
        members: list of Member objects.
        year: the reference year (e.g. 2026), derived from bank payment dates.

    Returns:
        A dict mapping member_id (str) to owed amount (Decimal).
        Honorary members are included with amount 0.

    Rules:
        - Base fees: adult=120, child/teen(<18)=60, student=80, pensioner=80, honorary=0.
        - Age is determined from birth_date as of the member's birthday in `year`.
        - Half-year rule: if joined > June 30 of `year`, fee is halved.
        - Family cap: total for a family is capped at 260; individual amounts
          are reduced proportionally.
        - Honorary members always pay 0.
    """
    # Step 1: Calculate individual fees for each member
    individual_fees: Dict[str, Decimal] = {}
    for m in members:
        age = _calculate_age(m.birth_date, year)
        base_fee = _get_base_fee(m.status, age)
        if _half_year_rule(m.joined, year):
            base_fee = base_fee / 2
        individual_fees[m.member_id] = base_fee

    # Step 2: Apply family cap
    # Group members by family_id
    families: Dict[str, List[Member]] = {}
    for m in members:
        fid = m.family_id
        if fid and fid.strip():
            if fid not in families:
                families[fid] = []
            families[fid].append(m)

    for fid, family_members in families.items():
        family_total = sum(individual_fees[m.member_id] for m in family_members)
        if family_total == 0:
            # All members are honorary or have 0 fee, no cap needed
            continue
        if family_total > Decimal("260"):
            # Apply cap
            factor = Decimal("260") / family_total
            for m in family_members:
                individual_fees[m.member_id] = individual_fees[m.member_id] * factor

    return individual_fees
