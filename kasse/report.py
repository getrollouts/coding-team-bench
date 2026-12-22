"""Generating yearly summary report."""
from __future__ import annotations
from .models import Member, MemberFee, MatchedPayment, MemberBalance

def generate_summary(
    members: list[Member],
    fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]],
    balances: dict[str, MemberBalance],
    output_dir: str
) -> None:
    """Generate a yearly summary report in output_dir."""
    raise NotImplementedError
