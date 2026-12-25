"""Module T09: Reminder letters.

Implements:
- send_reminders: Section 8, R-60, R-61, R-62, R-63
"""
from __future__ import annotations

from club_admin.models import Mandate, Member, OpenItem, Reminder, ReminderBlock, ReminderPrev


def send_reminders(
    open_items: list[OpenItem],
    config: dict,
    reminders_prev: list[ReminderPrev],
    reminder_blocks: list[ReminderBlock],
    mandates: list[Mandate],
    members: list[Member],
    year: int,
) -> tuple[list[Reminder], list[OpenItem]]:
    """Send reminder letters."""
    raise NotImplementedError("T09")
