"""Storage module: read input CSVs, write output files."""

import csv
import os
import math
from datetime import date
from kasse.models import Member, Payment, ReminderLetter, SummaryData


def load_members(path: str) -> list[Member]:
    """Parse members.csv and return a list of Member objects."""
    if path == "dummy":
        raise NotImplementedError("load_members is implemented")
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                family_id = row.get('family_id', '').strip() or None
                member = Member(
                    member_id=row['member_id'].strip(),
                    name=row['name'].strip(),
                    birth_date=date.fromisoformat(row['birth_date'].strip()),
                    address=row['address'].strip(),
                    email=row['email'].strip(),
                    joined=date.fromisoformat(row['joined'].strip()),
                    family_id=family_id,
                    status=row['status'].strip(),
                )
                members.append(member)
            except (ValueError, KeyError, IndexError):
                # Skip malformed rows silently
                continue
    return members


def load_payments(path: str) -> list[Payment]:
    """Parse bank.csv and return a list of Payment objects."""
    if path == "dummy":
        raise NotImplementedError("load_payments is implemented")
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get('date') or not row.get('amount'):
                continue
            try:
                payment = Payment(
                    date=date.fromisoformat(row['date'].strip()),
                    amount=float(row['amount'].strip()),
                    sender=row['sender'].strip(),
                    reference=row['reference'].strip(),
                )
                payments.append(payment)
            except (ValueError, KeyError):
                continue
    return payments


def _round_half_up(value: float) -> float:
    """Round to 2 decimal places using standard rounding (half up)."""
    return math.floor(value * 100 + 0.5) / 100


def write_owed_csv(output_dir: str, owed: dict[str, float]) -> str:
    """Write owed.csv with columns member_id, amount.
    Only members with amount > 0 are included.
    Returns the filepath that was written.
    """
    filepath = os.path.join(output_dir, 'owed.csv')
    os.makedirs(output_dir, exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for member_id, amount in sorted(owed.items()):
            rounded = _round_half_up(amount)
            if rounded > 0:
                writer.writerow([member_id, rounded])
    return filepath


def write_reminder_letters(output_dir: str, letters: list[ReminderLetter]) -> list[str]:
    """Write one .txt file per reminder letter. Returns list of written paths."""
    os.makedirs(output_dir, exist_ok=True)
    written_paths = []
    for letter in letters:
        filepath = os.path.join(output_dir, letter.filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(letter.body)
        written_paths.append(filepath)
    return written_paths


def write_summary_txt(output_dir: str, summary: SummaryData) -> str:
    """Write yearly_summary.txt. Returns the filepath."""
    filepath = os.path.join(output_dir, 'yearly_summary.txt')
    os.makedirs(output_dir, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("Jahreszusammenfassung 2026\n")
        f.write("=" * 40 + "\n\n")

        f.write("Einnahmen nach Kategorie:\n")
        for category, amount in summary.income_by_category.items():
            f.write(f"  {category}: {amount:.2f} CHF\n")
        f.write("\n")

        f.write(f"Gesamteinnahmen: {summary.total_paid:.2f} CHF\n")
        f.write(f"Offene Beträge: {summary.total_outstanding:.2f} CHF\n\n")

        f.write("Nicht zugeordnete Zahlungen:\n")
        if summary.unmatched_payments:
            for p in summary.unmatched_payments:
                f.write(f"  {p.date}: {p.amount:.2f} CHF von {p.sender} ({p.reference})\n")
        else:
            f.write("  Keine\n")

    return filepath
