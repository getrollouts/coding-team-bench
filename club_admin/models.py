"""Shared data types for the club administration system.

All input/output schemas as pydantic models and dataclasses.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# =============================================================================
# Input models
# =============================================================================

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
class OpenItemPrev:
    """An open item from open_items_prev.csv."""
    member_id: str
    year: int
    kind: str
    amount: float


@dataclass
class CreditPrev:
    """A previous credit from credits_prev.csv."""
    member_id: str
    amount: float


@dataclass
class Discount:
    """A discount from discounts.csv."""
    member_id: str
    year: int
    percent: float


@dataclass
class BankLine:
    """A bank line from bank_*.csv or camt_*.xml."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


@dataclass
class Expense:
    """An expense from expenses.csv."""
    receipt_id: str
    date: str
    account: str
    amount: float
    text: str
    paid_from: str


@dataclass
class OpeningBalance:
    """An opening balance from opening_balances.csv."""
    account: str
    balance: float


@dataclass
class ReminderPrev:
    """A previous reminder from reminders_prev.csv."""
    member_id: str
    year: int
    level: int
    date: str


@dataclass
class ReminderBlock:
    """A reminder block from reminder_blocks.csv."""
    member_id: str
    reason: str


@dataclass
class Mandate:
    """A mandate from mandates.csv."""
    mandate_id: str
    member_id: str
    iban: str
    signed: str
    status: str


@dataclass
class CollectionPrev:
    """A previous collection from collections_prev.csv."""
    mandate_id: str
    date: str


@dataclass
class Event:
    """An event from events.csv."""
    event_id: str
    name: str
    date: str
    capacity: int
    fee_member: float
    fee_guest: float
    deadline: str


@dataclass
class Registration:
    """A registration from registrations.csv."""
    reg_id: str
    event_id: str
    member_id: str
    guest_name: str
    guest_birth_date: str
    registered_at: str
    cancelled_at: str


@dataclass
class PrivacyRequest:
    """A privacy request from privacy_requests.csv."""
    request_id: str
    date: str
    member_id: str
    type: str


@dataclass
class Config:
    """Configuration from config.json."""
    year: int
    today: str
    fees: dict[str, float]
    family_cap: float
    due_date: str
    collection_date: str
    creditor: dict
    return_fee: float
    reminder_fees: dict[str, float]


# =============================================================================
# Output models
# =============================================================================

@dataclass
class Fee:
    """A fee record (F-10)."""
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
    """An open item (F-24)."""
    member_id: str
    year: int
    kind: str
    date: str
    amount_original: float
    amount_open: float


@dataclass
class Allocation:
    """A payment allocation (F-20)."""
    booking_id: str
    date: str
    member_id: str
    rule: str
    item_year: int
    item_kind: str
    amount: float


@dataclass
class Credit:
    """A credit record (F-22)."""
    member_id: str
    amount: float


@dataclass
class Reminder:
    """A reminder record (F-40)."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


@dataclass
class JournalEntry:
    """A journal entry (F-30)."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: float
    text: str


@dataclass
class TrialBalance:
    """A trial balance record (F-31)."""
    account: str
    debit: float
    credit: float
    balance: float


@dataclass
class EventParticipant:
    """An event participant (F-60)."""
    event_id: str
    reg_id: str
    member_id: str
    guest_name: str
    status: str
    fee: float
    event_date: str


@dataclass


@dataclass
@dataclass
class Donation:
    """A donation record (F-25)."""
    booking_id: str
    date: str
    amount: float
    sender: str
@dataclass
class EventSummary:
    """An event summary (F-61)."""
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
    """A direct debit collection (F-51)."""
    mandate_id: str
    member_id: str
    sequence: str
    amount: float


@dataclass
class RejectedChange:
    """A rejected change (F-03)."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class AuditEntry:
    """An audit log entry (F-04)."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class Duplicate:
    """A duplicate pair (F-02)."""
    member_id_a: str
    member_id_b: str
    reason: str


@dataclass
class PrivacyLogEntry:
    """A privacy log entry (F-80)."""
    request_id: str
    date: str
    member_id: str
    type: str
    result: str


# =============================================================================
# Functions that tickets will implement (signatures only)
# =============================================================================

def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Section 3: Apply member changes, produce members_current, rejected_changes, audit."""
    raise NotImplementedError("T02")


def detect_duplicates(
    members: list[Member],
) -> list[Duplicate]:
    """Section 3: Detect duplicate members."""
    raise NotImplementedError("T03")


def compute_fees(
    members: list[Member],
    config: Config,
    discounts: list[Discount],
    changes: list[MemberChange],
    original_members: list[Member] | None = None,
) -> list[Fee]:
    """Section 4: Compute annual fees."""
    raise NotImplementedError("T05")


def compute_open_items(
    fees: list[Fee],
    open_items_prev: list[OpenItemPrev],
    credits_prev: list[CreditPrev],
    events: list[Event],
    participants: list[EventParticipant],
    year: int,
    members: list | None = None,
) -> tuple[list[OpenItem], list[Credit]]:
    """Section 5: Create open items and apply previous credits."""
    raise NotImplementedError("T07")


def process_payments(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    members: list[Member],
    config: Config,
) -> tuple[list[Allocation], list[BankLine]]:
    """Section 6: Match bank payments to open items."""
    raise NotImplementedError("T08")


def send_reminders(
    open_items: list[OpenItem],
    config: Config,
    reminders_prev: list[ReminderPrev],
    reminder_blocks: list[ReminderBlock],
    mandates: list[Mandate],
    members: list[Member],
    year: int,
) -> tuple[list[Reminder], list[OpenItem]]:
    """Section 8: Send reminder letters."""
    raise NotImplementedError("T09")


def process_events(
    events: list[Event],
    registrations: list[Registration],
    members: list,
    today: str,
) -> tuple[list[EventParticipant], list[EventSummary]]:
    """Section 10: Process event registrations."""
    raise NotImplementedError("T06")


def collect_direct_debit(
    mandates: list[Mandate],
    collections_prev: list[CollectionPrev],
    owed: dict[str, float],
    returned_members: set[str],
    config: Config,
    members: list[Member],
) -> tuple[list[Collection], str]:
    """Section 9: Process direct debit collections."""
    raise NotImplementedError("T10")


def create_bookkeeping(
    config: Config,
    open_items: list[OpenItem],
    allocations: list[Allocation],
    reminders: list[Reminder],
    expenses: list[Expense],
    opening_balances: list[OpeningBalance],
    participants: list[EventParticipant],
    unmatched_lines: list[BankLine],
    credits_used: list[Credit],
    collections: list[Collection],
    returns: list[BankLine],
) -> tuple[list[JournalEntry], list[TrialBalance], dict]:
    """Section 7: Create bookkeeping journal, trial balance, closing."""
    raise NotImplementedError("T11")


def create_report(
    config: Config,
    members: list[Member],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    journal: list[JournalEntry],
) -> dict:
    """Section 11: Create report.json."""
    raise NotImplementedError("T12")




def handle_privacy_requests(
    requests: list[PrivacyRequest],
    members: list[Member],
    audit: list[AuditEntry],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    credits: list[Credit],
    reminders: list[Reminder],
    participants: list[EventParticipant],
) -> tuple[list[PrivacyLogEntry], list[Member], list[AuditEntry]]:
    """Section 12: Handle privacy requests (access and deletion).
    
    Returns:
        - Privacy log entries (F-80)
        - Updated members (with deletions applied)
        - Deletion audit entries (R-91)
    """
    raise NotImplementedError("T13")

def serve_http(
    input_dir: str,
    port: int,
    processed_data: dict,
) -> None:
    """Section 13: HTTP interface."""
    raise NotImplementedError("T14")
