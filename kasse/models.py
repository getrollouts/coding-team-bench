"""Shared data classes for the Sports Club Fee Management System."""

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
    family_id: str  # empty string if no family
    status: str  # 'regular', 'pensioner', 'student', 'honorary'

    # Derived / computed fields (set after calculation)
    base_fee: float = 0.0
    individual_fee: float = 0.0
    capped_fee: float = 0.0
    amount_paid: float = 0.0
    amount_owed: float = 0.0


@dataclass
class BankPayment:
    """Represents a bank payment record."""

    date: date
    amount: float
    sender: str
    reference: str

    # Derived field (set after matching)
    matched_member_ids: Optional[list[str]] = None  # list of member IDs or None if unmatched
    matched_amount: float = 0.0


@dataclass
class FamilySummary:
    """Holds computed data for a family group."""

    family_id: str
    member_ids: list[str]
    individual_fees: list[float]  # individual_fee for each member
    total_individual_fees: float  # sum of individual fees
    capped_total: float  # min(total_individual_fees, 260)
    payments: float = 0.0  # total payments matched to this family


@dataclass
class UnmatchedPayment:
    """Represents a payment that could not be matched."""

    date: date
    amount: float
    sender: str
    reference: str
