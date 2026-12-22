"""Shared data classes for the Club Fee Calculator."""

from dataclasses import dataclass
from decimal import Decimal
from typing import List, Optional


@dataclass
class Member:
    """A club member."""
    member_id: str
    name: str
    birth_date: str
    address: str
    email: str
    joined: str
    family_id: Optional[str]
    status: str


@dataclass
class BankPayment:
    """A single bank payment row."""
    date: str
    amount: Decimal
    sender: str
    reference: str


@dataclass
class PaymentMatch:
    """A payment matched to one or more members."""
    payment: BankPayment
    member_ids: List[str]
    matched: bool


@dataclass
class UnmatchedPayment:
    """A payment that could not be assigned to anyone."""
    payment: BankPayment
    reason: str
