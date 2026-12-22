"""Fee calculation for members and families."""

from datetime import date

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
    raise NotImplementedError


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
    raise NotImplementedError
