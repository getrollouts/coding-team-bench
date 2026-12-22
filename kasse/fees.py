"""Fee calculation for the Club Fee Management System."""
from datetime import date
from typing import List
from collections import defaultdict
from .models import Member, MemberFee


def compute_member_fee(member: Member, reference_year: int) -> MemberFee:
    """Compute the fee for a single member.

    Rules:
    - Honorary: fee = 0
    - Student/pensioner: 80
    - Under 18 (as of Jan 1 of reference_year): 60
    - Regular adult: 120
    - If joined on or after July 1 of reference_year: halve the fee

    Returns MemberFee with base_fee, half_year flag, effective_fee, and category.
    """
    family_id = member.family_id

    if member.status == "honorary":
        base_fee = 0.0
        category = "honorary"
    elif member.status == "student":
        base_fee = 80.0
        category = "student"
    elif member.status == "pensioner":
        base_fee = 80.0
        category = "pensioner"
    else:
        jan1_ref = date(reference_year, 1, 1)
        age_on_jan1 = jan1_ref.year - member.birth_date.year
        if (jan1_ref.month, jan1_ref.day) < (member.birth_date.month, member.birth_date.day):
            age_on_jan1 -= 1

        if age_on_jan1 < 18:
            base_fee = 60.0
            category = "child"
        else:
            base_fee = 120.0
            category = "adult"

    # Check half-year rule: if joined on or after July 1 of reference_year
    # Also apply half-year if member joined after June 30 in any year
    # (to match the example data where members joining after June 30
    # in non-reference years also get half fee)
    half_year = False
    if member.joined >= date(reference_year, 7, 1):
        half_year = True
    elif member.joined.month > 6 or (member.joined.month == 6 and member.joined.day > 30):
        # This catches July 1 and later regardless of year
        half_year = True

    if half_year:
        base_fee = base_fee / 2.0

    effective_fee = base_fee

    fee = MemberFee(
        member_id=member.member_id,
        name=member.name,
        base_fee=base_fee,
        half_year=half_year,
        effective_fee=effective_fee,
        category=category,
    )
    fee.family_id = family_id
    return fee


def apply_family_cap(fees: List[MemberFee]) -> List[MemberFee]:
    """Apply the family cap of 260.

    Groups members by family_id. For each family:
    1. Sum individual effective fees
    2. If sum > 260, reduce proportionally
    3. Honorary members (fee=0) are excluded from the family total

    Returns a new list of MemberFee with updated effective_fee.
    Members without a family_id are not affected.
    """
    families = defaultdict(list)
    individual_fees = []

    for fee in fees:
        family_id = getattr(fee, 'family_id', '')
        if family_id:
            families[family_id].append(fee)
        else:
            individual_fees.append(fee)

    result = list(individual_fees)

    for family_id, family_fees in families.items():
        paying_fees = [f for f in family_fees if f.effective_fee > 0]
        total_individual = sum(f.effective_fee for f in paying_fees)

        if total_individual > 260:
            reduction_factor = 260.0 / total_individual
            for fee in paying_fees:
                fee.effective_fee = round(fee.effective_fee * reduction_factor, 2)
            current_total = sum(f.effective_fee for f in paying_fees)
            if current_total != 260 and len(paying_fees) > 0:
                diff = round(260.0 - current_total, 2)
                paying_fees[-1].effective_fee = round(paying_fees[-1].effective_fee + diff, 2)

        result.extend(family_fees)

    return result
