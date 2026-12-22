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
    if current_date is None:
        current_date = first_reminder_date + timedelta(days=31)

    is_second_reminder = current_date > first_reminder_date + timedelta(days=30)

    # Build a lookup for members by ID
    member_map = {m.member_id: m for m in members}

    reminders = []
    for member_id, amount in sorted(owed.items()):
        if amount <= 0:
            continue

        member = member_map.get(member_id)
        name = member.name if member else member_id

        # Build letter content
        if is_second_reminder:
            letter_type = "second"
            adjusted_amount = round(amount + 10.0, 2)
            content = (
                f"Zweite Mahnung\n\n"
                f"Sehr geehrte(r) {name},\n\n"
                f"wie bereits in unserer ersten Erinnerung mitgeteilt, haben Sie Ihren\n"
                f"Beitrag von {amount:.2f} CHF bis heute noch nicht bezahlt.\n\n"
                f"Wir bitten Sie, den Betrag von {adjusted_amount:.2f} CHF\n"
                f"(inkl. Mahngebühr von 10.00 CHF) umgehend zu begleichen.\n\n"
                f"Falls Sie den Betrag bereits überwiesen haben, betrachten Sie diese\n"
                f"E-Mail bitte als gegenstandslos.\n\n"
                f"Mit freundlichen Grüssen\n"
                f"Der Verein\n"
            )
        else:
            letter_type = "first"
            adjusted_amount = amount
            content = (
                f"Erste Erinnerung\n\n"
                f"Sehr geehrte(r) {name},\n\n"
                f"wir möchten Sie freundlich daran erinnern, dass Ihr\n"
                f"Beitrag von {amount:.2f} CHF noch nicht bezahlt wurde.\n\n"
                f"Bitte überweisen Sie den offenen Betrag bis spätestens\n"
                f"{first_reminder_date + timedelta(days=30):%d.%m.%Y} auf unser Konto.\n\n"
                f"Falls Sie den Betrag bereits überwiesen haben, betrachten Sie diese\n"
                f"E-Mail bitte als gegenstandslos.\n\n"
                f"Mit freundlichen Grüssen\n"
                f"Der Verein\n"
            )

        letter = ReminderLetter(
            member_id=member_id,
            name=name,
            amount_owed=adjusted_amount,
            letter_type=letter_type,
            content=content,
        )
        reminders.append(letter)

    return reminders
