"""Shared data classes for the club fee calculation program."""
from dataclasses import dataclass
from datetime import date
from typing import Optional

CURRENT_YEAR = 2026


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

    def last_name(self) -> str:
        """Return last name (last word in name)."""
        return self.name.strip().split()[-1]

    def first_name(self) -> str:
        """Return first name (first word in name)."""
        return self.name.strip().split()[0]


@dataclass
class Payment:
    """Represents a bank payment."""
    date: date
    amount: float
    sender: str
    reference: str


@dataclass
class FeeInfo:
    """What a member is supposed to pay."""
    member_id: str
    base_fee: float
    family_id: Optional[str]
    effective_fee: float
    owed: float


@dataclass
class MatchedPayment:
    """A payment matched to a member or family."""
    payment: Payment
    member_id: Optional[str]
    family_id: Optional[str]


@dataclass
class UnmatchedPayment:
    """A payment that could not be assigned to anyone."""
    payment: Payment
    reason: str
