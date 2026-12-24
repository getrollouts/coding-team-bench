"""Reminder processing module (T10)."""
from __future__ import annotations
from typing import Optional
from .data_types import Reminder


def process_reminders(
    open_items: list[dict],
    members: list[dict],
    config,  # Config object
    reminders_prev: list[dict],
    reminder_blocks: list[dict],
    mandates: list[dict],
    collections_prev: list[dict],
) -> tuple[list[Reminder], list[dict]]:
    """Process reminders (R-60, R-61, R-62, R-63, F-40, F-41).

    Args:
        open_items: List of open items.
        members: List of member records.
        config: Config object.
        reminders_prev: Previous reminder records.
        reminder_blocks: Blocked members.
        mandates: Mandate records.
        collections_prev: Previous collection records.

    Returns:
        Tuple of (reminders, letter_paths).
    """
    raise NotImplementedError


def determine_overdue_days(
    due_date: str,
    join_date: str,
    today: str,
) -> int:
    """Determine how many days overdue a fee is (R-60).

    Args:
        due_date: The due date as YYYY-MM-DD.
        join_date: The member's join date as YYYY-MM-DD.
        today: Today's date as YYYY-MM-DD.

    Returns:
        Number of overdue days.
    """
    raise NotImplementedError


def determine_reminder_level(
    overdue_days: int,
    previous_max_level: int,
) -> int:
    """Determine the reminder level (R-61).

    Args:
        overdue_days: Number of days overdue.
        previous_max_level: Highest previous reminder level.

    Returns:
        New reminder level (0 if not higher than previous).
    """
    raise NotImplementedError


def generate_reminder_letter(
    member: dict,
    config,  # Config object
    level: int,
    year: int,
    open_items_lines: list[str],
    open_amount: float,
    fee: float,
) -> str:
    """Generate a reminder letter (F-41).

    Args:
        member: Member record.
        config: Config object.
        level: Reminder level.
        year: Billed year.
        open_items_lines: Lines for open items.
        open_amount: Total open amount before fee.
        fee: Reminder fee amount.

    Returns:
        Letter text.
    """
    raise NotImplementedError
