"""Shared data types for the club administration system."""
from dataclasses import dataclass, field
from typing import Optional, Any


@dataclass
class Member:
    """Represents a member in the club."""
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
    """Represents a change to a member."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class Fee:
    """Represents a fee for a member."""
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
class OpenItem:
    """Represents an open item for a member."""
    member_id: str
    year: int
    kind: str
    date: str
    amount_original: float
    amount_open: float
    event_id: str = ''  # Added for bookkeeping journal text


@dataclass
class Allocation:
    """Represents a payment allocation."""
    booking_id: str
    date: str
    member_id: str
    rule: str
    item_year: int
    item_kind: str
    amount: float
    item_date: str = ""


@dataclass
class Unmatched:
    """Represents an unmatched bank line."""
    booking_id: str
    date: str
    amount: float
    sender: str
    reference: str
    reason: str


@dataclass
class Credit:
    """Represents a credit for a member."""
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
class JournalEntry:
    """Represents a journal entry."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: float
    text: str


@dataclass
class EventParticipant:
    """Represents an event participant."""
    event_id: str
    reg_id: str
    member_id: str
    guest_name: str
    status: str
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
    """Represents a rejected change."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class Duplicate:
    """Represents a duplicate pair."""
    member_id_a: str
    member_id_b: str
    reason: str


@dataclass
class BankLine:
    """Represents a bank transaction."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


@dataclass
class Mandate:
    """Represents a SEPA mandate."""
    mandate_id: str
    member_id: str
    iban: str
    signed: str
    status: str


@dataclass
class Collection:
    """Represents a direct debit collection."""
    mandate_id: str
    member_id: str
    sequence: str
    amount: float


@dataclass
class PrivacyRequest:
    """Represents a privacy request."""
    request_id: str
    date: str
    member_id: str
    type: str


@dataclass
class PrivacyLogEntry:
    """Represents a privacy log entry."""
    request_id: str
    date: str
    member_id: str
    type: str
    result: str


@dataclass
class Expense:
    """Represents an expense receipt."""
    receipt_id: str
    date: str
    account: str
    amount: float
    text: str
    paid_from: str


@dataclass
class Registration:
    """Represents an event registration."""
    reg_id: str
    event_id: str
    member_id: str
    guest_name: str
    guest_birth_date: str
    registered_at: str
    cancelled_at: str


@dataclass
class Config:
    """Represents the application configuration."""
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
class Report:
    """Represents the yearly report."""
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
    donations: float = 0.0


@dataclass
class Closing:
    """Represents the year-end closing."""
    year: int
    income: float
    expenses: float
    result: float
    balances: dict


@dataclass
class TrialBalance:
    """Represents a trial balance line."""
    account: str
    debit: float
    credit: float
    balance: float


@dataclass
class Owe:
    """Represents an owed amount."""
    member_id: str
    amount: float


@dataclass
class Owe:
    """Represents an owed amount."""
    member_id: str
    amount: float
