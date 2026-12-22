"""Reminder letter generation for unpaid members."""

from datetime import date, timedelta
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
    candidates = []
    for balance in balances.values():
        if balance.amount_owed > 0:
            if balance.reminders_sent == 0:
                # First reminder
                candidates.append(balance)
            elif len(balance.reminder_dates) > 0:
                last_reminder_date = balance.reminder_dates[-1]
                days_since_last = (reference_date - last_reminder_date).days
                if days_since_last >= 30:
                    # Second reminder
                    candidates.append(balance)
    return candidates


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
    import os
    from kasse.storage import write_reminder_letter

    candidates = identify_reminder_candidates(balances, reference_date)
    reminded = []

    for balance in candidates:
        member = balance.member
        reminder_number = balance.reminders_sent + 1

        # Write the reminder letter
        letter_filename = f"reminder_{member.member_id}_{reminder_number}.txt"
        letter_path = os.path.join(output_dir, letter_filename)
        write_reminder_letter(letter_path, balance, reminder_number, reference_date)

        # Update balance
        balance.reminders_sent = reminder_number
        balance.reminder_dates.append(reference_date)

        # For second reminder, add 10 fee
        if reminder_number == 2:
            balance.total_fee += 10.0
            balance.amount_owed += 10.0

        reminded.append(balance)

    return reminded
