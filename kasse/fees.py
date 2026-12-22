"""Fee calculation per member and family for the club fee management program."""

from datetime import date
from collections import defaultdict
from kasse.models import Member

CURRENT_YEAR = 2026
JULY_1_THRESHOLD = date(CURRENT_YEAR, 7, 1)
FAMILY_CAP = 260.0

# Base fees by category
ADULT_FEE = 120.0
CHILD_FEE = 60.0
STUDENT_FEE = 80.0
PENSIONER_FEE = 80.0
HONORARY_FEE = 0.0


def compute_member_fee(member: Member) -> float:
    """Calculate the fee for a single member.

    Rules:
    - Honorary members: 0
    - Under 18 (regular status): 60
    - Student: 80
    - Pensioner: 80
    - Regular adult (18+): 120
    - Half fee if joined on or after 2026-07-01

    Args:
        member: The Member object.

    Returns:
        The fee amount as a float.
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return HONORARY_FEE

    # Determine if the member is under 18 as of December 31 of the current year.
    # A member is under 18 if they have not yet turned 18 by the end of the year.
    # If their 18th birthday is on or after Dec 31 of the current year,
    # they are considered under 18 for the entire year.
    birth_18th = date(member.birth_date.year + 18, member.birth_date.month, member.birth_date.day)
    dec31_current_year = date(CURRENT_YEAR, 12, 31)
    under_18 = birth_18th >= dec31_current_year

    # Calculate base fee based on status and age
    if under_18:
        base_fee = CHILD_FEE
    elif member.status == "student":
        base_fee = STUDENT_FEE
    elif member.status == "pensioner":
        base_fee = PENSIONER_FEE
    else:
        # Regular adult
        base_fee = ADULT_FEE

    # Apply half fee if joined on or after July 1 of the current year
    if member.joined >= JULY_1_THRESHOLD:
        base_fee = base_fee / 2.0

    return base_fee


def compute_family_fee(family_members: list[Member]) -> float:
    """Calculate the total fee for a family (capped at 260).

    The family total is the sum of individual member fees, capped at 260.
    Honorary members contribute 0 to the family total.

    Args:
        family_members: List of Member objects belonging to the same family.

    Returns:
        The family total fee (sum of individual fees, capped at 260).
    """
    total = sum(compute_member_fee(m) for m in family_members)
    return min(total, FAMILY_CAP)


def compute_all_fees(members: list[Member]) -> dict[str, float]:
    """Calculate the owed amount for every member.

    For family members, the family fee is distributed proportionally
    based on individual fees (within the family cap).

    Args:
        members: List of all Member objects.

    Returns:
        Dictionary mapping member_id to the amount owed (float).
    """
    # Group members by family_id
    families: dict[str | None, list[Member]] = defaultdict(list)
    for member in members:
        families[member.family_id].append(member)

    result: dict[str, float] = {}

    for family_id, family_members in families.items():
        if family_id is None or len(family_members) == 1:
            # Non-family members or single-member families: each pays their individual fee
            for member in family_members:
                result[member.member_id] = compute_member_fee(member)
        else:
            # Multi-member family: calculate family fee and distribute proportionally
            individual_fees = {m.member_id: compute_member_fee(m) for m in family_members}
            total_individual = sum(individual_fees.values())

            if total_individual == 0:
                # All honorary or zero-fee members
                for member in family_members:
                    result[member.member_id] = 0.0
            else:
                family_total = compute_family_fee(family_members)
                # Distribute the family fee proportionally based on individual fees
                for member in family_members:
                    member_fee = individual_fees[member.member_id]
                    # Proportional share: (member_fee / total_individual) * family_total
                    proportional_fee = (member_fee / total_individual) * family_total
                    result[member.member_id] = proportional_fee

    return result
