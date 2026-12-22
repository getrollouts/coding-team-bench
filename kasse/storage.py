"""CSV reading and writing for the Sports Club Fee Management System."""

import pandas as pd


def read_members(path: str) -> list:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member objects.
    """
    raise NotImplementedError


def read_bank_payments(path: str) -> list:
    """Read bank.csv and return a list of BankPayment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of BankPayment objects.
    """
    raise NotImplementedError


def write_owed_csv(path: str, owed_data: list) -> None:
    """Write owed.csv to the given path.

    Args:
        path: Output path for owed.csv.
        owed_data: List of (member_id, amount) tuples for members who owe money.
    """
    raise NotImplementedError


def write_reminder_letter(path: str, member, amount_owed: float, reminder_number: int = 1) -> None:
    """Write a reminder letter for a member.

    Args:
        path: Output path for the reminder letter.
        member: The Member object for whom the reminder is generated.
        amount_owed: The amount the member owes.
        reminder_number: 1 for first reminder, 2 for second (with fee).
    """
    raise NotImplementedError


def write_summary_report(path: str, summary_data: dict) -> None:
    """Write the yearly summary report.

    Args:
        path: Output path for the summary report.
        summary_data: Dictionary with summary information.
    """
    raise NotImplementedError
