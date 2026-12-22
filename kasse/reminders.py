"""Reminder letter generation for the Sports Club Fee Management System."""


def generate_reminder_letter(member, amount_owed: float, reminder_number: int = 1, current_date: str = "") -> str:
    """Generate the content of a reminder letter for a member.

    Args:
        member: The Member object.
        amount_owed: The amount the member owes.
        reminder_number: 1 for first reminder, 2 for second (adds 10 fee).
        current_date: Current date as string for the letter date.

    Returns:
        The reminder letter as a string.
    """
    raise NotImplementedError


def generate_all_reminders(members_with_debt: list, output_dir: str, reminder_number: int = 1) -> list:
    """Generate reminder letters for all members who owe money.

    Args:
        members_with_debt: List of Member objects who still owe money.
        output_dir: Directory where reminder letters will be written.
        reminder_number: 1 for first, 2 for second reminder.

    Returns:
        List of paths to the generated reminder letter files.
    """
    raise NotImplementedError
