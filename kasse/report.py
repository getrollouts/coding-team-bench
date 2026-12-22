"""Yearly summary report generation for the Club Fee Management System."""
from typing import List, Dict
from .models import Member, MemberFee, PaymentMatch, YearlySummary


def generate_yearly_summary(
    members: List[Member],
    fees: List[MemberFee],
    matched_payments: List[PaymentMatch],
    owed: Dict[str, float]
) -> YearlySummary:
    """Generate a yearly summary report.

    Computes:
    - income_by_category: total payments received per category
    - total_expected: sum of all effective fees
    - total_received: sum of matched payment amounts
    - total_outstanding: total_expected - total_received
    - unmatched_payments: list of unmatched BankPayment objects
    - family_summaries: per-family breakdown

    Returns a YearlySummary object.
    """
    raise NotImplementedError
