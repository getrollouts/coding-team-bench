"""Fee calculation for members and families."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import Member, Family, MemberBalance


def calculate_member_fee(member: "Member", reference_year: int) -> float:
    """Calculate the fee for a single member.

    Rules:
    - Honorary members: 0
    - Adults (regular, age >= 18): 120
    - Children/teenagers (under 18, regular): 60
    - Students: 80
    - Pensioners: 80
    - Half price (60 for regular adults, 30 for regular children) if joined after June 30 of reference_year

    Args:
        member: The Member object.
        reference_year: The year for which to calculate the fee.

    Returns:
        The fee amount as a float.
    """
    raise NotImplementedError


def calculate_family_fee(family: "Family", reference_year: int) -> float:
    """Calculate the total fee for a family, capped at 260.

    The family fee is the sum of individual member fees, but never exceeds 260.

    Args:
        family: The Family object.
        reference_year: The year for which to calculate the fee.

    Returns:
        The family fee amount as a float (capped at 260).
    """
    raise NotImplementedError


def compute_all_balances(members: list["Member"], reference_year: int) -> dict[str, "MemberBalance"]:
    """Compute the initial balance for all members.

    Creates MemberBalance objects with the correct fee for each member.
    For family members, the family cap of 260 is applied proportionally.

    Args:
        members: List of all Member objects.
        reference_year: The year for which to calculate fees.

    Returns:
        Dictionary mapping member_id to MemberBalance.
    """
    raise NotImplementedError
