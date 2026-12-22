"""Fee calculation per member and family for the club fee management program."""

from kasse.models import Member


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
    raise NotImplementedError


def compute_family_fee(family_members: list[Member]) -> float:
    """Calculate the total fee for a family (capped at 260).

    The family total is the sum of individual member fees, capped at 260.
    Honorary members contribute 0 to the family total.

    Args:
        family_members: List of Member objects belonging to the same family.

    Returns:
        The family total fee (sum of individual fees, capped at 260).
    """
    raise NotImplementedError


def compute_all_fees(members: list[Member]) -> dict[str, float]:
    """Calculate the owed amount for every member.

    For family members, the family fee is distributed proportionally
    based on individual fees (within the family cap).

    Args:
        members: List of all Member objects.

    Returns:
        Dictionary mapping member_id to the amount owed (float).
    """
    raise NotImplementedError
