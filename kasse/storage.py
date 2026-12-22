"""Storage module: read/write CSV files for members and bank payments."""

import csv
import os
from decimal import Decimal
from typing import List

from .models import BankPayment, Member


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(Member(
                member_id=row['member_id'],
                name=row['name'],
                birth_date=row['birth_date'],
                address=row['address'],
                email=row['email'],
                joined=row['joined'],
                family_id=row.get('family_id', '').strip() or None,
                status=row['status'],
            ))
    return members


def read_bank_payments(path: str) -> List[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payments.append(BankPayment(
                date=row['date'],
                amount=Decimal(row['amount']),
                sender=row['sender'],
                reference=row['reference'],
            ))
    return payments


def write_owed_csv(owed: List[tuple], output_dir: str) -> None:
    """Write owed.csv with columns member_id, amount (sorted by member_id).

    Each element of `owed` is (member_id: str, amount: Decimal).
    Only members with amount > 0 are written.
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'owed.csv')
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for member_id, amount in sorted(owed, key=lambda x: x[0]):
            if amount > 0:
                writer.writerow([member_id, f"{amount:.2f}"])
