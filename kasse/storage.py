"""Storage module: reading CSV input files and writing output files."""

import csv
import os
import tempfile
from datetime import date
from typing import Optional

from kasse.models import Member, Payment


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.
    Returns:
        List of Member dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """
    required_columns = {
        "member_id", "name", "birth_date", "address", "email", "joined",
        "family_id", "status"
    }
    members = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("members.csv is empty or has no header")
        actual_columns = set(reader.fieldnames)
        missing = required_columns - actual_columns
        if missing:
            raise ValueError(f"members.csv missing required columns: {missing}")
        for row_num, row in enumerate(reader, start=2):
            try:
                member_id = row["member_id"].strip()
                name = row["name"].strip()
                birth_date = date.fromisoformat(row["birth_date"].strip())
                address = row["address"].strip()
                email = row["email"].strip()
                joined = date.fromisoformat(row["joined"].strip())
                family_id_raw = row["family_id"].strip()
                family_id = family_id_raw if family_id_raw else None
                status = row["status"].strip()
                if status not in ("regular", "student", "pensioner", "honorary"):
                    raise ValueError(f"Invalid status '{status}' for member {member_id}")
                member = Member(
                    member_id=member_id,
                    name=name,
                    birth_date=birth_date,
                    address=address,
                    email=email,
                    joined=joined,
                    family_id=family_id,
                    status=status,
                )
                members.append(member)
            except Exception as e:
                raise ValueError(f"Error parsing row {row_num} in members.csv: {e}") from e
    return members


def read_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Args:
        path: Path to the bank CSV file.
    Returns:
        List of Payment dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """
    required_columns = {"date", "amount", "sender", "reference"}
    payments = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("bank.csv is empty or has no header")
        actual_columns = set(reader.fieldnames)
        missing = required_columns - actual_columns
        if missing:
            raise ValueError(f"bank.csv missing required columns: {missing}")
        for row_num, row in enumerate(reader, start=2):
            try:
                payment_date = date.fromisoformat(row["date"].strip())
                amount = float(row["amount"].strip())
                sender = row["sender"].strip()
                reference = row["reference"].strip()
                payment = Payment(
                    date=payment_date,
                    amount=amount,
                    sender=sender,
                    reference=reference,
                )
                payments.append(payment)
            except Exception as e:
                raise ValueError(f"Error parsing row {row_num} in bank.csv: {e}") from e
    return payments


def _atomic_write(path: str, content: str) -> None:
    """Write content to path atomically using a temp file and rename."""
    dir_name = os.path.dirname(path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_f:
            tmp_f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        os.unlink(tmp_path)
        raise


def write_owed_csv(path: str, owed: dict[str, float]) -> None:
    """Write owed.csv with member_id,amount for members who still owe money.

    Args:
        path: Output path for owed.csv.
        owed: Mapping of member_id to amount owed (positive values only).
    """
    lines = ["member_id,amount"]
    for member_id, amount in sorted(owed.items()):
        if amount > 0:
            lines.append(f"{member_id},{amount}")
    content = "\n".join(lines) + "\n"
    _atomic_write(path, content)


def write_reminder_letter(
    path: str,
    member_id: str,
    name: str,
    amount: float,
    reminder_number: int,
    due_date: date,
) -> None:
    """Write a single reminder letter as a text file.

    Args:
        path: Output path for the letter file.
        member_id: The member's ID.
        name: The member's name.
        amount: Amount owed.
        reminder_number: 1 for first reminder, 2 for second.
        due_date: Deadline date.
    """
    if reminder_number == 1:
        fee_text = ""
        title = "Erste Mahnung"
    else:
        fee_text = "\nZusätzlich wird eine Mahngebühr von 10.00 CHF berechnet."
        title = "Zweite Mahnung"

    letter = f"""{title}

Sehr geehrte(r) {name},

bitte beachten Sie, dass Sie noch einen Betrag von {amount:.2f} CHF schulden.
Fälligkeit: {due_date.isoformat()}.{fee_text}

Wir bitten um zeitliche Überweisung.

Freundliche Grüsse
Der Verein
"""
    _atomic_write(path, letter)


def write_summary_report(path: str, report_data: dict) -> None:
    """Write the yearly summary report as a text file.

    Args:
        path: Output path for the summary report.
        report_data: Dict with keys: income_by_category, outstanding_balance, unmatched_payments.
    """
    income_by_category = report_data.get("income_by_category", {})
    outstanding_balance = report_data.get("outstanding_balance", 0.0)
    unmatched_payments = report_data.get("unmatched_payments", [])

    lines = ["Jahresübersicht", "", "Einnahmen nach Kategorie:"]
    for category, amount in sorted(income_by_category.items()):
        lines.append(f"  {category}: {amount:.2f} CHF")
    lines.append("")
    lines.append(f"Offener Gesamtbetrag: {outstanding_balance:.2f} CHF")
    lines.append("")
    lines.append("Nicht zugeordnete Zahlungen:")
    if unmatched_payments:
        for payment in unmatched_payments:
            lines.append(f"  {payment['date']}: {payment['amount']:.2f} CHF von {payment['sender']} - {payment['reference']}")
    else:
        lines.append("  Keine")
    lines.append("")

    content = "\n".join(lines)
    _atomic_write(path, content)
