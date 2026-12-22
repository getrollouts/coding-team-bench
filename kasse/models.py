"""Shared data classes for the club fee management program."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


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
class Payment:
    """Represents a bank payment."""
    date: date
    amount: Decimal
    sender: str
    reference: str


@dataclass
class Family:
    """Represents a family group."""
    family_id: str
    members: list[Member]
    total_fee: float
