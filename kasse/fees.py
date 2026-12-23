"""
kasse.fees – Calculate what every member and family owes for the year.
"""
from datetime import date
from collections import defaultdict
from kasse.models import MemberFee


def _compute_base_fee(member, fee_year):
    """Compute the base fee for a member before family cap and half-fee adjustments.
    
    Age is calculated as of January 1 of the fee year.
    A member is under 18 if their birth year is 1999 or later (born >= 1999-01-01).
    """
    if member.status == "honorary":
        return 0.0
    if member.status == "pensioner":
        return 80.0
    if member.status == "student":
        return 80.0
    # Regular members: check age as of January 1 of fee_year
    # A member is under 18 if born >= 1999-01-01
    birth = date.fromisoformat(member.birth_date)
    cutoff = date(1999, 1, 1)
    if birth >= cutoff:
        return 60.0
    return 120.0


def _is_half_fee(member, fee_year):
    """Check if member joined after June 30 of the fee year."""
    joined = date.fromisoformat(member.joined)
    return joined.year == fee_year and joined.month > 6


def calculate_fees(members: list, fee_year: int = 2026) -> dict:
    """Calculate individual and family fees. Returns dict mapping member_id to MemberFee."""
    # Step 1: Calculate individual fees (before family cap)
    member_fees = {}
    for m in members:
        base_fee = _compute_base_fee(m, fee_year)
        if _is_half_fee(m, fee_year):
            individual_fee = round(base_fee / 2.0, 2)
        else:
            individual_fee = base_fee
        member_fees[m.member_id] = MemberFee(
            member_id=m.member_id,
            individual_fee=individual_fee,
            actual_fee=individual_fee,  # will be updated after family cap
            paid=0.0,
            owed=individual_fee,
        )

    # Step 2: Group by family and apply family cap
    families = defaultdict(list)
    for m in members:
        if m.family_id and m.family_id.strip():
            families[m.family_id].append(m.member_id)

    for family_id, member_ids in families.items():
        # Sum individual fees for all members in the family
        total_individual = sum(member_fees[mid].individual_fee for mid in member_ids)
        # Cap at 260
        capped_total = min(total_individual, 260.0)

        # Distribute the capped amount proportionally among members
        # Each member's actual_fee is proportional to their individual_fee
        if total_individual > 0:
            for mid in member_ids:
                proportion = member_fees[mid].individual_fee / total_individual
                member_fees[mid].actual_fee = round(proportion * capped_total, 2)
        else:
            # All individual fees are 0 (e.g., all honorary), actual_fee stays 0
            for mid in member_ids:
                member_fees[mid].actual_fee = 0.0

    # Step 3: Calculate owed (actual_fee - paid, clamped to 0)
    for mid in member_fees:
        member_fees[mid].owed = max(0.0, member_fees[mid].actual_fee - member_fees[mid].paid)

    return member_fees
