"""Matching bank payments to members and families."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import Member, Payment, MatchedPayment, MemberBalance


def match_payments(members: list["Member"], payments: list["Payment"]) -> tuple[list["MatchedPayment"], list["Payment"]]:
    """Match bank payments to members and families.

    The function attempts to match each payment to one or more members/families
    based on:
    - Member ID in reference (e.g., "M005")
    - Sender name matching member name (with fuzzy matching for misspellings)
    - Family name in reference (e.g., "Familie Huber")
    - Partial payments (same sender making multiple payments)

    Args:
        members: List of all Member objects.
        payments: List of all Payment objects.

    Returns:
        A tuple of (matched_payments, unmatched_payments).
        matched_payments is a list of MatchedPayment objects.
        unmatched_payments is a list of Payment objects that could not be matched.
    """
    raise NotImplementedError


def apply_payments_to_balances(matched_payments: list["MatchedPayment"],
                                balances: dict[str, "MemberBalance"]) -> None:
    """Apply matched payments to member balances.

    Updates the total_paid and amount_owed fields in MemberBalance objects.
    For family payments, the payment is distributed among family members.

    Args:
        matched_payments: List of MatchedPayment objects.
        balances: Dictionary mapping member_id to MemberBalance.
    """
    raise NotImplementedError
