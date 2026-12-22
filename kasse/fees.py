"""Computing member fees."""
from __future__ import annotations
from datetime import date
from .models import Member, MemberFee


def _compute_individual_fee(member: Member, ref_year: int) -> float:
    """Compute the individual fee for a member before family cap and half-year adjustments."""
    # Determine the base fee based on status
    if member.status == "honorary":
        return 0.0
    elif member.status == "student":
        return 80.0
    elif member.status == "pensioner":
        return 80.0
    elif member.status == "regular":
        # Calculate age on January 1 of the reference year
        jan_1 = date(ref_year, 1, 1)
        birth = member.birth_date
        # Age on Jan 1: if birth_date is on or before Jan 1, the person has had their birthday
        # Age = ref_year - birth_year, but need to check if birthday has passed
        age = ref_year - birth.year
        if (jan_1.month, jan_1.day) < (birth.month, birth.day):
            # Birthday hasn't occurred yet in ref_year
            age -= 1
        if age < 18:
            return 60.0
        else:
            return 120.0
    else:
        # Unknown status, treat as regular adult
        return 120.0


def _apply_half_year(fee: float, member: Member, ref_year: int) -> float:
    """Apply half-year rule if member joined after end of June.

    The half-year rule applies if the member joined after June 30 of the year
    they joined. This means if the joined date is on or after July 1 of the
    year the member joined, they pay half for that year.

    For the reference year, this means: if the member joined after June 30
    (of any year), they pay half for the reference year.
    """
    # "After the end of June" means on or after July 1 of the year they joined
    july_1_in_join_year = date(member.joined.year, 7, 1)
    if member.joined >= july_1_in_join_year:
        return fee / 2.0
    return fee


def compute_fees(members: list[Member], ref_year: int) -> dict[str, MemberFee]:
    """Compute each member fee. Returns dict[member_id, MemberFee].

    Steps:
    1. Compute individual fee for each member (based on status, age, half-year rule)
    2. Group members by family_id (only non-empty family_ids are grouped)
    3. Apply family cap of 260, distributing proportionally
    4. Return dict of member_id -> MemberFee with both individual_fee and effective_fee
    """
    # Step 1: Compute individual fees (after half-year, but before family cap)
    individual_fees = {}
    for member in members:
        base_fee = _compute_individual_fee(member, ref_year)
        half_year_fee = _apply_half_year(base_fee, member, ref_year)
        individual_fees[member.member_id] = half_year_fee

    # Step 2: Group by family_id (only non-empty family_ids form groups)
    families: dict[str, list[str]] = {}
    for member in members:
        fid = member.family_id
        if fid:  # Only group non-empty family_ids
            if fid not in families:
                families[fid] = []
            families[fid].append(member.member_id)

    # Step 3: Apply family cap and compute effective fees
    effective_fees = dict(individual_fees)  # Start with individual fees

    for fid, member_ids in families.items():
        # Sum of individual fees for this family
        family_total = sum(individual_fees[mid] for mid in member_ids)

        if family_total > 260:
            # Apply cap: proportional distribution
            for mid in member_ids:
                if family_total > 0:
                    effective_fees[mid] = individual_fees[mid] * (260.0 / family_total)
                else:
                    effective_fees[mid] = 0.0

    # Step 4: Build result
    result = {}
    for member in members:
        mid = member.member_id
        individual_fee = individual_fees[mid]
        effective_fee = effective_fees[mid]
        result[mid] = MemberFee(
            member_id=mid,
            individual_fee=individual_fee,
            effective_fee=effective_fee,
        )

    return result
