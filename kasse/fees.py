"""Computing member fees."""
from __future__ import annotations
from .models import Member, MemberFee

def compute_fees(members: list[Member], ref_year: int) -> dict[str, MemberFee]:
    """Compute each member fee. Returns dict[member_id, MemberFee]."""
    raise NotImplementedError
