"""Fee calculation for the Club Fee Management System."""
from datetime import date
from typing import List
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
    raise NotImplementedError


def apply_family_cap(fees: List[MemberFee]) -> List[MemberFee]:
    """Apply the family cap of 260.

    Groups members by family_id. For each family:
    1. Sum individual effective fees
    2. If sum > 260, reduce proportionally
    3. Honorary members (fee=0) are excluded from the family total

    Returns a new list of MemberFee with updated effective_fee.
    Members without a family_id are not affected.
    """
    raise NotImplementedError
