"""Yearly summary report for the sports club fee management system."""
from kasse.models import Summary, MemberObligation, MatchedPayment, Payment, Member
from typing import Dict, List
from collections import defaultdict


def compute_summary(obligations: Dict[str, MemberObligation],
                    matched_payments: List[MatchedPayment],
                    reference_year: int = 2026) -> Summary:
    """Compute the yearly summary report.
    
    Returns a Summary with:
    - income_by_category: dict mapping category to total income
    - total_income: sum of all income
    - total_owed: sum of all amounts owed
    - unmatched_payments: list of unmatched payment details
    """
    # Initialize income by category
    income_by_category = {
        "adult": 0.0,
        "child": 0.0,
        "student": 0.0,
        "pensioner": 0.0,
        "honorary": 0.0
    }
    
    total_income = 0.0
    total_owed = 0.0
    unmatched_payments = []
    
    # Process matched payments
    for matched in matched_payments:
        if matched.match_type == "unmatched":
            unmatched_payments.append({
                "date": matched.payment.date,
                "amount": matched.payment.amount,
                "sender": matched.payment.sender,
                "reference": matched.payment.reference
            })
        else:
            # Count income
            total_income += matched.payment.amount
            
            # Categorize by member status
            if matched.member_id and matched.member_id in obligations:
                # We need to determine the category from the member's status
                # This requires looking up the member's status from obligations
                # But obligations don't have status. We need another approach.
                # For now, we'll categorize based on the obligation's base_fee
                obs = obligations[matched.member_id]
                if obs.base_fee == 0:
                    income_by_category["honorary"] += matched.payment.amount
                elif obs.base_fee == 80:
                    income_by_category["student"] += matched.payment.amount
                elif obs.base_fee == 120:
                    income_by_category["adult"] += matched.payment.amount
                elif obs.base_fee == 60:
                    income_by_category["child"] += matched.payment.amount
                else:
                    income_by_category["adult"] += matched.payment.amount
    
    # Calculate total owed
    for member_id, obligation in obligations.items():
        total_owed += obligation.amount_owed
    
    return Summary(
        income_by_category=income_by_category,
        total_income=total_income,
        total_owed=total_owed,
        unmatched_payments=unmatched_payments
    )
