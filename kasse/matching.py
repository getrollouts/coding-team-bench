"""Payment matching module: assign bank payments to members/families."""

from decimal import Decimal
from typing import Dict, List, Tuple

from .models import BankPayment, Member, UnmatchedPayment


def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fee_map: dict,
) -> Tuple[Dict[str, Decimal], List[UnmatchedPayment]]:
    """Match bank payments to members/families.

    Args:
        payments: list of BankPayment objects.
        members: list of Member objects.
        fee_map: dict from calculate_fees, {member_id: owed_amount}.

    Returns:
        A tuple (paid_map, unmatched_payments):
        - paid_map: dict mapping member_id (str) to total paid (Decimal).
        - unmatched_payments: list of UnmatchedPayment objects.

    Matching priority (first match wins):
        1. Member ID in reference field (e.g. "M005").
        2. Family payment: reference contains "Familie" (case-insensitive).
        3. Sender name matching: fuzzy match against member name/email.
           Handles: umlaut normalization, abbreviated names, reversed names,
           titles (Hr., Fr., Dr.), misspellings.
        4. Unmatched: recorded as UnmatchedPayment.

    Split payments: multiple payments to the same member/family are summed.
    Overpayments: paid amount is capped at the owed amount (no refunds).
    Family payments: distributed proportionally among family members
    based on their effective (post-cap) amounts.
    """
    raise NotImplementedError
