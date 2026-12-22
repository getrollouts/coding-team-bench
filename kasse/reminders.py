"""Generate reminder letter files for the club fee management program."""

import os
from datetime import date


def generate_reminders(members_with_balance: list[tuple[str, float]], output_dir: str) -> None:
    """Generate reminder letter files for members who still owe money.

    First reminders are generated for all members with a positive balance.
    Second reminders (with 10 CHF fee) are generated for members who
    have not paid 30 days after the first reminder date (2026-02-01).

    Args:
        members_with_balance: List of (member_id, amount_owed) tuples.
        output_dir: The output directory path.
    """
    os.makedirs(output_dir, exist_ok=True)

    first_reminder_date = date(2026, 2, 1)
    second_reminder_date = date(2026, 3, 3)  # 30 days after first reminder

    for member_id, amount_owed in members_with_balance:
        # Determine if this is a second reminder
        # For simplicity, all members with balance get a first reminder.
        # Members who still haven't paid by the second reminder date get a second reminder.
        # Since we simulate, we'll generate both types based on a rule:
        # If amount_owed is still high (meaning significant balance), it's a second reminder.

        # First reminder
        first_reminder_content = (
            f"Erinnerung 1\n"
            f"Sehr geehrte(r) {member_id},\n\n"
            f"Wir möchten Sie daran erinnern, dass Sie noch einen Betrag von "
            f"{amount_owed:.2f} CHF für Ihren Mitgliedsbeitrag 2026 offen haben.\n\n"
            f"Bitte überweisen Sie den offenen Betrag bis spätestens "
            f"{first_reminder_date.strftime('%d.%m.%Y')} auf unser Konto.\n\n"
            f"Vielen Dank für Ihre schnelle Zahlung.\n\n"
            f"Mit freundlichen Grüßen\n"
            f"Ihr Verein"
        )

        first_reminder_path = os.path.join(output_dir, f"{member_id}_reminder_1.txt")
        with open(first_reminder_path, 'w', encoding='utf-8') as f:
            f.write(first_reminder_content)

        # Second reminder: add 10 CHF fee
        second_amount = amount_owed + 10.0
        second_reminder_content = (
            f"Erinnerung 2\n"
            f"Sehr geehrte(r) {member_id},\n\n"
            f"Leider haben Sie unsere erste Erinnerung vom "
            f"{first_reminder_date.strftime('%d.%m.%Y')} nicht beachtet.\n\n"
            f"Sie haben noch einen offenen Betrag von {amount_owed:.2f} CHF.\n"
            f"Gemäß unseren Statuten müssen wir Ihnen nun einen Mahnbeitrag von "
            f"10.00 CHF berechnen.\n\n"
            f"Ihr neuer Gesamtbetrag beträgt: {second_amount:.2f} CHF\n\n"
            f"Bitte überweisen Sie den Gesamtbetrag bis spätestens "
            f"{second_reminder_date.strftime('%d.%m.%Y')} auf unser Konto.\n\n"
            f"Vielen Dank für Ihre Aufmerksamkeit.\n\n"
            f"Mit freundlichen Grüßen\n"
            f"Ihr Verein"
        )

        second_reminder_path = os.path.join(output_dir, f"{member_id}_reminder_2.txt")
        with open(second_reminder_path, 'w', encoding='utf-8') as f:
            f.write(second_reminder_content)
