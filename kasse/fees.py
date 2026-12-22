"""Fees module: computes what each member and family owes for the year."""

from kasse.models import FeeInfo, Member


def compute_individual_fee(member: Member, current_year: int) -> float:
    """Compute the individual fee for a member.

    Rules:
    - Honorary: 0
    - Student/Pensioner: 80 (40 if joined >= July 1 of current_year)
    - Regular under 18: 60 (30 if joined >= July 1)
    - Regular 18+: 120 (60 if joined >= July 1)

    Args:
        member: The member to compute the fee for.
        current_year: The year for which to compute the fee.
    Returns:
        The individual fee as a float.
    """
    raise NotImplementedError


def compute_family_cap(
    family_members: list[Member], current_year: int
) -> tuple[float, list[FeeInfo]]:
    """Compute the family fee with the 260 cap.

    Args:
        family_members: List of Member objects in the same family.
        current_year: The year for which to compute the fee.
    Returns:
        A tuple of (family_total_fee, list of FeeInfo for each member).
        family_total_fee is capped at 260.
    """
    raise NotImplementedError


def compute_all_fees(members: list[Member], current_year: int) -> dict[str, float]:
    """Compute the final owed amount for each member after family cap.

    Args:
        members: All members.
        current_year: The current year.
    Returns:
        Mapping of member_id to the amount each member owes.
    """
    raise NotImplementedError
