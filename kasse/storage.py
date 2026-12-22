"""CSV reading and safe file writing for the club fee management program."""

import csv
import os
import tempfile
from datetime import date
from decimal import Decimal

from kasse.models import Member, Payment


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member dataclass instances.
    """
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


def read_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of Payment dataclass instances.
    """
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = Payment(
                date=date.fromisoformat(row['date'].strip()),
                amount=Decimal(row['amount'].strip()),
                sender=row['sender'].strip(),
                reference=row['reference'].strip(),
            )
            payments.append(payment)
    return payments


def write_csv_atomic(path: str, headers: list[str], rows: list[list[str]]) -> None:
    """Write a CSV file atomically (write to temp, then rename).

    Args:
        path: Destination file path.
        headers: Column headers for the CSV.
        rows: List of rows, each row is a list of string values.
    """
    dir_name = os.path.dirname(path)
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            for row in rows:
                writer.writerow(row)
        os.replace(tmp_path, path)
    except Exception:
        os.unlink(tmp_path)
        raise


def write_text_atomic(path: str, content: str) -> None:
    """Write a text file atomically (write to temp, then rename).

    Args:
        path: Destination file path.
        content: The text content to write.
    """
    dir_name = os.path.dirname(path)
    fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        os.unlink(tmp_path)
        raise
