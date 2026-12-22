"""Fee calculation for the Sports Club Fee Management System."""

from datetime import date


def calculate_base_fee(member, current_year: int) -> float:
    """Calculate the base fee for a member based on their status and age.

    Args:
        member: The Member object.
        current_year: The year for which fees are calculated.

    Returns:
        The base fee as a float.
    """
    raise NotImplementedError


def apply_late_join_discount(member, base_fee: float, current_year: int) -> float:
    """Apply the late-join discount: half fee if joined after June 30.

    Args:
        member: The Member object.
        base_fee: The base fee before discount.
        current_year: The year for which fees are calculated.

    Returns:
        The fee after late-join discount (if applicable).
    """
    raise NotImplementedError


def calculate_family_cap(family_members: list, current_year: int):
    """Calculate the family cap for a group of family members.

    The total fee for a family is capped at 260. If the sum of individual
    fees exceeds 260, the cap is distributed proportionally.

    Args:
        family_members: List of Member objects sharing the same family_id.
        current_year: The year for which fees are calculated.

    Returns:
        A FamilySummary with computed individual fees, capped total, etc.
    """
    raise NotImplementedError


def compute_all_fees(members: list, current_year: int) -> list:
    """Compute fees for all members, including family caps.

    This is the main entry point for fee calculation. It processes
    all members, applies category rules, age rules, late-join discounts,
    and family caps.

    Args:
        members: List of all Member objects.
        current_year: The year for which fees are calculated.

    Returns:
        The same list of Member objects, with base_fee, individual_fee,
        and capped_fee fields populated.
    """
    raise NotImplementedError
