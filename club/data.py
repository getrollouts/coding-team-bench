"""Shared data types for the club administration system."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Member:
    """Represents a club member."""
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
class Change:
    """Represents a change to a member record."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class Fee:
    """Represents a fee calculation for a member."""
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
class Duplicate:
    """Represents a pair of probable duplicate members."""
    member_id_a: str
    member_id_b: str
    reason: str  # 'email' or 'name_birth'


@dataclass
class RejectedChange:
    """Represents a rejected change."""
    change_id: str
    member_id: str
    field: str
    reason: str  # 'unknown_member' or 'unknown_field'


@dataclass
class AuditEntry:
    """Represents an audit log entry."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class Config:
    """Represents the configuration from config.json."""
    year: int
    today: str
    fees: dict
    family_cap: float
    due_date: str
    collection_date: str
    creditor: dict
    return_fee: float
    reminder_fees: dict


@dataclass
class Discount:
    """Represents a discount for a member."""
    member_id: str
    year: int
    percent: float
