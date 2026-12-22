"""CSV reading and writing for the Sports Club Fee Management System."""

import csv
import os
import tempfile
from datetime import date

import pandas as pd

from kasse.models import BankPayment, Member


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member objects.
    """
    df = pd.read_csv(path)
    members = []
    for _, row in df.iterrows():
        member = Member(
            member_id=str(row["member_id"]).strip(),
            name=str(row["name"]).strip(),
            birth_date=date.fromisoformat(str(row["birth_date"])),
            address=str(row["address"]).strip(),
            email=str(row["email"]).strip() if pd.notna(row["email"]) else "",
            joined=date.fromisoformat(str(row["joined"])),
            family_id=str(row["family_id"]).strip() if pd.notna(row["family_id"]) else "",
            status=str(row["status"]).strip(),
        )
        members.append(member)
    return members


def read_bank_payments(path: str) -> list[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of BankPayment objects.
    """
    df = pd.read_csv(path)
    payments = []
    for _, row in df.iterrows():
        payment = BankPayment(
            date=date.fromisoformat(str(row["date"])),
            amount=float(row["amount"]),
            sender=str(row["sender"]).strip(),
            reference=str(row["reference"]).strip(),
        )
        payments.append(payment)
    return payments


def write_owed_csv(path: str, owed_data: list[tuple[str, float]]) -> None:
    """Write owed.csv to the given path.

    Args:
        path: Output path for owed.csv.
        owed_data: List of (member_id, amount) tuples for members who owe money.
    """
    # Write to a temporary file first, then move to final location for data integrity.
    dir_name = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["member_id", "amount"])
            for member_id, amount in owed_data:
                writer.writerow([member_id, f"{amount:.2f}"])
        os.replace(tmp_path, path)
    except BaseException:
        # Clean up temp file on failure
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def write_reminder_letter(
    path: str, member: Member, amount_owed: float, reminder_number: int = 1
) -> None:
    """Write a reminder letter for a member.

    Args:
        path: Output path for the reminder letter.
        member: The Member object for whom the reminder is generated.
        amount_owed: The amount the member owes.
        reminder_number: 1 for first reminder, 2 for second (with fee).
    """
    letter = f"""Liebe(r) {member.name},

wir möchten Sie daran erinnern, dass noch einen offenen Betrag von {amount_owed:.2f} CHF für das Jahr 2026 aussteht.

{'Bei der zweiten Erinnerung kommt eine Gebühr von 10 CHF hinzu.' if reminder_number == 2 else ''}

Bitte überweisen Sie den offenen Betrag so schnell wie möglich auf unser Konto.

Vielen Dank für Ihre rasche Bearbeitung.

Freundliche Grüsse
Ihr Sportverein
"""
    # Write to a temporary file first, then move to final location for data integrity.
    dir_name = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(letter)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def write_summary_report(path: str, summary_data: dict) -> None:
    """Write the yearly summary report.

    Args:
        path: Output path for the summary report.
        summary_data: Dictionary with summary information.
    """
    lines = []
    lines.append("Jahresbericht Sportverein")
    lines.append("=" * 40)
    lines.append("")

    # Income by category
    lines.append("Einnahmen nach Kategorie:")
    income_by_category = summary_data.get("income_by_category", {})
    for category, amount in sorted(income_by_category.items()):
        lines.append(f"  {category}: {amount:.2f} CHF")
    lines.append("")

    # Totals
    lines.append("Zusammenfassung:")
    lines.append(f"  Erwarteter Gesamtbetrag: {summary_data.get('total_expected', 0):.2f} CHF")
    lines.append(f"  Erhaltener Gesamtbetrag: {summary_data.get('total_received', 0):.2f} CHF")
    lines.append(f"  Offener Betrag: {summary_data.get('total_owed', 0):.2f} CHF")
    lines.append(f"  Anzahl Mitglieder: {summary_data.get('members_count', 0)}")
    lines.append("")

    # Unmatched payments
    unmatched = summary_data.get("unmatched_payments", [])
    if unmatched:
        lines.append("Nicht zugeordnete Zahlungen:")
        for payment in unmatched:
            if hasattr(payment, "date"):
                date_str = payment.date.isoformat() if payment.date else ""
            else:
                date_str = str(payment.get("date", ""))
            if hasattr(payment, "amount"):
                amount = payment.amount
            else:
                amount = payment.get("amount", 0)
            if hasattr(payment, "sender"):
                sender = payment.sender
            else:
                sender = payment.get("sender", "")
            if hasattr(payment, "reference"):
                reference = payment.reference
            else:
                reference = payment.get("reference", "")
            lines.append(f"  {date_str}: {amount:.2f} CHF von {sender} – {reference}")
        lines.append("")

    report_text = "\n".join(lines) + "\n"

    # Write to a temporary file first, then move to final location for data integrity.
    dir_name = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(report_text)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
