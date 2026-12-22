"""Fee calculation for members and families."""

from datetime import date
from collections import defaultdict

from kasse.models import FamilyFee, Member


def calculate_fee(member: Member, fee_year: int) -> float:
    """Calculate the fee for a single member for the given fee year.

    Rules:
    - Honorary members: 0
    - Pensioners: 80
    - Students: 80
    - Regular members under 18: 60
    - Regular members 18 or older: 120
    - Half fee if the member joined after June 30 of the fee year

    Age is calculated as of January 1st of the fee year.

    Args:
        member: The Member dataclass instance.
        fee_year: The fee year (e.g., 2026).

    Returns:
        The calculated fee as a float.
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Calculate age as of January 1st of the fee year
    birth_date = member.birth_date

    # Age = fee_year - birth year, minus 1 if birthday hasn't occurred yet
    if birth_date.month > 1 or (birth_date.month == 1 and birth_date.day > 1):
        # Birthday is after Jan 1, so they haven't had their birthday yet
        age = fee_year - birth_date.year - 1
    else:
        # Born on or before Jan 1 of fee year
        age = fee_year - birth_date.year

    # Determine base fee based on status and age
    if member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "student":
        base_fee = 80.0
    elif member.status == "regular":
        if age < 18:
            base_fee = 60.0
        else:
            base_fee = 120.0
    else:
        base_fee = 0.0

    # Check if member joined after June 30 of the fee year
    joined_date = member.joined
    if joined_date.year == fee_year and joined_date.month > 6:
        # Joined after June 30 -> half fee
        base_fee = base_fee / 2.0

    return base_fee


def calculate_family_fees(members: list[Member], fee_year: int) -> dict[str, FamilyFee]:
    """Calculate family fees for all families.

    Groups members by family_id, calculates individual fees, and applies
    the family cap of 260 CHF.

    Args:
        members: List of all Member dataclass instances.
        fee_year: The fee year (e.g., 2026).

    Returns:
        Dictionary mapping family_id to FamilyFee dataclass instances.
        Families with no family_id are excluded.
    """
    # Group members by family_id
    families: dict[str, list[Member]] = defaultdict(list)
    for member in members:
        if member.family_id:
            families[member.family_id].append(member)

    result: dict[str, FamilyFee] = {}

    for family_id, family_members in families.items():
        # Calculate individual fees for each member
        individual_fees = []
        member_ids = []
        for m in family_members:
            fee = calculate_fee(m, fee_year)
            individual_fees.append(fee)
            member_ids.append(m.member_id)

        total_fee = sum(individual_fees)
        capped_fee = min(total_fee, 260.0)

        result[family_id] = FamilyFee(
            family_id=family_id,
            member_ids=member_ids,
            individual_fees=individual_fees,
            total_fee=total_fee,
            capped_fee=capped_fee,
        )

    return result
