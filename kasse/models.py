"""Shared data classes for the Sports Club Fee Manager."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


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
    """Represents a bank payment record."""

    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class Family:
    """Represents a family group."""

    family_id: str
    members: list


@dataclass
class MatchedPayment:
    """A bank payment matched to a member or family."""

    payment: BankPayment
    member_id: Optional[str]
    family_id: Optional[str]
    confidence: str


@dataclass
class MemberOwed:
    """The amount a member still owes."""

    member_id: str
    amount: float


@dataclass
class YearlySummary:
    """Summary report for the general assembly."""

    fee_year: int
    income_adults: float
    income_children: float
    income_students: float
    income_pensioners: float
    total_paid: float
    total_outstanding: float
    unmatched_payments: list
