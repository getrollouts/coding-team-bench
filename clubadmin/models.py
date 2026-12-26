"""Shared data types for the club administration system."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Member:
    """A club member."""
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
    """A change to a member record."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class OpenItem:
    """An open item (something a member owes)."""
    member_id: str
    year: int
    kind: str  # fee, event, return_fee, reminder_fee
    date: str
    amount_original: float
    amount_open: float


@dataclass
class Credit:
    """A credit for a member."""
    member_id: str
    amount: float


@dataclass
class BankLine:
    """A bank transaction line."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


@dataclass
class Allocation:
    """A payment allocation."""
    booking_id: str
    date: str
    member_id: str
    rule: str
    item_year: str
    item_kind: str
    amount: float


@dataclass
class Fee:
    """A fee for a member."""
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
class Reminder:
    """A reminder notice."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


@dataclass
class JournalEntry:
    """A journal entry."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: float
    text: str


@dataclass
class EventParticipant:
    """An event participant."""
    event_id: str
    reg_id: str
    member_id: str
    guest_name: str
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
class Collection:
    """A direct debit collection."""
    mandate_id: str
    member_id: str
    sequence: str  # FRST or RCUR
    amount: float


@dataclass
class PrivacyLogEntry:
    """A privacy log entry."""
    request_id: str
    date: str
    member_id: str
    type: str
    result: str


@dataclass
class Config:
    """Application configuration."""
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
    """Annual report."""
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


@dataclass
class Closing:
    """Year-end closing."""
    year: int
    income: float
    expenses: float
    result: float
    balances: dict
