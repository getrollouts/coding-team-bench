"""Shared data classes for the Club Fee Management System."""
from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Dict


@dataclass
class Member:
    """Represents a club member."""
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: str
    status: str


@dataclass
class BankPayment:
    """Represents a bank payment."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class MemberFee:
    """Represents the calculated fee for a member."""
    member_id: str
    name: str
    base_fee: float
    half_year: bool
    effective_fee: float
    category: str


@dataclass
class PaymentMatch:
    """Represents a matched bank payment."""
    payment: BankPayment
    matched_member_ids: List[str]
    matched_family_id: Optional[str]
    match_type: str
    confidence: float


@dataclass
class ReminderLetter:
    """Represents a reminder letter."""
    member_id: str
    name: str
    amount_owed: float
    letter_type: str
    content: str


@dataclass
class YearlySummary:
    """Represents the yearly summary report."""
    income_by_category: Dict[str, float]
    total_expected: float
    total_received: float
    total_outstanding: float
    unmatched_payments: List[BankPayment]
    family_summaries: List[Dict]
