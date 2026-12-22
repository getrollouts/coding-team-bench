"""Fees module: compute what each member and family owes."""

from kasse.models import Member, FamilyFee


def compute_family_fees(members: list[Member]) -> dict[str, FamilyFee]:
    """Group members by family_id, compute each family total fee (capped at 260).
    Returns dict mapping family_id -> FamilyFee. Members with no family_id are
    in a virtual family of one (their member_id is used as key).
    """
    raise NotImplementedError


def compute_member_fees(members: list[Member], family_fees: dict[str, FamilyFee]) -> dict[str, float]:
    """Compute the individual fee for every member.
    Honorary members -> 0.
    Late joiners (joined >= July 1 of the current year) -> half fee.
    Family fees are distributed equally among family members.
    Returns dict mapping member_id -> float (the amount they owe).
    """
    raise NotImplementedError
