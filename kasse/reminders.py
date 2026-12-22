"""Reminders module: generate reminder letters for members who owe money."""

from kasse.models import Member, ReminderLetter


def generate_reminders(
    members: list[Member],
    member_fees: dict[str, float],
    individual_paid: dict[str, float],
) -> list[ReminderLetter]:
    """Generate reminder letters for members who still owe money.
    Returns a list of ReminderLetter objects.
    For each member with amount_owed > 0, generate a reminder.
    Second reminder adds 10 CHF fee if applicable.
    """
    raise NotImplementedError
