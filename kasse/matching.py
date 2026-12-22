"""Bank payment matching for the Club Fee Management System."""
from typing import List, Dict
from .models import BankPayment, Member, MemberFee, PaymentMatch


def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fees: List[MemberFee]
) -> List[PaymentMatch]:
    """Match bank payments to members or families.

    Matching priority (highest to lowest):
    1. Member ID in reference text -> direct match
    2. Family name in reference ("Familie X", "family X") -> match all family members
    3. Sender name exact match to member name
    4. Sender name fuzzy match (handle misspellings, unicode, name order)
    5. Initial + surname match (e.g. "S. Meier" -> "Sandra Meier")
    6. Title handling ("Hr.", "Fr.", etc.)

    Returns a list of PaymentMatch objects. Unmatched payments have
    match_type="unmatched" and empty matched_member_ids.

    Process payments in chronological order. Each payment is matched
    to the best possible target.
    """
    raise NotImplementedError


def apply_matched_payments(
    matches: List[PaymentMatch],
    member_fees: List[MemberFee]
) -> Dict[str, float]:
    """Apply matched payments to member balances.

    For each match:
    - If matched to a single member, reduce that member balance.
    - If matched to a family, distribute the payment proportionally
      among family members based on their effective fees.
    - Overpayments are truncated (balance = 0, excess is lost).

    Returns a dict mapping member_id to remaining balance (>= 0).
    """
    raise NotImplementedError
