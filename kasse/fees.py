"""Fees module: computes what each member and family owes for the year."""

from datetime import date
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
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Calculate age as of today (the current date the program runs)
    today = date.today()
    age = today.year - member.birth_date.year
    if (today.month, today.day) < (member.birth_date.month, member.birth_date.day):
        age -= 1

    # Determine if half-fee applies (joined on or after July 1 of current year)
    half_fee = member.joined >= date(current_year, 7, 1)

    if member.status == "student":
        base_fee = 80.0
    elif member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "regular":
        if age < 18:
            base_fee = 60.0
        else:
            base_fee = 120.0
    else:
        base_fee = 0.0

    if half_fee:
        base_fee = base_fee / 2.0

    return base_fee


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
    fee_infos = []
    total_fee = 0.0

    for member in family_members:
        base_fee = compute_individual_fee(member, current_year)
        fee_info = FeeInfo(
            member_id=member.member_id,
            base_fee=base_fee,
            family_id=member.family_id,
            is_in_family=True,
        )
        fee_infos.append(fee_info)
        total_fee += base_fee

    # Apply the family cap
    family_total_fee = min(total_fee, 260.0)

    return (family_total_fee, fee_infos)


def compute_all_fees(members: list[Member], current_year: int) -> dict[str, float]:
    """Compute the final owed amount for each member after family cap.

    Args:
        members: All members.
        current_year: The current year.
    Returns:
        Mapping of member_id to the amount each member owes.
    """
    # Group members by family_id
    families: dict[str, list[Member]] = {}
    individual_members: list[Member] = []

    for member in members:
        if member.family_id and member.family_id.strip():
            if member.family_id not in families:
                families[member.family_id] = []
            families[member.family_id].append(member)
        else:
            individual_members.append(member)

    # Compute fees for individual members
    owed: dict[str, float] = {}

    for member in individual_members:
        fee = compute_individual_fee(member, current_year)
        if fee > 0:
            owed[member.member_id] = fee

    # Compute fees for family members
    for family_id, family_members in families.items():
        family_total_fee, fee_infos = compute_family_cap(family_members, current_year)

        # If family total is 0 (e.g., all honorary), skip
        if family_total_fee == 0:
            continue

        # Calculate the sum of individual fees (before cap)
        sum_individual_fees = sum(fi.base_fee for fi in fee_infos)

        # Each member's proportional share of the capped family fee
        if sum_individual_fees > 0:
            for fi in fee_infos:
                if fi.base_fee > 0:
                    # Proportional share of the capped fee
                    owed[fi.member_id] = family_total_fee * (fi.base_fee / sum_individual_fees)
                else:
                    # Members with 0 fee (e.g., honorary) get 0
                    owed[fi.member_id] = 0.0
        else:
            for fi in fee_infos:
                owed[fi.member_id] = 0.0

    return owed
