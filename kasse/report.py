"""Report module: generates the yearly summary report."""

from .models import BankPayment, MatchedPayment, Member, YearlySummary


def calculate_income_by_category(
    members: list, member_fees: dict, matched_payments: list
) -> dict:
    """Calculate income per category (adult, child, student, pensioner).

    Args:
        members: All members.
        member_fees: Dictionary of member_id -> fee amount.
        matched_payments: All matched payments.

    Returns:
        Dictionary mapping category to total income.
    """
    raise NotImplementedError


def calculate_total_outstanding(owed: dict) -> float:
    """Calculate the total outstanding amount.

    Args:
        owed: Dictionary of member_id -> amount owed.

    Returns:
        Total outstanding amount.
    """
    raise NotImplementedError


def generate_yearly_summary(
    members: list,
    member_fees: dict,
    matched_payments: list,
    owed: dict,
    unmatched_payments: list,
    fee_year: int,
) -> YearlySummary:
    """Generate the yearly summary report.

    Args:
        members: All members.
        member_fees: Dictionary of member_id -> fee amount.
        matched_payments: All matched payments.
        owed: Dictionary of member_id -> amount still owed.
        unmatched_payments: Payments that could not be matched.
        fee_year: The fee year.

    Returns:
        A YearlySummary object.
    """
    raise NotImplementedError
