"""Shared data classes for the kassenprogramm."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Member:
    """Represents a club member."""
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: str | None
    status: str


@dataclass
class Family:
    """Represents a family of members."""
    family_id: str
    members: list[Member]


@dataclass
class Payment:
    """Represents a bank payment."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class MatchedPayment:
    """Represents a payment matched to a member or family."""
    payment: Payment
    member: Member | None
    family: Family | None
    amount_applied: float


@dataclass
class MemberBalance:
    """Represents the balance for a single member."""
    member: Member
    amount_owed: float
    total_fee: float
    total_paid: float
    reminders_sent: int
    reminder_dates: list[date]
