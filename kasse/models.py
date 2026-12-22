"""Shared data classes for the sports club fee management system."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Member:
    """Represents a club member."""
    member_id: str
    name: str
    birth_date: str
    address: str
    email: str
    joined: str
    family_id: Optional[str]
    status: str


@dataclass
class Payment:
    """Represents a bank payment."""
    date: str
    amount: float
    sender: str
    reference: str


@dataclass
class MatchedPayment:
    """Represents a payment matched to a member or family."""
    payment: Payment
    member_id: Optional[str]
    family_id: Optional[str]
    match_type: str
    proportion: float


@dataclass
class MemberObligation:
    """Represents the fee obligation for a single member."""
    member_id: str
    name: str
    base_fee: float
    effective_fee: float
    family_cap_applied: bool
    final_obligation: float
    total_paid: float
    amount_owed: float


@dataclass
class Reminder:
    """Represents a reminder letter for a member."""
    member_id: str
    name: str
    amount_owed: float
    letter_number: int
    second_reminder_fee: float


@dataclass
class Summary:
    """Represents the yearly summary report."""
    income_by_category: dict
    total_income: float
    total_owed: float
    unmatched_payments: list
