"""Reminders module: generate reminder letters for members who owe money."""

from datetime import date, timedelta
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
    letters: list[ReminderLetter] = []
    current_date = date(2026, 12, 15)  # Reference date for the current year

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    for member in members:
        fee = member_fees.get(member.member_id, 0.0)
        paid = individual_paid.get(member.member_id, 0.0)
        amount_owed = round(max(0.0, fee - paid), 2)

        if amount_owed <= 0:
            continue

        # Generate reminder letter
        letter_number = 1
        body = (
            f"Sehr geehrte(r) {member.name},\n\n"
            f"wir müssen Sie daran erinnern, dass Sie noch {amount_owed:.2f} CHF "
            f"für Ihren Jahresbeitrag 2026 schulden.\n\n"
            f"Bitte überweisen Sie den Betrag bis in 14 Tagen auf unser Konto.\n\n"
            f"Mit freundlichen Grüssen\n"
            f"Der Vorstand\n"
            f"Sportclub"
        )

        filename = f"reminder_{member.member_id}.txt"

        letter = ReminderLetter(
            member_id=member.member_id,
            member_name=member.name,
            amount_owed=amount_owed,
            letter_number=letter_number,
            body=body,
            filename=filename,
        )
        letters.append(letter)

    return letters
