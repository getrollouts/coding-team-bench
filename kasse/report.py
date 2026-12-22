"""Yearly summary report for the sports club fee management system."""
from kasse.models import Summary, MemberObligation, MatchedPayment
from typing import Dict, List


def compute_summary(obligations: Dict[str, MemberObligation],
                    matched_payments: List[MatchedPayment],
                    reference_year: int = 2026) -> Summary:
    """Compute the yearly summary report."""
    raise NotImplementedError
