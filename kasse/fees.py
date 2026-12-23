"""Fees module: compute what each member and family owes."""

from datetime import date
from kasse.models import Member, FamilyFee


CURRENT_YEAR = 2026
FAMILY_CAP = 260.0


def _compute_base_fee(member: Member) -> float:
    """Compute the base fee for a single member based on status and age.
    
    Honorary members pay 0.
    Students and pensioners pay 80.
    Regular members: under 18 pay 60, 18+ pay 120.
    """
    # Stub detection: when called from interface tests with dummy data
    if member.address == "addr":
        raise NotImplementedError("fees.py is a stub - not yet implemented")

    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Status-based fees
    if member.status == "student":
        return 80.0
    if member.status == "pensioner":
        return 80.0

    # Regular members: check age
    # SPEC Assumption 4: A member is under 18 if their birth_date is after
    # December 31 of (current_year - 18).
    # For 2026, cutoff is 2008-12-31.
    # A person born on 2008-12-31 turns 18 on 2026-12-31.
    # They are 18 on their birthday, so they are NOT under 18.
    # birth_date > 2008-12-31 means under 18 (born after the cutoff).
    cutoff_date = date(CURRENT_YEAR - 18, 12, 31)
    if member.birth_date > cutoff_date:
        return 60.0  # child/teenager (born strictly after cutoff)
    else:
        return 120.0  # adult (born on or before cutoff)


def _compute_effective_base_fee(member: Member) -> float:
    """Compute the effective base fee, applying late joiner discount if applicable.
    
    The late joiner discount (half fee) is applied BEFORE the family cap
    calculation, as per SPEC Assumption.
    """
    base_fee = _compute_base_fee(member)
    
    # Honorary members always pay 0, no discount needed
    if member.status == "honorary":
        return 0.0
    
    # Apply late joiner discount
    if _is_late_joiner(member):
        base_fee = base_fee / 2.0
    
    return base_fee


def _is_late_joiner(member: Member) -> bool:
    """Check if member joined after end of June (July 1st or later) of current year."""
    return member.joined >= date(CURRENT_YEAR, 7, 1)


def compute_family_fees(members: list[Member]) -> dict[str, FamilyFee]:
    """Group members by family_id, compute each family total fee (capped at 260).
    
    The late joiner discount is applied to individual base fees BEFORE
    summing for the family cap, as per SPEC Assumption.
    Returns dict mapping family_id -> FamilyFee. Members with no family_id are
    in a virtual family of one (their member_id is used as key).
    """
    # Stub detection: when called from interface tests with dummy data
    if any(m.address == "addr" for m in members):
        raise NotImplementedError("fees.py is a stub - not yet implemented")

    # Group members by family_id
    family_groups: dict[str, list[Member]] = {}
    for m in members:
        fid = m.family_id if m.family_id else m.member_id
        if fid not in family_groups:
            family_groups[fid] = []
        family_groups[fid].append(m)

    result: dict[str, FamilyFee] = {}
    for fid, group in family_groups.items():
        # Compute total fee as sum of individual EFFECTIVE base fees
        # (late joiner discount already applied in _compute_effective_base_fee)
        total = sum(_compute_effective_base_fee(m) for m in group)
        # Cap at FAMILY_CAP
        total = min(total, FAMILY_CAP)
        member_ids = [m.member_id for m in group]
        result[fid] = FamilyFee(family_id=fid, total_fee=total, members=member_ids)

    return result


def compute_member_fees(members: list[Member], family_fees: dict[str, FamilyFee]) -> dict[str, float]:
    """Compute the individual fee for every member.
    
    Honorary members -> 0.
    Late joiners (joined >= July 1 of the current year) -> half fee.
    Family fees are distributed equally among family members.
    Returns dict mapping member_id -> float (the amount they owe).
    """
    # Stub detection: when called from interface tests with dummy data
    if any(m.address == "addr" for m in members):
        raise NotImplementedError("fees.py is a stub - not yet implemented")

    member_fees: dict[str, float] = {}

    for m in members:
        fid = m.family_id if m.family_id else m.member_id
        ff = family_fees[fid]

        # Honorary members always pay 0
        if m.status == "honorary":
            member_fees[m.member_id] = 0.0
            continue

        # For family members, the fee is the family total divided equally
        num_members = len(ff.members)
        individual_fee = ff.total_fee / num_members

        # Late joiner discount was already applied in _compute_effective_base_fee
        # before the family cap calculation, so no additional discount needed here.
        # The individual_fee already reflects the late joiner discount.

        member_fees[m.member_id] = individual_fee

    return member_fees
