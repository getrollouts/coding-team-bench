"""Payment matching for the sports club fee management system."""
from kasse.models import Payment, MatchedPayment, MemberObligation
from typing import List, Optional


def extract_member_id_from_reference(reference: str) -> Optional[str]:
    """Extract a member ID (M followed by digits) from reference text."""
    raise NotImplementedError


def normalize_name(name: str) -> str:
    """Normalize name for comparison: lowercase, remove titles, strip diacritics."""
    raise NotImplementedError


def match_payment(payment: Payment, members: List[Member]) -> MatchedPayment:
    """Try to match a single bank payment to a member or family."""
    raise NotImplementedError


def match_all_payments(payments: List[Payment], members: List[Member]) -> List[MatchedPayment]:
    """Match all payments. Returns list of MatchedPayment."""
    raise NotImplementedError


def distribute_family_payment(matched: MatchedPayment, obligations: dict) -> None:
    """Distribute family payment proportionally among family members."""
    raise NotImplementedError


def distribute_individual_payment(matched: MatchedPayment, obligations: dict) -> None:
    """Update the member's total_paid for individual payment."""
    raise NotImplementedError
