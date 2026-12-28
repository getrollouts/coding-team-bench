"""Shared data types for the club administration system.

All modules share these data structures via the interfaces defined in DESIGN.md.
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import date


@dataclass
class Config:
    """Parsed config.json."""
    year: int
    today: str  # YYYY-MM-DD
    fees: dict  # {class_name: amount}
    family_cap: float
    due_date: str  # YYYY-MM-DD
    collection_date: str  # YYYY-MM-DD
    creditor: dict  # {name, iban, creditor_id}
    return_fee: float
    reminder_fees: dict  # {level: amount}


@dataclass
class Member:
    """A member record from members.csv."""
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
    """A change record from member_changes.csv."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class FeeRecord:
    """A fee record for F-10 (fees.csv)."""
    member_id: str
    year: int
    class_h1: str
    class_h2: str
    fee_h1: float
    fee_h2: float
    discount: float
    family_reduction: float
    fee: float


@dataclass
class RejectedChange:
    """A rejected change from F-03."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class AuditLine:
    """An audit line from F-04."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class DuplicatePair:
    """A duplicate pair from F-02."""
    member_id_a: str
    member_id_b: str
    reason: str  # 'email' or 'name_birth'
