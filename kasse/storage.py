"""Data I/O module: reading CSV files and writing output files."""

from pathlib import Path

from .models import BankPayment, Member, MemberOwed, YearlySummary


def read_members(path: Path) -> list:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member objects.
    """
    raise NotImplementedError


def read_bank_payments(path: Path) -> list:
    """Read bank.csv and return a list of BankPayment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of BankPayment objects.
    """
    raise NotImplementedError


def write_owed_csv(path: Path, owed: list) -> None:
    """Write owed.csv with member_id and amount columns.

    Args:
        path: Output path for owed.csv.
        owed: List of MemberOwed for members who owe money.
    """
    raise NotImplementedError


def write_reminder_letter(
    path: Path,
    member_id: str,
    name: str,
    amount: float,
    is_second: bool = False,
    email: str = "",
) -> None:
    """Write a reminder letter text file for a member.

    Args:
        path: Output path for the reminder letter.
        member_id: The member's ID.
        name: The member's name.
        amount: The amount owed.
        is_second: Whether this is a second reminder (adds fee of 10).
        email: The member's email (for header info).
    """
    raise NotImplementedError


def write_yearly_summary(path: Path, summary: YearlySummary) -> None:
    """Write the yearly summary report.

    Args:
        path: Output path for the summary file.
        summary: The YearlySummary object.
    """
    raise NotImplementedError
