"""Matching bank payments to members and families."""
from __future__ import annotations
from .models import (
    BankPayment, Member, MemberFee, MatchedPayment, UnmatchedPayment, MemberBalance
)

def match_payments(
    payments: list[BankPayment],
    members: list[Member],
    fees_map: dict[str, MemberFee],
    ref_year: int
) -> tuple[dict[str, list[MatchedPayment]], list[UnmatchedPayment]]:
    """Match bank payments to members/families.
    Returns (dict[member_id, list[MatchedPayment]], list[UnmatchedPayment]).
    """
    raise NotImplementedError


def compute_balances(
    members: list[Member],
    fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]]
) -> dict[str, MemberBalance]:
    """Compute each member balance. Returns dict[member_id, MemberBalance]."""
    raise NotImplementedError
