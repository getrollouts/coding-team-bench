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
    - Late joining (joined after June 30 of the year they joined): half the base fee

    Args:
        member: The Member object.
        fee_year: The fee year (e.g. 2026).

    Returns:
        The individual fee as a float.
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Calculate age as of January 1 of the fee year
    fee_year_jan1 = date(fee_year, 1, 1)
    age = fee_year_jan1.year - member.birth_date.year
    # Adjust if birthday hasn't occurred yet in the fee year
    if (fee_year_jan1.month, fee_year_jan1.day) < (member.birth_date.month, member.birth_date.day):
        age -= 1

    # Determine base fee based on status and age
    if member.status == "student":
        base_fee = BASE_FEE_STUDENT
    elif member.status == "pensioner":
        base_fee = BASE_FEE_PENSIONER
    elif age >= 18:
        base_fee = BASE_FEE_ADULT
    else:
        base_fee = BASE_FEE_CHILD

    # Apply late joining discount: if joined after June 30 of the year the member joined
    if member.joined > date(member.joined.year, 6, 30):
        base_fee = base_fee / 2.0

    return base_fee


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
    # Calculate individual fees for all family members
    individual_fees = {}
    total_individual_fees = 0.0
    for member in family.members:
        fee = calculate_individual_fee(member, fee_year)
        individual_fees[member.member_id] = fee
        total_individual_fees += fee

    # Apply family cap
    if total_individual_fees > FAMILY_CAP:
        family_total_fee = FAMILY_CAP
        # Distribute proportionally
        individual_owed_map = {}
        for member_id, fee in individual_fees.items():
            if total_individual_fees > 0:
                individual_owed_map[member_id] = round(fee / total_individual_fees * FAMILY_CAP, 2)
            else:
                individual_owed_map[member_id] = 0.0
    else:
        family_total_fee = total_individual_fees
        individual_owed_map = {member_id: fee for member_id, fee in individual_fees.items()}

    return (family_total_fee, individual_owed_map)


def calculate_all_fees(members: list, families: list, fee_year: int) -> dict:
    """Calculate fees for all members.

    Args:
        members: All member objects.
        families: All family groups.
        fee_year: The fee year.

    Returns:
        Dictionary mapping member_id to their owed fee amount.
    """
    # Build a map of family_id -> Family for quick lookup
    family_map = {f.family_id: f for f in families}

    # Calculate fees for all members
    all_fees = {}

    # Track which members belong to which families (to avoid double-counting)
    family_members = set()

    for family in families:
        family_total, individual_owed_map = calculate_family_fee(family, fee_year)
        for member_id, fee in individual_owed_map.items():
            all_fees[member_id] = fee
            family_members.add(member_id)

    # For members not in a family, calculate individual fees
    for member in members:
        if member.member_id not in family_members:
            all_fees[member.member_id] = calculate_individual_fee(member, fee_year)

    return all_fees
