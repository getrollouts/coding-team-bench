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
    if member.status == "honorary":
        return 0.0

    fee_year_jan1 = date(fee_year, 1, 1)
    age = fee_year_jan1.year - member.birth_date.year
    if (fee_year_jan1.month, fee_year_jan1.day) < (member.birth_date.month, member.birth_date.day):
        age -= 1

    if member.status == "student":
        base_fee = BASE_FEE_STUDENT
    elif member.status == "pensioner":
        base_fee = BASE_FEE_PENSIONER
    elif age >= 18:
        base_fee = BASE_FEE_ADULT
    else:
        base_fee = BASE_FEE_CHILD

    if member.joined > date(member.joined.year, 6, 30):
        base_fee = base_fee / 2.0

    return base_fee


def calculate_family_fee(family: Family, fee_year: int) -> tuple:
    """Calculate the fee for a family, applying the family cap.

    Returns (family_total_fee, individual_owed_map) where
    individual_owed_map is {member_id: fee} for each member.
    """
    individual_fees = {}
    total_individual_fees = 0.0
    for member in family.members:
        fee = calculate_individual_fee(member, fee_year)
        individual_fees[member.member_id] = fee
        total_individual_fees += fee

    if total_individual_fees > FAMILY_CAP:
        family_total_fee = FAMILY_CAP
        individual_owed_map = {}
        for member_id, fee in individual_fees.items():
            if total_individual_fees > 0:
                individual_owed_map[member_id] = round(fee / total_individual_fees * FAMILY_CAP, 2)
            else:
                individual_owed_map[member_id] = 0.0
    else:
        family_total_fee = total_individual_fees
        individual_owed_map = dict(individual_fees)

    return (family_total_fee, individual_owed_map)


def calculate_all_fees(members: list, families: list, fee_year: int) -> dict:
    """Calculate fees for all members.

    Returns the individual base fee for each member (before family cap reduction).
    The family cap and proportional distribution should be handled by the caller.

    Args:
        members: All member objects.
        families: All family groups.
        fee_year: The fee year.

    Returns:
        Dictionary mapping member_id to their individual base fee amount.
    """
    all_fees = {}
    for member in members:
        all_fees[member.member_id] = calculate_individual_fee(member, fee_year)

    return all_fees
