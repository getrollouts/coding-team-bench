"""Shared data types for the club administration system."""
from dataclasses import dataclass, field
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
class MemberChange:
    """Represents a change to a member record."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class BankLine:
    """Represents a bank transaction line."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


@dataclass
class OpenItem:
    """Represents an open item (something owed by a member)."""
    member_id: str
    year: int
    kind: str  # fee, reminder_fee, return_fee, event
    date: str
    amount_original: float
    amount_open: float
    event_id: Optional[str] = None


@dataclass
class FeeRecord:
    """Represents fee computation for a member."""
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
class Allocation:
    """Represents allocation of a payment to open items."""
    booking_id: str
    member_id: str
    item_key: str  # year-kind-date or similar
    amount: float


@dataclass
class CreditRecord:
    """Represents a credit (unallocated amount) for a member."""
    member_id: str
    amount: float


@dataclass
class ReminderRecord:
    """Represents a reminder sent to a member."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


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
class RejectedChange:
    """Represents a rejected member change."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class DuplicateRecord:
    """Represents a probable duplicate."""
    member_id_a: str
    member_id_b: str
    reason: str  # email or name_birth


@dataclass
class OwedRecord:
    """Represents total owed amount for a member."""
    member_id: str
    total_owed: float


@dataclass
class UnmatchedRecord:
    """Represents an unmatched bank line."""
    booking_id: str
    date: str = ""
    amount: float = 0.0
    sender: str = ""
    reference: str = ""
    reason: str = ""


@dataclass
class Config:
    """Represents the program configuration."""
    year: int
    today: str
    fees: dict
    family_cap: float
    due_date: str
    collection_date: str
    creditor: dict
    return_fee: float
    reminder_fees: dict
