"""Reminder management module (T11)."""
from typing import List, Dict, Any

from clubadmin.data_types import Reminder


def process_reminders(
    members: List[Dict[str, Any]],
    open_items: List[Dict[str, Any]],
    reminders_prev: List[Dict[str, Any]],
    reminder_blocks: List[Dict[str, Any]],
    config: Dict[str, Any],
    today: str,
    year: int,
) -> tuple:
    """Process reminders for overdue members.

    Args:
        members: The current member list.
        open_items: The current open items.
        reminders_prev: Previous reminder records.
        reminder_blocks: Blocked members.
        config: The application configuration.
        today: The reference date.
        year: The billed year.

    Returns:
        A tuple of (reminders, letter_paths, new_open_items).
    """
    raise NotImplementedError


def generate_letter(
    member: Dict[str, Any],
    level: int,
    year: int,
    open_items: List[Dict[str, Any]],
    fee: float,
    open_amount: float,
    config: Dict[str, Any],
) -> str:
    """Generate a reminder letter text.

    Args:
        member: The member record.
        level: The reminder level.
        year: The billed year.
        open_items: The open items.
        fee: The reminder fee.
        open_amount: The open amount before fee.
        config: The application configuration.

    Returns:
        The letter text.
    """
    raise NotImplementedError
