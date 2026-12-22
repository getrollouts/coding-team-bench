"""Matching module: matches bank payments to members and families."""

from kasse.models import MatchedPayment, Member, Payment


def match_payments(payments: list[Payment], members: list[Member]) -> list[MatchedPayment]:
    """Match bank payments to members or families.

    Matching priority:
    1. Member ID in reference
    2. Family name in reference
    3. Fuzzy name match on sender

    Args:
        payments: List of Payment objects from bank.csv.
        members: List of Member objects from members.csv.
    Returns:
        List of MatchedPayment objects.
    """
    raise NotImplementedError


def get_member_payments(member_id: str, matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments matched to a specific member.

    Args:
        member_id: The member's ID.
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of Payment objects for this member.
    """
    raise NotImplementedError


def get_family_payments(family_id: str, matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments matched to a specific family.

    Args:
        family_id: The family ID.
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of Payment objects for this family.
    """
    raise NotImplementedError


def get_unmatched_payments(matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments that could not be matched.

    Args:
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of unmatched Payment objects.
    """
    raise NotImplementedError
