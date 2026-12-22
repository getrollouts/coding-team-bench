"""Match bank payments to members or families."""

from kasse.models import (
    BankPayment,
    FamilyFee,
    Member,
    PaymentMatch,
    UnmatchedPayment,
)


def match_payments(
    payments: list[BankPayment],
    members: list[Member],
    family_fees: dict[str, FamilyFee],
) -> tuple[list[PaymentMatch], list[UnmatchedPayment]]:
    """Match bank payments to members or families.

    Matching priority:
    1. Member ID in reference (e.g., "M005")
    2. Family name in reference (e.g., "Familie Huber")
    3. Sender name fuzzy match to member name
    4. Unmatched (flagged for review)

    Args:
        payments: List of BankPayment dataclass instances.
        members: List of all Member dataclass instances.
        family_fees: Dictionary mapping family_id to FamilyFee.

    Returns:
        Tuple of (matched_payments, unmatched_payments) where:
        - matched_payments is a list of PaymentMatch instances
        - unmatched_payments is a list of UnmatchedPayment instances
    """
    raise NotImplementedError
