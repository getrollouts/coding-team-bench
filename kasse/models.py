"""Shared data classes for the Club Fee Management System."""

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
class MemberOwed:
    """Represents the amount a member still owes."""
    member_id: str
    amount: float


@dataclass
class ReportData:
    """Data for the yearly summary report."""
    unmatched_payments: list
    total_income: float
    total_outstanding: float
    income_by_category: dict
