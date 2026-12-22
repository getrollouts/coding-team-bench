"""Fee calculation module: determines what every member and family owes."""

from datetime import date

from .models import Family, Member

BASE_FEE_ADULT = 120.0
BASE_FEE_CHILD = 60.0
BASE_FEE_STUDENT = 80.0
BASE_FEE_PENSIONER = 80.0
BASE_FEE_HONORARY = 0.0
FAMILY_CAP = 260.0


def calculate_individual_fee(member: Member, fee_year: int) -> float:
    """Calculate the base fee for a single member.

    Rules:
    - Honorary members: 0
    - Adults (18+ on Jan 1 of fee_year): 120
    - Children/teenagers (<18 on Jan 1): 60
    - Students: 80
    - Pensioners: 80
    - Late joining (joined after June 30 of fee_year): half the base fee

    Args:
        member: The Member object.
        fee_year: The fee year (e.g. 2026).

    Returns:
        The individual fee as a float.
    """
    raise NotImplementedError


def calculate_family_fee(family: Family, fee_year: int) -> tuple:
    """Calculate the fee for a family, applying the family cap.

    Rules:
    - Sum individual fees for all family members.
    - If sum exceeds FAMILY_CAP (260), cap at 260.
    - When capped, reduce each member's obligation proportionally.

    Args:
        family: The Family object.
        fee_year: The fee year.

    Returns:
        A tuple of (family_total_fee, individual_owed_map) where
        individual_owed_map is {member_id: fee} for each member.
    """
    raise NotImplementedError


def calculate_all_fees(members: list, families: list, fee_year: int) -> dict:
    """Calculate fees for all members.

    Args:
        members: All member objects.
        families: All family groups.
        fee_year: The fee year.

    Returns:
        Dictionary mapping member_id to their owed fee amount.
    """
    raise NotImplementedError
