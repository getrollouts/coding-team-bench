"""Yearly summary report generation."""

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import Payment, MemberBalance


def generate_summary(balances: dict[str, "MemberBalance"],
                     unmatched_payments: list["Payment"],
                     reference_date: date) -> str:
    """Generate the yearly summary report as a string.

    The report includes:
    - Total income per category (adults, children, students, pensioners)
    - Total amount still open (unpaid)
    - List of unmatched payments

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.

    Returns:
        The summary report as a formatted string.
    """
    raise NotImplementedError


def write_summary(balances: dict[str, "MemberBalance"],
                  unmatched_payments: list["Payment"],
                  output_dir: str, reference_date: date) -> str:
    """Write the yearly summary report to a file.

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        output_dir: Directory to write the summary report.
        reference_date: The reference date for the report.

    Returns:
        Path to the written summary file.
    """
    raise NotImplementedError
