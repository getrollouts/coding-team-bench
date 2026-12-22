"""reminders.py - Generate reminder letters for unpaid members."""

from kasse.models import Member, MemberOwed


def generate_reminders(owed: list[MemberOwed], members: list[Member], output_dir: str) -> list:
    """Generate reminder letters for all members who owe money.

    For each member who owes > 0:
    - First reminder is generated.
    - If a second reminder is needed (30 days after first), add fee of 10.

    Returns a list of dicts with member_id, amount, reminder_num.
    """
    raise NotImplementedError
