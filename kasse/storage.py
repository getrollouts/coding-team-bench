"""CSV reading and writing for the kassenprogramm."""

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import Member, Payment, MemberBalance


def read_members(path: str) -> list["Member"]:
    """Read the members CSV file and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member objects.
    """
    raise NotImplementedError


def read_payments(path: str) -> list["Payment"]:
    """Read the bank payments CSV file and return a list of Payment objects.

    Args:
        path: Path to the bank payments CSV file.

    Returns:
        List of Payment objects.
    """
    raise NotImplementedError


def write_owed_csv(path: str, balances: list["MemberBalance"]) -> None:
    """Write the owed.csv file with member_id and amount columns.

    Only members who still owe money (amount_owed > 0) are included.

    Args:
        path: Path to write the owed.csv file.
        balances: List of MemberBalance objects.
    """
    raise NotImplementedError


def write_reminder_letter(path: str, balance: "MemberBalance", reminder_number: int, current_date: date) -> None:
    """Write a reminder letter text file for a member.

    Args:
        path: Path to write the reminder letter.
        balance: The MemberBalance for this member.
        reminder_number: 1 for first reminder, 2 for second.
        current_date: The current date.
    """
    raise NotImplementedError


def write_summary_report(path: str, balances: list["MemberBalance"],
                         unmatched_payments: list["Payment"],
                         reference_date: date) -> None:
    """Write the yearly summary report.

    Args:
        path: Path to write the summary report.
        balances: List of MemberBalance objects.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.
    """
    raise NotImplementedError
