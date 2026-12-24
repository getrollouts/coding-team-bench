"""Shared data types for the club administration system."""
from __future__ import annotations
import csv
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


def round_half_up(value: float | Decimal) -> Decimal:
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_amount(value: float | Decimal) -> str:
    """Format an amount with exactly 2 decimal places and a dot."""
    d = round_half_up(value)
    return str(d)


@dataclass
class Member:
    """Represents a member from members.csv."""
    member_id: str
    first_name: str
    last_name: str
    birth_date: str
    street: str
    zip: str
    city: str
    email: str
    iban: str
    family_id: str
    status: str
    joined: str
    left: str


@dataclass
class MemberChange:
    """Represents a row from member_changes.csv."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class RejectedChange:
    """Represents a rejected member change (F-03)."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class AuditEntry:
    """Represents an audit log entry (F-04)."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class Duplicate:
    """Represents a detected duplicate pair (F-02)."""
    member_id_a: str
    member_id_b: str
    reason: str  # 'email' or 'name_birth'


@dataclass
class OpenItem:
    """Represents an open item (F-24)."""
    member_id: str
    year: int
    kind: str  # 'fee', 'reminder_fee', 'return_fee', 'event'
    date: str  # YYYY-MM-DD
    amount_original: Decimal
    amount_open: Decimal
    event_id: str = ""  # For event items, used in R-30 sorting


@dataclass
class Allocation:
    """Represents a payment allocation (F-20)."""
    booking_id: str
    date: str
    member_id: str
    item_year: int
    item_kind: str
    rule: str
    amount: Decimal


@dataclass
class Reminder:
    """Represents a reminder (F-40)."""
    member_id: str
    year: int
    level: int
    open_amount: Decimal
    fee: Decimal


@dataclass
class FeeRecord:
    """Represents a fee record (F-10)."""
    member_id: str
    year: int
    class_h1: str
    class_h2: str
    fee_h1: Decimal
    fee_h2: Decimal
    discount: Decimal
    family_reduction: Decimal
    fee: Decimal


@dataclass
class JournalEntry:
    """Represents a journal entry (F-30)."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: Decimal
    text: str


@dataclass
class TrialBalance:
    """Represents a trial balance line (F-31)."""
    account: str
    debit: Decimal
    credit: Decimal
    balance: Decimal


@dataclass
class Closing:
    """Represents closing.json (F-32)."""
    year: int
    income: Decimal
    expenses: Decimal
    result: Decimal
    balances: dict


@dataclass
class Config:
    """Represents config.json."""
    year: int
    today: str
    fees: dict[str, int]
    family_cap: int
    due_date: str
    collection_date: str
    creditor: dict
    return_fee: int
    reminder_fees: dict[str, int]


def write_csv_file(filepath: str, rows: list[list[str]], header: list[str]) -> None:
    """Write a CSV file with UTF-8 encoding, comma-separated, \n line endings, no index."""
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)


def write_json_file(filepath: str, data: dict) -> None:
    """Write a JSON file."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


import json
