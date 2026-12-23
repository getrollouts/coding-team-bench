"""Shared data classes for the club fee calculation program."""

from dataclasses import dataclass
from datetime import date
from typing import List, Optional


@dataclass
class Member:
    """Represents a club member."""
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: Optional[str]
    status: str


@dataclass
class BankPayment:
    """Represents a bank payment entry."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class MemberOwe:
    """Represents how much a member still owes."""
    member_id: str
    amount: float


@dataclass
class MatchResult:
    """Result of matching a bank payment to a member or family."""
    member_id: Optional[str]
    family_id: Optional[str]
    amount_applied: float


@dataclass
class ReminderLetter:
    """Represents a reminder letter to send."""
    member_id: str
    name: str
    letter_number: int
    amount_due: float
    date_sent: date
    text: str
