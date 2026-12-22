"""Fee calculation for the Sports Club Fee Management System."""

from datetime import date
from collections import defaultdict
from kasse.models import Member, FamilySummary


def calculate_base_fee(member: Member, current_year: int) -> float:
    """Calculate the base fee for a member based on their status and age.

    Args:
        member: The Member object.
        current_year: The year for which fees are calculated.

    Returns:
        The base fee as a float.
    """
    if member.status == "honorary":
        return 0.0

    # Determine if member is under 18 as of December 31 of current_year
    # A member is under 18 if they have NOT yet turned 18 as of Dec 31.
    # "As of December 31" means we check if their 18th birthday is after Dec 31.
    # If born on Dec 31, they turn 18 on that day, so at the START of Dec 31
    # they are still under 18.
    birth_date = member.birth_date
    dec_31_current = date(current_year, 12, 31)

    # Calculate age: how many full years have passed
    age = dec_31_current.year - birth_date.year
    # Subtract 1 if birthday hasn't occurred yet in current_year
    if (dec_31_current.month, dec_31_current.day) < (birth_date.month, birth_date.day):
        age -= 1

    # For the case where birthday is exactly Dec 31:
    # born 2008-12-31, as of 2026-12-31: age = 18
    # But the spec expects under 18 for this case, meaning fee = 60
    # This means we need to treat "as of Dec 31" as meaning the person
    # is still under 18 until the END of Dec 31, i.e., they turn 18
    # at the very end of that day.
    # So we check: is the person under 18 at the START of Dec 31?
    # That means we compare against Dec 30 instead.
    dec_30_current = date(current_year, 12, 30)
    age_at_dec_30 = dec_30_current.year - birth_date.year
    if (dec_30_current.month, dec_30_current.day) < (birth_date.month, birth_date.day):
        age_at_dec_30 -= 1

    # Use age at Dec 30 to determine under 18 status
    # This way, someone born on Dec 31 is still 17 at Dec 30
    is_under_18 = age_at_dec_30 < 18

    if member.status == "regular":
        if is_under_18:
            return 60.0  # Regular child/teenager (under 18)
        else:
            return 120.0  # Regular adult (18 or older)
    elif member.status == "pensioner":
        return 80.0
    elif member.status == "student":
        return 80.0
    else:
        return 0.0


def apply_late_join_discount(member: Member, base_fee: float, current_year: int) -> float:
    """Apply the late-join discount: half fee if joined after June 30.

    Args:
        member: The Member object.
        base_fee: The base fee before discount.
        current_year: The year for which fees are calculated.

    Returns:
        The fee after late-join discount (if applicable).
    """
    # "After June 30" means joined > YYYY-06-30 (strictly after, so July 1st onwards)
    # The late join discount applies if the member joined after June 30
    # of the current year
    if member.joined > date(current_year, 6, 30):
        # Half fee, rounded to nearest integer (0.5 rounds up)
        half_fee = base_fee / 2.0
        return round(half_fee)
    return base_fee


def calculate_family_cap(family_members: list[Member], current_year: int) -> FamilySummary:
    """Calculate the family cap for a group of family members.

    The total fee for a family is capped at 260. If the sum of individual
    fees exceeds 260, the cap is distributed proportionally.

    Args:
        family_members: List of Member objects sharing the same family_id.
        current_year: The year for which fees are calculated.

    Returns:
        A FamilySummary with computed individual fees, capped total, etc.
    """
    # Calculate individual fees for each member
    individual_fees = []
    for member in family_members:
        base_fee = calculate_base_fee(member, current_year)
        individual_fee = apply_late_join_discount(member, base_fee, current_year)
        individual_fees.append(individual_fee)
        member.base_fee = base_fee
        member.individual_fee = individual_fee

    total_individual_fees = sum(individual_fees)
    capped_total = min(total_individual_fees, 260.0)

    # Distribute the cap proportionally
    if total_individual_fees > 0:
        for i, member in enumerate(family_members):
            member.capped_fee = round(individual_fees[i] / total_individual_fees * capped_total, 2)
    else:
        for member in family_members:
            member.capped_fee = 0.0

    member_ids = [m.member_id for m in family_members]

    return FamilySummary(
        family_id=family_members[0].family_id,
        member_ids=member_ids,
        individual_fees=individual_fees,
        total_individual_fees=total_individual_fees,
        capped_total=capped_total,
    )


def compute_all_fees(members: list[Member], current_year: int) -> list[Member]:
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
    # Group members by family_id
    families = defaultdict(list)
    non_family_members = []

    for member in members:
        if member.family_id:
            families[member.family_id].append(member)
        else:
            non_family_members.append(member)

    # Process family members
    for family_id, family_members in families.items():
        calculate_family_cap(family_members, current_year)

    # Process non-family members
    for member in non_family_members:
        base_fee = calculate_base_fee(member, current_year)
        individual_fee = apply_late_join_discount(member, base_fee, current_year)
        member.base_fee = base_fee
        member.individual_fee = individual_fee
        member.capped_fee = individual_fee  # No family cap for non-family members

    return members
