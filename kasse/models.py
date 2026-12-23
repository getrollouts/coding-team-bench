"""
kasse.models – Shared data classes for the fee management system.
"""
from dataclasses import dataclass


@dataclass
class Member:
    member_id: str
    name: str
    birth_date: str  # YYYY-MM-DD
    address: str
    email: str
    joined: str  # YYYY-MM-DD
    family_id: str  # may be empty
    status: str  # "regular", "student", "pensioner", "honorary"


@dataclass
class BankPayment:
    date: str  # YYYY-MM-DD
    amount: float
    sender: str
    reference: str


@dataclass
class MemberFee:
    member_id: str
    individual_fee: float  # calculated base fee (before family cap)
    actual_fee: float  # fee after family cap is applied
    paid: float  # total amount paid by this member
    owed: float  # actual_fee - paid, clamped to 0


@dataclass
class FamilyInfo:
    family_id: str
    member_ids: list  # all member IDs in this family
    total_fee: float  # sum of individual fees, capped at 260
    individual_paid: dict  # member_id -> individual payments
    family_paid: float  # family-level payments
