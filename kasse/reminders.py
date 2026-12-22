"""Reminder letter generation for unpaid members."""

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import MemberBalance


def identify_reminder_candidates(balances: dict[str, "MemberBalance"],
                                  reference_date: date) -> list["MemberBalance"]:
    """Identify members who need reminders.

    A member needs a reminder if:
    - They still owe money (amount_owed > 0)
    - They have not been sent a reminder yet, OR
    - It has been at least 30 days since the last reminder (second reminder adds 10 fee)

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        reference_date: The current date.

    Returns:
        List of MemberBalance objects that need reminders.
    """
    raise NotImplementedError


def send_reminders(balances: dict[str, "MemberBalance"], output_dir: str,
                   reference_date: date) -> list["MemberBalance"]:
    """Send reminder letters and update balances.

    For first-time reminders: write a friendly reminder letter.
    For second reminders (30+ days after first): add a 10 fee and write a second letter.

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        output_dir: Directory to write reminder letters.
        reference_date: The current date.

    Returns:
        List of MemberBalance objects that were reminded.
    """
    raise NotImplementedError
