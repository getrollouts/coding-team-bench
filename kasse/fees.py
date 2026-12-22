"""Fee calculation for the sports club fee management system."""
from kasse.models import Member, MemberObligation
from typing import List, Dict
from datetime import date


def calculate_member_fee(member: Member, reference_year: int = 2026) -> float:
    """Calculate effective fee for a single member before family cap.

    Fee rules:
    - Honorary members: 0
    - Students: 80
    - Pensioners: 80
    - Regular adults (18+): 120
    - Regular children/teens (under 18): 60
    - If joined on or after July 1 of reference_year: half fee
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Check if the member joined after the end of June (on or after July 1st)
    joined_date = date.fromisoformat(member.joined)
    half_fee = joined_date.year == reference_year and joined_date.month >= 7

    # Determine base fee based on status and age
    if member.status == "student":
        base_fee = 80.0
    elif member.status == "pensioner":
        base_fee = 80.0
    else:  # regular
        # Check age: under 18 if birth year + 18 > reference_year
        birth_year = date.fromisoformat(member.birth_date).year
        if birth_year + 18 > reference_year:
            base_fee = 60.0
        else:
            base_fee = 120.0

    # Apply half fee for late joiners
    if half_fee:
        base_fee = base_fee / 2.0

    return base_fee


def apply_family_cap(families: Dict[str, List[Member]], reference_year: int = 2026) -> Dict[str, float]:
    """Apply 260 family cap. Returns dict member_id -> final_obligation.

    For each family:
    - Calculate individual fees for non-honorary members
    - If total exceeds 260, cap at 260 and distribute proportionally
    - Honorary members have 0 obligation and are excluded from family calc
    """
    result = {}
    family_cap = 260.0

    for family_id, members in families.items():
        # Calculate individual fees for non-honorary members
        individual_fees = {}
        total_individual = 0.0

        for member in members:
            fee = calculate_member_fee(member, reference_year)
            individual_fees[member.member_id] = fee
            if fee > 0:
                total_individual += fee

        # If total is 0 (all honorary), set all to 0
        if total_individual == 0:
            for member in members:
                result[member.member_id] = 0.0
        elif total_individual <= family_cap:
            # No cap needed, each member pays their individual fee
            for member in members:
                result[member.member_id] = individual_fees[member.member_id]
        else:
            # Cap applied: distribute proportionally
            for member in members:
                fee = individual_fees[member.member_id]
                if fee > 0:
                    result[member.member_id] = fee * (family_cap / total_individual)
                else:
                    result[member.member_id] = 0.0

    return result


def compute_all_obligations(members: List[Member], reference_year: int = 2026) -> Dict[str, MemberObligation]:
    """Main entry. Returns dict member_id -> MemberObligation.

    Steps:
    1. Calculate individual fees for all members
    2. Group members by family_id
    3. Apply family cap
    4. Create MemberObligation objects
    """
    # Group members by family_id
    families: Dict[str, List[Member]] = {}
    solo_members: List[Member] = []

    for member in members:
        if member.family_id and member.family_id.strip():
            if member.family_id not in families:
                families[member.family_id] = []
            families[member.family_id].append(member)
        else:
            solo_members.append(member)

    # Apply family cap
    final_obligations = apply_family_cap(families, reference_year)

    # Calculate individual fees
    individual_fees = {}
    for member in members:
        individual_fees[member.member_id] = calculate_member_fee(member, reference_year)

    # Build obligations dict
    obligations: Dict[str, MemberObligation] = {}

    for member in members:
        fee = individual_fees[member.member_id]
        final_obl = final_obligations.get(member.member_id, fee)
        family_cap_applied = False

        # Determine if family cap was applied
        if member.family_id and member.family_id.strip():
            family_cap_applied = fee > 0 and final_obl < fee

        # For honorary members, everything is 0
        if member.status == "honorary":
            final_obl = 0.0
            fee = 0.0

        obligation = MemberObligation(
            member_id=member.member_id,
            name=member.name,
            base_fee=fee,
            effective_fee=fee,
            family_cap_applied=family_cap_applied,
            final_obligation=final_obl,
            total_paid=0.0,
            amount_owed=final_obl,
        )
        obligations[member.member_id] = obligation

    return obligations
