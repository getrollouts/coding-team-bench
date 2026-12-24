"""Shared data types for the club administration system."""
from dataclasses import dataclass, field
from typing import Optional, List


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
    """Represents a member change request."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class FeeRecord:
    """Represents a fee record for a member."""
    member_id: str
    year: int
    class_h1: str
    class_h2: str
    fee_h1: str  # formatted with 2 decimals
    fee_h2: str  # formatted with 2 decimals
    discount: str  # formatted with 2 decimals
    family_reduction: str  # formatted with 2 decimals
    fee: str  # formatted with 2 decimals


@dataclass
class Duplicate:
    """Represents a probable duplicate pair."""
    member_id_a: str
    member_id_b: str
    reason: str  # 'email' or 'name_birth'


@dataclass
class RejectedChange:
    """Represents a rejected member change."""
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
    """Represents the configuration."""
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
    """Represents a discount record."""
    member_id: str
    year: int
    percent: float


@dataclass
class OpenItem:
    """Represents an open item."""
    member_id: str
    year: int
    kind: str
    date: str
    amount_original: float
    amount_open: float


@dataclass
class Allocation:
    """Represents a payment allocation."""
    member_id: str
    year: int
    kind: str
    date: str
    amount: float
    booking_id: str
    payment_date: str


@dataclass
class UnmatchedPayment:
    """Represents an unmatched bank payment."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str


@dataclass
class Credit:
    """Represents a credit record."""
    member_id: str
    amount: float


@dataclass
class Reminder:
    """Represents a reminder."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


@dataclass
class Collection:
    """Represents a collection."""
    mandate_id: str
    member_id: str
    sequence: str
    amount: float


@dataclass
class EventParticipant:
    """Represents an event participant."""
    event_id: str
    reg_id: str
    member_id: str
    guest_name: str
    status: str  # 'place', 'waitlist', 'cancelled', 'cancelled_late'
    fee: float


@dataclass
class EventSummary:
    """Represents an event summary."""
    event_id: str
    name: str
    date: str
    capacity: int
    places_taken: int
    waitlist: int
    income_members: float
    income_guests: float


@dataclass
class JournalEntry:
    """Represents a journal entry."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: float
    text: str


@dataclass
class TrialBalance:
    """Represents a trial balance line."""
    account: str
    debit: float
    credit: float
    balance: float


@dataclass
class PrivacyLog:
    """Represents a privacy log entry."""
    request_id: str
    date: str
    member_id: str
    type: str
    result: str  # 'done', 'refused_member_active', 'refused_open_items', 'unknown_member', 'deleted'


@dataclass
class Report:
    """Represents the report."""
    year: int
    members_total: int
    members_by_class: dict
    joined_in_year: int
    left_in_year: int
    fees_billed: float
    fees_collected: float
    open_total: float
    open_previous_years: float
    event_income: float
    unassigned_receipts: float
