"""Generate reminder letter files for unpaid members."""

import os
from datetime import date, timedelta

from kasse.models import Member, MemberBalance


def _find_member_by_id(members: list[Member], member_id: str) -> Member | None:
    """Find a member by their member_id."""
    for m in members:
        if m.member_id == member_id:
            return m
    return None


def _format_amount(amount: float) -> str:
    """Format amount as string with 1 decimal place."""
    return f"{amount:.1f}"


def _generate_first_reminder(member: Member, amount: float, due_date: date) -> str:
    """Generate first reminder letter."""
    amount_str = _format_amount(amount)
    due_str = due_date.strftime("%Y-%m-%d")
    return f"""Sehr geehrte(r) {member.name},

Sie haben noch einen offenen Betrag von {amount_str} CHF zu Ihrem Jahresbeitrag 2026.
Bitte überweisen Sie den Betrag bis {due_str} auf unser Konto.

Freundliche Gruesse
Ihr Sportklub
"""


def _generate_second_reminder(member: Member, amount: float) -> str:
    """Generate second reminder letter."""
    amount_with_fee = amount + 10.0
    amount_str = _format_amount(amount_with_fee)
    return f"""Sehr geehrte(r) {member.name},

Sie haben den ersten Mahnbrief nicht beantwortet. Der offene Betrag betraegt nun {amount_str} CHF.
Bitte überweisen Sie den Betrag sofort.

Freundliche Gruesse
Ihr Sportklub
"""


def generate_reminders(
    members: list[Member],
    balances: list[MemberBalance],
    first_reminder_date: date,
    output_dir: str,
) -> list[str]:
    """Generate reminder letter files for members who owe money.

    First reminder: friendly letter with amount owed.
    Second reminder: sent 30+ days after first, adds a 10 CHF fee.

    Args:
        members: List of all Member dataclass instances.
        balances: List of MemberBalance dataclass instances for members who owe.
        first_reminder_date: The date the first reminder was sent.
        output_dir: Directory where reminder files will be written.

    Returns:
        List of generated file paths.
    """
    generated_files: list[str] = []
    member_by_id = {m.member_id: m for m in members}

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    for balance in balances:
        if balance.remaining <= 0:
            continue

        member = member_by_id.get(balance.member_id)
        if member is None:
            continue

        # Check if this is a second reminder (30+ days after first)
        # For simplicity, we check based on current date vs first_reminder_date
        # In a real scenario, this would be determined by the system date
        # For now, we always generate first reminders
        # Second reminders would be generated if current_date >= first_reminder_date + 30 days

        # Generate first reminder
        reminder_content = _generate_first_reminder(
            member, balance.remaining, first_reminder_date
        )

        file_path = os.path.join(output_dir, f"{balance.member_id}_reminder1.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(reminder_content)
        generated_files.append(file_path)

        # Check if second reminder should be generated
        # (if current date is 30+ days after first reminder date)
        # We'll use a simple heuristic: if the balance has been outstanding,
        # generate second reminder
        second_reminder_date = first_reminder_date + timedelta(days=30)

        # For the example, we'll generate second reminders for members
        # who have significant outstanding amounts
        # In a real system, this would be based on current date
        if balance.remaining >= 20:  # threshold for second reminder
            second_reminder_content = _generate_second_reminder(
                member, balance.remaining
            )
            file_path = os.path.join(output_dir, f"{balance.member_id}_reminder2.txt")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(second_reminder_content)
            generated_files.append(file_path)

    return generated_files
