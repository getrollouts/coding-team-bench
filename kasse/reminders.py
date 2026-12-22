"""Generate reminder letter files for unpaid members."""

from datetime import date

from kasse.models import Member, MemberBalance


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
    raise NotImplementedError
