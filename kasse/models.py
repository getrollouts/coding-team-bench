"""Shared data classes for the sports club fee system."""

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
    status: str  # 'regular', 'pensioner', 'student', 'honorary'


@dataclass
class BankPayment:
    """Represents a bank payment record."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class FeeInfo:
    """Fee information for a single member."""
    member_id: str
    individual_fee: float
    status: str
    family_id: Optional[str]


@dataclass
class FamilyFee:
    """Fee information for a family."""
    family_id: str
    member_ids: list[str]
    individual_fees: list[float]
    total_fee: float  # sum before cap
    capped_fee: float  # after cap at 260


@dataclass
class PaymentMatch:
    """A bank payment matched to one or more members/families."""
    payment: BankPayment
    matched_member_ids: list[str]  # empty if unmatched
    matched_family_id: Optional[str]  # None if not a family match
    is_unmatched: bool


@dataclass
class MemberBalance:
    """The calculated balance for a member."""
    member_id: str
    individual_fee: float
    total_paid: float
    remaining: float
    in_family: bool
    family_id: Optional[str]


@dataclass
class UnmatchedPayment:
    """A bank payment that could not be matched to any member or family."""
    payment: BankPayment
    reason: str
