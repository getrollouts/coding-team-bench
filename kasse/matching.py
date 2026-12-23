"""Module for matching bank payments to members and families."""

from typing import List, Dict
from kasse.models import BankPayment, Member, MatchResult


def match_payment(payment: BankPayment, members: List[Member],
                  member_fees: dict, payments: dict) -> MatchResult:
    """
    Try to match a single bank payment:
    1. Check if reference contains a member ID (M001, M014, etc.)
    2. Check if reference contains 'Familie' + family name
    3. Try to match by sender name (normalize, case-insensitive, initials, misspellings)
    4. If no match -> unmatched
    """
    raise NotImplementedError


def process_all_payments(bank_payments: List[BankPayment], members: List[Member],
                         member_fees: dict) -> dict:
    """
    Process all bank payments and return a dict mapping member_id -> total_paid.
    """
    raise NotImplementedError
