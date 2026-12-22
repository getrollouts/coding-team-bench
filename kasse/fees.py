"""Fee calculation for the sports club fee management system."""
from kasse.models import Member, MemberObligation
from typing import List, Dict


def calculate_member_fee(member: Member, reference_year: int = 2026) -> float:
    """Calculate effective fee for a single member before family cap."""
    raise NotImplementedError


def apply_family_cap(families: Dict[str, List[Member]], reference_year: int = 2026) -> Dict[str, float]:
    """Apply 260 family cap. Returns dict member_id -> final_obligation."""
    raise NotImplementedError


def compute_all_obligations(members: List[Member], reference_year: int = 2026) -> Dict[str, MemberObligation]:
    """Main entry. Returns dict member_id -> MemberObligation."""
    raise NotImplementedError
