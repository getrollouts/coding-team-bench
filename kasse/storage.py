"""storage.py - Read input CSVs and write output files."""

import csv
from kasse.models import Member, Payment, MemberOwed, ReportData


def load_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            family_id = row.get('family_id', '')
            if family_id == '' or family_id is None:
                family_id = None
            member = Member(
                member_id=row['member_id'],
                name=row['name'],
                birth_date=row['birth_date'],
                address=row['address'],
                email=row['email'],
                joined=row['joined'],
                family_id=family_id,
                status=row['status'],
            )
            members.append(member)
    return members


def load_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects."""
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = Payment(
                date=row['date'],
                amount=float(row['amount']),
                sender=row['sender'],
                reference=row['reference'],
            )
            payments.append(payment)
    return payments


def write_owed_csv(path: str, owed: list[MemberOwed]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""
    sorted_owed = sorted(owed, key=lambda x: x.member_id)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mo in sorted_owed:
            writer.writerow([mo.member_id, f"{mo.amount:.2f}"])


def write_reminder_letter(path: str, member_id: str, name: str, amount: float, reminder_num: int) -> None:
    """Write a text file with a reminder letter for the given member."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f"Erinnerung {reminder_num}\n")
        f.write(f"=" * 40 + "\n")
        f.write(f"Sehr geehrte(r) {name}\n")
        f.write(f"Mitglied {member_id}\n\n")
        f.write(f"Wir möchten Sie daran erinnern, dass Sie noch einen\n")
        f.write(f"Betrag von {amount:.2f} CHF für den Jahresbeitrag offen haben.\n\n")
        if reminder_num == 2:
            f.write(f"Da die erste Erinnerung bereits 30 Tage her ist,\n")
            f.write(f"kommen nun noch 10.00 CHF Gebühren hinzu.\n\n")
        f.write(f"Bitte überweisen Sie den offenen Betrag baldmöglichst.\n\n")
        f.write(f"Freundliche Grüsse\n")
        f.write(f"Der Verein\n")


def write_report(path: str, report: ReportData) -> None:
    """Write the yearly summary report as a text file."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write("Jahresübersicht\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Einnahmen insgesamt: {report.total_income:.2f} CHF\n")
        f.write(f"Offene Beträge insgesamt: {report.total_outstanding:.2f} CHF\n\n")
        f.write("Einnahmen nach Kategorie:\n")
        for category, total in sorted(report.income_by_category.items()):
            f.write(f"  {category}: {total:.2f} CHF\n")
        f.write(f"\nNicht zugeordnete Zahlungen:\n")
        if report.unmatched_payments:
            for p in report.unmatched_payments:
                f.write(f"  {p.date}: {p.amount:.2f} CHF von {p.sender} ({p.reference})\n")
        else:
            f.write("  Keine\n")
