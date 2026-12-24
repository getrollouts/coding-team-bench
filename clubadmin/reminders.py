"""Reminders and reminder letters (T09)."""
from __future__ import annotations

from clubadmin.data_types import Member, Reminder, OpenItem


def compute_reminders(
    members: list[Member],
    open_items: list[OpenItem],
    config: dict,
    reminders_prev: list[dict],
    reminder_blocks: list[dict],
    mandates: list[dict],
) -> list[Reminder]:
    """Compute reminders (R-60, R-61, R-62, R-63).

    Returns list of Reminder objects.
    """
    raise NotImplementedError


def write_reminder_letters(
    reminders: list[Reminder],
    members: list[Member],
    open_items: list[OpenItem],
    config: dict,
    output_dir: str,
) -> None:
    """Write reminder letter files (F-41)."""
    raise NotImplementedError
