"""Reminder letter generation for the Club Fee Management System."""
from datetime import date, timedelta
from typing import List, Dict, Optional
from .models import Member, ReminderLetter


def generate_reminders(
    owed: Dict[str, float],
    members: List[Member],
    first_reminder_date: date = date(2026, 3, 1),
    current_date: Optional[date] = None
) -> List[ReminderLetter]:
    """Generate reminder letters for members who owe money.

    Rules:
    - Members with amount > 0 get a first reminder.
    - If current_date is more than 30 days after first_reminder_date
      and the member still has not paid, generate a second reminder
      with an additional fee of 10.
    - If current_date is None, use first_reminder_date + 31 days
      as the default (triggering second reminders for all).
    - Friendly, polite tone.

    Returns a list of ReminderLetter objects.
    """
    raise NotImplementedError
