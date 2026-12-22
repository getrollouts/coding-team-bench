"""
Fee calculation for the sports club fee management system.
"""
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
    if member.status == "honorary":
        return 0.0

    joined_date = date.fromisoformat(member.joined)
    half_fee = joined_date.year == reference_year and joined_date.month >= 7

    if member.status == "student":
        base_fee = 80.0
    elif member.status == "pensioner":
        base_fee = 80.0
    else:  # regular
        birth_year = date.fromisoformat(member.birth_date).year
        if birth_year + 18 >= reference_year:
            base_fee = 60.0
        else:
            base_fee = 120.0

    if half_fee:
        base_fee = base_fee / 2.0

    return base_fee


def apply_family_cap(families: Dict[str, List[Member]], reference_year: int = 2026) -> Dict[str, float]:
    """Apply 260 family cap. Returns dict member_id -> final_obligation."""
    result = {}
    family_cap = 260.0

    for family_id, members in families.items():
        individual_fees = {}
        total_individual = 0.0

        for member in members:
            fee = calculate_member_fee(member, reference_year)
            individual_fees[member.member_id] = fee
            if fee > 0:
                total_individual += fee

        if total_individual == 0:
            for member in members:
                result[member.member_id] = 0.0
        elif total_individual <= family_cap:
            for member in members:
                result[member.member_id] = individual_fees[member.member_id]
        else:
            for member in members:
                fee = individual_fees[member.member_id]
                if fee > 0:
                    result[member.member_id] = fee * (family_cap / total_individual)
                else:
                    result[member.member_id] = 0.0

    return result


def compute_all_obligations(members: List[Member], reference_year: int = 2026) -> Dict[str, MemberObligation]:
    """Main entry. Returns dict member_id -> MemberObligation."""
    families: Dict[str, List[Member]] = {}
    solo_members: List[Member] = []

    for member in members:
        if member.family_id and member.family_id.strip():
            if member.family_id not in families:
                families[member.family_id] = []
            families[member.family_id].append(member)
        else:
            solo_members.append(member)

    final_obligations = apply_family_cap(families, reference_year)

    individual_fees = {}
    for member in members:
        individual_fees[member.member_id] = calculate_member_fee(member, reference_year)

    obligations: Dict[str, MemberObligation] = {}

    for member in members:
        fee = individual_fees[member.member_id]
        final_obl = final_obligations.get(member.member_id, fee)
        family_cap_applied = False

        if member.family_id and member.family_id.strip():
            family_cap_applied = fee > 0 and final_obl < fee

        if member.status == "honorary":
            final_obl = 0.0
            fee = 0.0

        obligation = MemberObligation(
            member_id=member.member_id,
            name=member.name,
            base_fee=fee,
            effective_fee=final_obl,
            family_cap_applied=family_cap_applied,
            final_obligation=final_obl,
            total_paid=0.0,
            amount_owed=final_obl,
        )
        obligations[member.member_id] = obligation

    return obligations


def recalculate_amounts_owed(obligations: Dict[str, MemberObligation]) -> None:
    """Recalculate amount_owed for all members based on their final_obligation and total_paid.
    
    This should be called after payments have been distributed to update the
    amount_owed field in each MemberObligation.
    
    Args:
        obligations: Dict of member_id -> MemberObligation
    """
    for member_id, obligation in obligations.items():
        obligation.amount_owed = max(0.0, obligation.final_obligation - obligation.total_paid)
