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

        # Check if a second reminder is needed
        # A second reminder is sent 30 days after the first reminder
        # If the member still hasn't paid within 30 days of the first reminder date,
        # a second reminder with an additional 10 CHF fee is generated
        letter_number = 1
        second_reminder_needed = False

        # Check if the member's payments are old enough to warrant a second reminder
        # We check if there's any payment for this member and if it's older than 30 days
        # For simplicity, we check if the member has not paid in full and the current
        # date is 30+ days after the start of the year (when payments are typically made)
        # A second reminder adds 10 CHF fee if the member still owes money
        # and the payment deadline has passed
        
        # Check if there are any payments for this member at all
        if paid > 0:
            # If member has made some payment but not in full, check if it's old enough
            # For the second reminder, we add 10 CHF if the member still owes money
            # and the payment was made more than 30 days ago from a reference date
            # Since we don't have access to payment dates here, we use a simpler heuristic:
            # If current_date is more than 30 days from the start of the fee period,
            # and member still owes money, generate second reminder
            if current_date >= date(2026, 1, 1) + timedelta(days=30):
                second_reminder_needed = True
        else:
            # No payments at all - definitely needs a reminder
            # Check if it's been 30+ days since the fee period started
            if current_date >= date(2026, 1, 1) + timedelta(days=30):
                second_reminder_needed = True

        if second_reminder_needed:
            letter_number = 2
            amount_owed += 10.0
            amount_owed = round(amount_owed, 2)

        body = (
            f"Sehr geehrte(r) {member.name},\n\n"
            f"wir m\u00fcssen Sie daran erinnern, dass Sie noch {amount_owed:.2f} CHF "
            f"f\u00fcr Ihren Jahresbeitrag 2026 schulden.\n\n"
        )
        
        if letter_number == 2:
            body += (
                f"Da bisher keine Zahlung eingegangen ist, m\u00fcssen wir Ihnen leider "
                f"eine Mahngeb\u00fchr von 10.00 CHF in Rechnung stellen.\n\n"
                f"Bitte \u00fcberweisen Sie den Gesamtbetrag bis in 14 Tagen auf unser Konto.\n\n"
            )
        else:
            body += (
                f"Bitte \u00fcberweisen Sie den Betrag bis in 14 Tagen auf unser Konto.\n\n"
            )

        body += (
            f"Mit freundlichen Gr\u00fcssen\n"
            f"Der Vorstand\n"
            f"Sportclub\n"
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
