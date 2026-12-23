"""Module for reading and parsing CSV files."""

import csv
from datetime import date
from typing import List
from kasse.models import Member, BankPayment


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            family_id = row.get('family_id', '').strip()
            if not family_id:
                family_id = None
            member = Member(
                member_id=row['member_id'].strip(),
                name=row['name'].strip(),
                birth_date=date.fromisoformat(row['birth_date'].strip()),
                address=row['address'].strip(),
                email=row['email'].strip(),
                joined=date.fromisoformat(row['joined'].strip()),
                family_id=family_id,
                status=row['status'].strip()
            )
            members.append(member)
    return members


def read_bank(path: str) -> List[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
    payments = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = BankPayment(
                date=date.fromisoformat(row['date'].strip()),
                amount=float(row['amount'].strip()),
                sender=row['sender'].strip(),
                reference=row['reference'].strip()
            )
            payments.append(payment)
    return payments
