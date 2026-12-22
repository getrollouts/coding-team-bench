"""Reminder module: generates reminder letters and applies second reminder fees."""

from datetime import date, timedelta

from .models import Member

FIRST_REMINDER_DATE = date(2026, 8, 1)
SECOND_REMINDER_FEE = 10.0
DAYS_BEFORE_SECOND_REMINDER = 30


def generate_first_reminder(member: Member, amount: float, output_dir: str) -> str:
    """Generate a first reminder letter for a member.

    Args:
        member: The member who owes money.
        amount: The amount owed.
        output_dir: The output directory path.

    Returns:
        The path to the written reminder letter.
    """
    raise NotImplementedError


def generate_second_reminder(member: Member, amount: float, output_dir: str) -> str:
    """Generate a second reminder letter with additional fee for a member.

    The second reminder is sent if the member has not paid within
    DAYS_BEFORE_SECOND_REMINDER days after FIRST_REMINDER_DATE.

    Args:
        member: The member who owes money.
        amount: The amount owed (before adding second reminder fee).
        output_dir: The output directory path.

    Returns:
        The path to the written second reminder letter.
    """
    raise NotImplementedError


def apply_reminder_fees(
    owed: dict,
    payment_dates: dict,
    first_reminder_date: date = FIRST_REMINDER_DATE,
    days_before_second: int = DAYS_BEFORE_SECOND_REMINDER,
    second_fee: float = SECOND_REMINDER_FEE,
) -> dict:
    """Apply second reminder fees to members who have not paid in time.

    Args:
        owed: Dictionary of member_id -> amount owed.
        payment_dates: Dictionary of member_id -> last payment date.
        first_reminder_date: When the first reminder was sent.
        days_before_second: Days after first reminder before second fee applies.
        second_fee: The additional fee for the second reminder.

    Returns:
        Updated owed dictionary with second reminder fees applied.
    """
    raise NotImplementedError
