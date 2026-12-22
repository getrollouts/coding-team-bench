"""Shared data classes for the Club Fee Calculator."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Member:
    """A club member."""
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
    """A bank payment."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class FeeInfo:
    """Computed fee information for a member."""
    member_id: str
    base_fee: float
    family_id: Optional[str]
    is_in_family: bool


@dataclass
class MatchedPayment:
    """A payment matched to a member or family."""
    payment: Payment
    member_ids: list[str]
    family_id: Optional[str]
    is_unmatched: bool
