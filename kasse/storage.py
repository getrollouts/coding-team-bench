"""Storage module: reading CSV input files and writing output files."""

from datetime import date
from typing import Optional

from kasse.models import Member, Payment


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.
    Returns:
        List of Member dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """
    raise NotImplementedError


def read_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Args:
        path: Path to the bank CSV file.
    Returns:
        List of Payment dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """
    raise NotImplementedError


def write_owed_csv(path: str, owed: dict[str, float]) -> None:
    """Write owed.csv with member_id,amount for members who still owe money.

    Args:
        path: Output path for owed.csv.
        owed: Mapping of member_id to amount owed (positive values only).
    """
    raise NotImplementedError


def write_reminder_letter(
    path: str,
    member_id: str,
    name: str,
    amount: float,
    reminder_number: int,
    due_date: date,
) -> None:
    """Write a single reminder letter as a text file.

    Args:
        path: Output path for the letter file.
        member_id: The member's ID.
        name: The member's name.
        amount: Amount owed.
        reminder_number: 1 for first reminder, 2 for second.
        due_date: Deadline date.
    """
    raise NotImplementedError


def write_summary_report(path: str, report_data: dict) -> None:
    """Write the yearly summary report as a text file.

    Args:
        path: Output path for the summary report.
        report_data: Dict with keys: income_by_category, outstanding_balance, unmatched_payments.
    """
    raise NotImplementedError
