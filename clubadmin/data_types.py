"""Shared data types for the club administration system."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from datetime import date


@dataclass
class Config:
    """Parsed config.json."""
    year: int
    today: str  # YYYY-MM-DD
    fees: dict  # fee class -> amount
    family_cap: float
    due_date: str  # YYYY-MM-DD
    collection_date: str  # YYYY-MM-DD
    creditor: dict  # name, iban, creditor_id
    return_fee: float
    reminder_fees: dict  # level -> fee


@dataclass
class Member:
    """A club member."""
    member_id: str
    first_name: str
    last_name: str
    birth_date: str  # YYYY-MM-DD
    street: str
    zip: str
    city: str
    email: str
    iban: str
    family_id: str
    status: str  # regular, student, pensioner, honorary
    joined: str  # YYYY-MM-DD
    left: str  # YYYY-MM-DD, empty if still a member


@dataclass
class Change:
    """A change to a member record."""
    change_id: str
    date: str  # YYYY-MM-DD
    member_id: str
    field: str
    new_value: str  # empty means clear the field


@dataclass
class Fee:
    """Fee computation for a member for a given year."""
    member_id: str
    year: int
    class_h1: str  # fee class for first half
    class_h2: str  # fee class for second half
    fee_h1: float  # 0.00 if not owed
    fee_h2: float  # 0.00 if not owed
    discount: float
    family_reduction: float
    fee: float  # fee_h1 + fee_h2 - discount - family_reduction


@dataclass
class OpenItem:
    """An outstanding item for a member."""
    member_id: str
    year: int
    kind: str  # fee, reminder_fee, return_fee, event
    date: str  # YYYY-MM-DD
    amount_original: float
    amount_open: float


@dataclass
class Allocation:
    """A payment allocation to open items."""
    booking_id: str
    date: str  # YYYY-MM-DD
    member_id: str
    year: int
    kind: str
    amount: float
    rule: str  # R-40, R-41, R-42, R-43, R-45, R-47


@dataclass
class Credit:
    """A credit for a member."""
    member_id: str
    amount: float


@dataclass
class Reminder:
    """A reminder sent to a member."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


@dataclass
class JournalEntry:
    """A journal entry in the bookkeeping."""
    entry_id: int
    date: str  # YYYY-MM-DD
    debit: str  # account number
    credit: str  # account number
    amount: float
    text: str


@dataclass
class BankLine:
    """A bank line from CSV or CAMT."""
    booking_id: str
    date: str  # YYYY-MM-DD
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


@dataclass
class MatchResult:
    """Result of matching a bank line to a member."""
    booking_id: str
    matched_member_id: Optional[str]  # None if unmatched
    rule_applied: Optional[str]  # R-40, R-41, R-42, R-43, R-44, R-45
    member_ids: list[str]  # for R-45
    allocation: list[dict]  # for R-45


@dataclass
class EventParticipant:
    """An event participant."""
    event_id: str
    reg_id: str
    member_id: Optional[str]
    guest_name: Optional[str]
    status: str  # place, waitlist, cancelled, cancelled_late
    fee: float


@dataclass
class EventSummary:
    """Summary of an event."""
    event_id: str
    name: str
    date: str
    capacity: int
    places_taken: int
    waitlist: int
    income_members: float
    income_guests: float


@dataclass
class PrivacyRequest:
    """A privacy request."""
    request_id: str
    date: str
    member_id: str
    request_type: str  # access, delete


@dataclass
class Mandate:
    """A SEPA mandate."""
    mandate_id: str
    member_id: str
    iban: str
    signed: str  # YYYY-MM-DD
    status: str  # active, inactive


@dataclass
class Expense:
    """An expense receipt."""
    receipt_id: str
    date: str
    account: str
    amount: float
    text: str
    paid_from: str  # cash or bank


@dataclass
class Event:
    """An event."""
    event_id: str
    name: str
    date: str  # YYYY-MM-DD
    capacity: int
    fee_member: float
    fee_guest: float
    deadline: str  # YYYY-MM-DD


@dataclass
class Registration:
    """An event registration."""
    reg_id: str
    event_id: str
    member_id: Optional[str]  # empty string for guests
    guest_name: str
    guest_birth_date: str
    registered_at: str  # YYYY-MM-DDTHH:MM:SS
    cancelled_at: str  # YYYY-MM-DDTHH:MM:SS, empty if not cancelled
