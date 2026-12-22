"""Shared data classes for the Club Fee Management System."""
from dataclasses import dataclass
from datetime import date

@dataclass
class Member:
    """A single club member."""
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
    """A single bank transaction."""
    date: date
    amount: float
    sender: str
    reference: str

@dataclass
class MemberFee:
    """The computed fee for a single member."""
    member_id: str
    individual_fee: float
    effective_fee: float

@dataclass
class MemberBalance:
    """The remaining amount a member owes after payments."""
    member_id: str
    effective_fee: float
    total_paid: float
    amount_owed: float

@dataclass
class MatchedPayment:
    """A bank payment matched to one or more members."""
    payment: BankPayment
    matched_member_ids: list[str]
    individual_amounts: dict[str, float]

@dataclass
class UnmatchedPayment:
    """A bank payment that could not be matched."""
    payment: BankPayment
    reason: str
