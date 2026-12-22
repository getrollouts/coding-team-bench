"""CSV reading and file writing with atomic writes."""

import csv
import os
import tempfile
from datetime import date
from pathlib import Path

from kasse.models import BankPayment, Member


def read_members(path: str) -> list[Member]:
    """Read and validate members.csv. Returns list of Member objects."""
    required_columns = {"member_id", "name", "birth_date", "address", "email", "joined", "family_id", "status"}
    members = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("members.csv is empty or has no header")
        actual_columns = set(reader.fieldnames)
        missing = required_columns - actual_columns
        if missing:
            raise ValueError(f"members.csv missing columns: {missing}")
        for row in reader:
            member_id = row["member_id"].strip()
            name = row["name"].strip()
            birth_date = date.fromisoformat(row["birth_date"].strip())
            address = row["address"].strip()
            email = row["email"].strip()
            joined = date.fromisoformat(row["joined"].strip())
            family_id = row["family_id"].strip() if row["family_id"].strip() else None
            status = row["status"].strip()
            members.append(Member(
                member_id=member_id,
                name=name,
                birth_date=birth_date,
                address=address,
                email=email,
                joined=joined,
                family_id=family_id,
                status=status,
            ))
    return members


def read_bank(path: str) -> list[BankPayment]:
    """Read and validate bank.csv. Returns list of BankPayment objects."""
    required_columns = {"date", "amount", "sender", "reference"}
    payments = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("bank.csv is empty or has no header")
        actual_columns = set(reader.fieldnames)
        missing = required_columns - actual_columns
        if missing:
            raise ValueError(f"bank.csv missing columns: {missing}")
        for row in reader:
            date_val = date.fromisoformat(row["date"].strip())
            amount = float(row["amount"].strip())
            sender = row["sender"].strip()
            reference = row["reference"].strip()
            payments.append(BankPayment(
                date=date_val,
                amount=amount,
                sender=sender,
                reference=reference,
            ))
    return payments


def _atomic_write(path: str, content: str) -> None:
    """Write content to path atomically using a temp file and rename."""
    output_dir = os.path.dirname(path)
    if not output_dir:
        output_dir = "."
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def write_owed_csv(path: str, balances: list[dict]) -> None:
    """Write owed.csv atomically. One row per member who owes > 0.

    Args:
        path: Output file path for owed.csv
        balances: List of dicts with keys 'member_id' and 'remaining' (the amount owed)
    """
    lines = ["member_id,amount"]
    for b in balances:
        mid = b["member_id"]
        amount = b["remaining"]
        rounded = round(amount, 1)
        if rounded == int(rounded):
            amount_str = str(int(rounded))
        else:
            amount_str = f"{rounded:.1f}"
        lines.append(f"{mid},{amount_str}")
    content = "\n".join(lines) + "\n"
    _atomic_write(path, content)


def write_reminder(path: str, member_id: str, content: str) -> None:
    """Write a reminder letter file atomically."""
    output_path = os.path.join(path, f"{member_id}_reminder.txt")
    _atomic_write(output_path, content)


def write_summary(path: str, content: str) -> None:
    """Write summary.txt atomically."""
    _atomic_write(path, content)
