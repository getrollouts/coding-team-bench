"""Data I/O module: reading CSV files and writing output files."""

import csv
from datetime import date
from pathlib import Path

from .models import BankPayment, Member, MemberOwed, YearlySummary


def read_members(path: Path) -> list:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = Member(
                member_id=row['member_id'].strip(),
                name=row['name'].strip(),
                birth_date=date.fromisoformat(row['birth_date'].strip()),
                address=row['address'].strip(),
                email=row['email'].strip(),
                joined=date.fromisoformat(row['joined'].strip()),
                family_id=row['family_id'].strip() if row['family_id'].strip() else None,
                status=row['status'].strip(),
            )
            members.append(member)
    return members


def read_bank_payments(path: Path) -> list:
    """Read bank.csv and return a list of BankPayment objects."""
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = BankPayment(
                date=date.fromisoformat(row['date'].strip()),
                amount=float(row['amount'].strip()),
                sender=row['sender'].strip(),
                reference=row['reference'].strip(),
            )
            payments.append(payment)
    return payments


def write_owed_csv(path: Path, owed: list) -> None:
    """Write owed.csv with member_id and amount columns."""
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for member_owed in sorted(owed, key=lambda x: x.member_id):
            writer.writerow([member_owed.member_id, f"{member_owed.amount:.2f}"])


def write_reminder_letter(
    path: Path,
    member_id: str,
    name: str,
    amount: float,
    is_second: bool = False,
    email: str = "",
) -> None:
    """Write a reminder letter text file for a member."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f"Erinnerung {member_id}\n")
        f.write(f"Sehr geehrte(r) {name}\n")
        if email:
            f.write(f"{email}\n")
        f.write(f"\n")
        if is_second:
            f.write("Zweite Erinnerung\n")
            f.write("=" * 40 + "\n")
            f.write(f"Wir müssen Sie leider daran erinnern, dass Sie immer noch {amount:.2f} CHF Schulden haben.\n")
            f.write("Da wir keine Zahlung erhalten haben, kommt eine Gebühr von 10.00 CHF hinzu.\n")
        else:
            f.write("Erste Erinnerung\n")
            f.write("=" * 40 + "\n")
            f.write(f"Wir möchten Sie freundlich daran erinnern, dass Sie noch {amount:.2f} CHF Schulden haben.\n")
        f.write(f"\n")
        f.write(f"Bitte überweisen Sie den Betrag an die folgende Kontonummer.\n")
        f.write(f"Vielen Dank für Ihre Zahlung.\n")
        f.write(f"\n")
        f.write(f"Mit freundlichen Grüßen\n")
        f.write(f"Sportclub Kasse\n")


def write_yearly_summary(path: Path, summary: YearlySummary) -> None:
    """Write the yearly summary report."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f"Jahresübersicht {summary.fee_year}\n")
        f.write("=" * 40 + "\n")
        f.write(f"\n")
        f.write("Einnahmen nach Kategorie:\n")
        f.write(f"  Erwachsene: {summary.income_adults:.2f} CHF\n")
        f.write(f"  Kinder/Jugendliche: {summary.income_children:.2f} CHF\n")
        f.write(f"  Studierende: {summary.income_students:.2f} CHF\n")
        f.write(f"  Pensionäre: {summary.income_pensioners:.2f} CHF\n")
        f.write(f"\n")
        f.write(f"Gesamt bezahlt: {summary.total_paid:.2f} CHF\n")
        f.write(f"Gesamt offen: {summary.total_outstanding:.2f} CHF\n")
        f.write(f"\n")
        f.write("Nicht zugeordnete Zahlungen:\n")
        for payment in summary.unmatched_payments:
            f.write(f"  {payment.date}: {payment.amount:.2f} CHF von {payment.sender} - {payment.reference}\n")
