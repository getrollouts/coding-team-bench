"""Reminders and letters (F-40, F-41)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import (
    Member, Config, OpenItem, ReminderRecord, RejectedChange
)


def compute_reminder_level(overdue_days: int, prev_level: int) -> int:
    """Compute the reminder level based on overdue days (R-61).

    Args:
        overdue_days: Number of overdue days.
        prev_level: Previous highest reminder level.

    Returns:
        The new reminder level (0 if no reminder).
    """
    raise NotImplementedError


def should_skip_reminder(
    member_id: str,
    reminder_blocks: List[Dict[str, str]],
    open_amount: float,
    config: Config,
    members: List[Member],
) -> bool:
    """Determine if a reminder should be skipped (R-62).

    Args:
        member_id: The member ID.
        reminder_blocks: List of blocked members.
        open_amount: Total open amount.
        config: Program configuration.
        members: List of Member objects.

    Returns:
        True if the reminder should be skipped.
    """
    raise NotImplementedError


def process_reminders(
    members: List[Member],
    config: Config,
    open_items: List[OpenItem],
    reminder_blocks: List[Dict[str, str]],
    reminders_prev: List[Dict[str, str]],
) -> tuple:
    """Process all reminders.

    Args:
        members: List of Member objects.
        config: Program configuration.
        open_items: List of OpenItem objects.
        reminder_blocks: List of blocked members.
        reminders_prev: Previous reminders from input.

    Returns:
        Tuple of (reminders, letter_paths).
    """
    raise NotImplementedError


def write_reminders(
    reminders: List[ReminderRecord],
    output_dir: str,
) -> None:
    """Write reminders.csv to output_dir.

    Args:
        reminders: List of ReminderRecord objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError


def write_reminder_letter(
    member: Member,
    reminder: ReminderRecord,
    open_items: List[OpenItem],
    output_dir: str,
) -> None:
    """Write a reminder letter to letters/<member_id>.txt.

    Args:
        member: The Member object.
        reminder: The ReminderRecord.
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
