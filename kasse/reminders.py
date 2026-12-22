"""Reminder module: generates reminder letters and applies second reminder fees."""

from datetime import date, timedelta
from pathlib import Path

from .models import Member

FIRST_REMINDER_DATE = date(2026, 8, 1)
SECOND_REMINDER_FEE = 10.0
DAYS_BEFORE_SECOND_REMINDER = 30


def generate_first_reminder(member, amount, output_dir):
    output_path = Path(output_dir) / ("reminder_" + member.member_id + ".txt")
    lines = [
        "Erinnerung 1",
        "",
        "Sehr geehrte(r) " + member.name + ",",
        "",
        "wir moechten Sie freundlich daran erinnern, dass noch ein Betrag von %.2f CHF offen ist." % amount,
        "",
        "Bitte überweisen Sie den offenen Betrag an die folgende Kontonummer:",
        "CH99 0000 0000 0000 0000 0",
        "",
        "Vielen Dank für Ihre rasche Bearbeitung.",
        "",
        "Freundliche Gruesse",
        "Der Sportverein",
    ]
    content = "\n".join(lines)
    output_path.write_text(content)
    return str(output_path)


def generate_second_reminder(member, amount, output_dir):
    total_amount = amount + SECOND_REMINDER_FEE
    output_path = Path(output_dir) / ("reminder2_" + member.member_id + ".txt")
    lines = [
        "Erinnerung 2",
        "",
        "Sehr geehrte(r) " + member.name + ",",
        "",
        "trotz unserer ersten Erinnerung haben wir keinen Zahlungseingang verzeichnet.",
        "",
        "Der offene Betrag betraegt nun %.2f CHF, inklusive einer Mahnung von %.2f CHF." % (total_amount, SECOND_REMINDER_FEE),
        "",
        "Bitte ueberweisen Sie den Gesamtbetrag an die folgende Kontonummer:",
        "CH99 0000 0000 0000 0000 0",
        "",
        "Bitte beachten Sie, dass bei weiterer Verzögerung weitere Kosten anfallen koennen.",
        "",
        "Freundliche Gruesse",
        "Der Sportverein",
    ]
    content = "\n".join(lines)
    output_path.write_text(content)
    return str(output_path)


def apply_reminder_fees(owed, payment_dates, first_reminder_date=FIRST_REMINDER_DATE, days_before_second=DAYS_BEFORE_SECOND_REMINDER, second_fee=SECOND_REMINDER_FEE):
    second_reminder_date = first_reminder_date + timedelta(days=days_before_second)
    updated_owed = dict(owed)
    for member_id, amount in owed.items():
        if amount <= 0:
            continue
        last_payment_date = payment_dates.get(member_id)
        if last_payment_date is None or last_payment_date < second_reminder_date:
            updated_owed[member_id] = round(amount + second_fee, 2)
    return updated_owed
