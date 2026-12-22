"""Yearly summary report generation for the Club Fee Management System."""
from typing import List, Dict
from collections import defaultdict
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
    # Calculate total expected from effective fees
    total_expected = sum(f.effective_fee for f in fees)

    # Calculate total received from matched payments
    total_received = 0.0
    income_by_category = defaultdict(float)
    unmatched_payments = []

    for match in matched_payments:
        if match.match_type == "unmatched" or not match.matched_member_ids:
            unmatched_payments.append(match.payment)
        else:
            total_received += match.payment.amount
            # Attribute income to categories based on matched members
            for mid in match.matched_member_ids:
                for f in fees:
                    if f.member_id == mid:
                        income_by_category[f.category] += match.payment.amount
                        break

    # Normalize income_by_category to a regular dict
    income_by_category = dict(income_by_category)

    # Total outstanding is the sum of all owed amounts
    total_outstanding = sum(amt for amt in owed.values() if amt > 0)

    # Build family summaries
    family_members = defaultdict(list)
    for m in members:
        if m.family_id:
            family_members[m.family_id].append(m)

    family_summaries = []
    for family_id in sorted(family_members.keys()):
        mems = family_members[family_id]
        family_expected = sum(f.effective_fee for f in fees if any(m.member_id == f.member_id for m in mems))
        family_owed = sum(owed.get(f.member_id, 0) for f in fees if any(m.member_id == f.member_id for m in mems))
        family_received = family_expected - family_owed
        if family_received < 0:
            family_received = 0

        family_summaries.append({
            "family_id": family_id,
            "expected": round(family_expected, 2),
            "received": round(family_received, 2),
            "outstanding": round(family_owed, 2),
            "members": [m.member_id for m in mems],
        })

    summary = YearlySummary(
        income_by_category=income_by_category,
        total_expected=round(total_expected, 2),
        total_received=round(total_received, 2),
        total_outstanding=round(total_outstanding, 2),
        unmatched_payments=unmatched_payments,
        family_summaries=family_summaries,
    )
    return summary
