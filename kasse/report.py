"""Yearly summary report generation for the Sports Club Fee Management System."""


def compute_income_by_category(members: list, matched_payments: list) -> dict:
    """Compute total income received per member category.

    Args:
        members: List of all Member objects.
        matched_payments: List of matched BankPayment objects.

    Returns:
        Dictionary mapping category to total income.
    """
    raise NotImplementedError


def compute_total_owed(members: list) -> float:
    """Compute the total amount still owed by all members.

    Args:
        members: List of all Member objects.

    Returns:
        Total amount owed.
    """
    raise NotImplementedError


def compute_total_expected(members: list) -> float:
    """Compute the total amount that should be received (from all members).

    Args:
        members: List of all Member objects.

    Returns:
        Total expected amount.
    """
    raise NotImplementedError


def generate_summary_report(members: list, matched_payments: list, unmatched_payments: list, current_year: int) -> dict:
    """Generate the complete yearly summary report data.

    Args:
        members: List of all Member objects.
        matched_payments: List of matched BankPayment objects.
        unmatched_payments: List of unmatched payment records.
        current_year: The year for the report.

    Returns:
        Dictionary with summary information.
    """
    raise NotImplementedError
