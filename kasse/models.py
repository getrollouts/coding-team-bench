"""Shared data classes for the Kasse club-fee program."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Member:
    """A single club member."""
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: Optional[str]
    status: str


@dataclass
class Payment:
    """A single bank payment record."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class FamilyFee:
    """Computed fee information for a family."""
    family_id: str
    total_fee: float
    members: list


@dataclass
class ReminderLetter:
    """A reminder letter to be written to a file."""
    member_id: str
    member_name: str
    amount_owed: float
    letter_number: int
    body: str
    filename: str


@dataclass
class SummaryData:
    """Yearly summary for the general assembly."""
    income_by_category: dict
    total_paid: float
    total_outstanding: float
    unmatched_payments: list
