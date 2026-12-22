"""Fee calculation for members and families."""

from datetime import date
from kasse.models import Member, Family, MemberBalance


def calculate_member_fee(member: Member, reference_year: int) -> float:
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
    if member.status == "honorary":
        return 0.0

    birth_date = member.birth_date
    ref_end = date(reference_year, 12, 31)
    if (birth_date.month, birth_date.day) <= (ref_end.month, ref_end.day):
        age = ref_end.year - birth_date.year
    else:
        age = ref_end.year - birth_date.year - 1

    if member.status == "student" or member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "regular":
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0
    else:
        base_fee = 120.0

    joined = member.joined
    june_30 = date(reference_year, 6, 30)
    if joined > june_30:
        if base_fee == 120.0:
            base_fee = 60.0
        elif base_fee == 60.0:
            base_fee = 30.0

    return base_fee


def calculate_family_fee(family: Family, reference_year: int) -> float:
    """Calculate the total fee for a family, capped at 260.

    The family fee is the sum of individual member fees, but never exceeds 260.

    Args:
        family: The Family object.
        reference_year: The year for which to calculate the fee.

    Returns:
        The family fee amount as a float (capped at 260).
    """
    total = sum(calculate_member_fee(member, reference_year) for member in family.members)
    return min(total, 260.0)


def compute_all_balances(members: list[Member], reference_year: int) -> dict[str, MemberBalance]:
    """Compute the initial balance for all members.

    Creates MemberBalance objects with the correct fee for each member.
    For family members, the family cap of 260 is applied proportionally.

    Args:
        members: List of all Member objects.
        reference_year: The year for which to calculate fees.

    Returns:
        Dictionary mapping member_id to MemberBalance.
    """
    families: dict[str | None, list[Member]] = {}
    for member in members:
        fid = member.family_id
        if fid not in families:
            families[fid] = []
        families[fid].append(member)

    balances: dict[str, MemberBalance] = {}

    for member in members:
        individual_fee = calculate_member_fee(member, reference_year)

        if member.family_id is not None:
            family_members = families[member.family_id]
            family = Family(family_id=member.family_id, members=family_members)
            family_fee = calculate_family_fee(family, reference_year)

            total_individual = sum(
                calculate_member_fee(m, reference_year) for m in family_members
            )

            if total_individual > 0:
                proportion = individual_fee / total_individual
                adjusted_fee = family_fee * proportion
            else:
                adjusted_fee = 0.0
        else:
            adjusted_fee = individual_fee

        balance = MemberBalance(
            member=member,
            amount_owed=adjusted_fee,
            total_fee=adjusted_fee,
            total_paid=0.0,
            reminders_sent=0,
            reminder_dates=[]
        )
        balances[member.member_id] = balance

    return balances
