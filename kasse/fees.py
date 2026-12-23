"""Module for computing member fees."""

from typing import List
from kasse.models import Member


def compute_member_fee(member: Member, reference_year: int = 2026) -> float:
    """
    Compute the raw annual fee for a single member.
    - Honorary: 0
    - Under 18 (as of reference_year): 60
    - Student/Pensioner (18+): 80
    - Regular (18+): 120
    - Joined on or after July 1 of reference_year: half the above fee.
    """
    raise NotImplementedError


def compute_family_cap(family_members: List[Member], reference_year: int = 2026) -> float:
    """
    Return the capped total fee for a family (max 260).
    Sums individual fees; if > 260, returns 260.
    """
    raise NotImplementedError


def compute_all_fees(members: List[Member], reference_year: int = 2026) -> dict:
    """
    Return a dict mapping member_id -> raw_fee (float).
    Honorary members get 0.0.
    """
    raise NotImplementedError
