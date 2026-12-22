"""Match bank payments to members and families for the club fee management program."""

from kasse.models import Member, Payment


def match_payment_to_member(payment: Payment, members: list[Member]) -> list[str]:
    """Match a single payment to one or more member IDs.

    Matching priority:
    1. Member ID in reference field (e.g., "M005")
    2. Family name in reference field (e.g., "Familie Huber")
    3. Sender name fuzzy matching (e.g., "S. Meier" -> "Sandra Meier")

    Args:
        payment: The Payment object.
        members: List of all Member objects.

    Returns:
        List of member_ids that this payment matches. May be empty if unmatched.
    """
    raise NotImplementedError


def match_all_payments(payments: list[Payment], members: list[Member]) -> dict[str, list[float]]:
    """Match all payments to members.

    Args:
        payments: List of all Payment objects.
        members: List of all Member objects.

    Returns:
        Dictionary mapping member_id to a list of payment amounts received.
    """
    raise NotImplementedError
