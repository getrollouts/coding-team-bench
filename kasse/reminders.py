"""Reminders module: generates reminder letters for members who owe money."""

from datetime import date

from kasse.models import Member


def generate_reminders(
    owed: dict[str, float],
    members: list[Member],
    first_reminder_date: date,
    output_dir: str,
) -> list[str]:
    """Generate reminder letters for members who owe money.

    Generates first reminder letters for all members who owe money.
    For the purpose of this spec, all members who owe money get a first reminder.

    Args:
        owed: Mapping of member_id to amount owed.
        members: List of all members.
        first_reminder_date: The date of the first reminder.
        output_dir: Directory to write letter files.
    Returns:
        List of paths to generated letter files.
    """
    raise NotImplementedError


def generate_second_reminders(
    owed: dict[str, float],
    members: list[Member],
    first_reminder_date: date,
    output_dir: str,
) -> list[str]:
    """Generate second reminder letters with a 10 CHF fee for members who haven't paid.

    Args:
        owed: Mapping of member_id to amount owed (including the 10 CHF fee).
        members: List of all members.
        first_reminder_date: The date of the first reminder.
        output_dir: Directory to write letter files.
    Returns:
        List of paths to generated letter files.
    """
    raise NotImplementedError
