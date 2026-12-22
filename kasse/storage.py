"""CSV reading and file writing with atomic writes."""

import csv
import os
import tempfile
from pathlib import Path

from kasse.models import BankPayment, Member


def read_members(path: str) -> list[Member]:
    """Read and validate members.csv. Returns list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member dataclass instances.

    Raises:
        ValueError: If the CSV is malformed or missing required columns.
    """
    raise NotImplementedError


def read_bank(path: str) -> list[BankPayment]:
    """Read and validate bank.csv. Returns list of BankPayment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of BankPayment dataclass instances.

    Raises:
        ValueError: If the CSV is malformed or missing required columns.
    """
    raise NotImplementedError


def write_owed_csv(path: str, balances: list[dict]) -> None:
    """Write owed.csv atomically. One row per member who owes > 0.

    The file is written to a temporary file first, then renamed to the
    final path to ensure atomicity.

    Args:
        path: Output file path for owed.csv.
        balances: List of dicts with 'member_id' and 'amount' keys.
    """
    raise NotImplementedError


def write_reminder(path: str, member_id: str, content: str) -> None:
    """Write a reminder letter file atomically.

    Args:
        path: Directory path where the reminder file will be written.
        member_id: The member ID (used in the filename).
        content: The reminder letter content.
    """
    raise NotImplementedError


def write_summary(path: str, content: str) -> None:
    """Write summary.txt atomically.

    Args:
        path: Output file path for summary.txt.
        content: The summary text content.
    """
    raise NotImplementedError
