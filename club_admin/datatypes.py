#!/usr/bin/env python3
"""Shared data types and dataclasses for the club administration system.

This module defines all the data structures used across modules.
Each ticket (T02-T14) will implement functions that operate on these types.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Member-related types
# ---------------------------------------------------------------------------

@dataclass
class Member:
    """A club member as stored in members.csv / members_current.csv."""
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
    """A single row from member_changes.csv."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class RejectedChange:
    """A change that was rejected (F-03)."""
    change_id: str
    member_id: str
    field: str
    reason: str  # 'unknown_member' or 'unknown_field'


@dataclass
class AuditEntry:
    """A single audit line (F-04)."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class DuplicatePair:
    """A pair of probable duplicate members (F-02)."""
    member_id_a: str
    member_id_b: str
    reason: str  # 'email' or 'name_birth'


# ---------------------------------------------------------------------------
# Fee-related types
# ---------------------------------------------------------------------------

@dataclass
class FeeRecord:
    """A row from fees.csv (F-10)."""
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
class Discount:
    """A row from discounts.csv."""
    member_id: str
    year: int
    percent: float


# ---------------------------------------------------------------------------
# Open items types
# ---------------------------------------------------------------------------

@dataclass
class OpenItem:
    """A row from open_items.csv (F-24)."""
    member_id: str
    year: int
    kind: str  # 'fee', 'event', 'return_fee', 'reminder_fee', 'credit'
    date: str
    amount_original: float
    amount_open: float
    event_id: str = ""


@dataclass
class PreviousOpenItem:
    """A row from open_items_prev.csv."""
    member_id: str
    year: int
    kind: str
    amount: float


# ---------------------------------------------------------------------------
# Bank / payment types
# ---------------------------------------------------------------------------

@dataclass
class BankLine:
    """A parsed bank line (from CSV or CAMT)."""
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False  # CAMT RvslInd


@dataclass
class Allocation:
    """A row from allocations.csv (F-20)."""
    booking_id: str
    date: str
    member_id: str
    rule: str  # 'R-40'..'R-43', 'R-45', 'R-47', 'R-48'
    item_year: int
    item_kind: str
    amount: float


@dataclass
class UnmatchedPayment:
    """A row from unmatched.csv (F-21)."""
    booking_id: str
    date: str
    amount: float
    sender: str
    reference: str
    reason: str  # 'no_match' or 'unknown_return'


@dataclass
class CreditRecord:
    """A row from credits.csv (F-22)."""
    member_id: str
    amount: float


@dataclass
class PreviousCredit:
    """A row from credits_prev.csv."""
    member_id: str
    amount: float


@dataclass
class OwedRecord:
    """A row from owed.csv (F-23)."""
    member_id: str
    amount: float


# ---------------------------------------------------------------------------
# Bookkeeping types
# ---------------------------------------------------------------------------

@dataclass
class JournalEntry:
    """A row from journal.csv (F-30)."""
    entry_id: int
    date: str
    debit: str
    credit: str
    amount: float
    text: str


@dataclass
class TrialBalanceRow:
    """A row from trial_balance.csv (F-31)."""
    account: str
    debit: float
    credit: float
    balance: float


@dataclass
class ClosingReport:
    """The closing.json (F-32)."""
    year: int
    income: float
    expenses: float
    result: float
    balances: dict  # account -> balance


# ---------------------------------------------------------------------------
# Reminder types
# ---------------------------------------------------------------------------

@dataclass
class ReminderRecord:
    """A row from reminders.csv (F-40)."""
    member_id: str
    year: int
    level: int
    open_amount: float
    fee: float


@dataclass
class PreviousReminder:
    """A row from reminders_prev.csv."""
    member_id: str
    year: int
    level: int
    date: str


@dataclass
class ReminderBlock:
    """A row from reminder_blocks.csv."""
    member_id: str
    reason: str


# ---------------------------------------------------------------------------
# Direct debit types
# ---------------------------------------------------------------------------

@dataclass
class Mandate:
    """A row from mandates.csv."""
    mandate_id: str
    member_id: str
    iban: str
    signed: str
    status: str


@dataclass
class CollectionRecord:
    """A row from collections.csv (F-51)."""
    mandate_id: str
    member_id: str
    sequence: str  # 'FRST' or 'RCUR'
    amount: float


@dataclass
class PreviousCollection:
    """A row from collections_prev.csv."""
    mandate_id: str
    date: str


# ---------------------------------------------------------------------------
# Event types
# ---------------------------------------------------------------------------

@dataclass
class Event:
    """A row from events.csv."""
    event_id: str
    name: str
    date: str
    capacity: int
    fee_member: float
    fee_guest: float
    deadline: str


@dataclass
class Registration:
    """A row from registrations.csv."""
    reg_id: str
    event_id: str
    member_id: str
    guest_name: str
    guest_birth_date: str
    registered_at: str
    cancelled_at: str


@dataclass
class EventParticipant:
    """A row from event_participants.csv (F-60)."""
    event_id: str
    reg_id: str
    member_id: str
    guest_name: str
    status: str  # 'place', 'waitlist', 'cancelled', 'cancelled_late'
    fee: float


@dataclass
class EventSummary:
    """A row from events_summary.csv (F-61)."""
    event_id: str
    name: str
    date: str
    capacity: int
    places_taken: int
    waitlist: int
    income_members: float
    income_guests: float


# ---------------------------------------------------------------------------
# Privacy types
# ---------------------------------------------------------------------------

@dataclass
class PrivacyRequest:
    """A row from privacy_requests.csv."""
    request_id: str
    date: str
    member_id: str
    req_type: str  # 'access' or 'delete'


@dataclass
class PrivacyLogEntry:
    """A row from privacy_log.csv (F-80)."""
    request_id: str
    date: str
    member_id: str
    req_type: str
    result: str  # 'done', 'refused_member_active', 'refused_open_items', 'unknown_member', 'deleted'


# ---------------------------------------------------------------------------
# Expense types
# ---------------------------------------------------------------------------

@dataclass
class Expense:
    """A row from expenses.csv."""
    receipt_id: str
    date: str
    account: str
    amount: float
    text: str
    paid_from: str  # 'cash' or 'bank'


# ---------------------------------------------------------------------------
# Opening balance types
# ---------------------------------------------------------------------------

@dataclass
class OpeningBalance:
    """A row from opening_balances.csv."""
    account: str
    balance: float


# ---------------------------------------------------------------------------
# Report types
# ---------------------------------------------------------------------------

@dataclass
class AnnualReport:
    """The report.json (F-70)."""
    year: int
    members_total: int
    members_by_class: dict  # class -> count
    joined_in_year: int
    left_in_year: int
    fees_billed: float
    fees_collected: float
    open_total: float
    open_previous_years: float
    event_income: float
    unassigned_receipts: float
    donations: float
