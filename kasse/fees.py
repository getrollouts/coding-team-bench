"""fees.py - Calculate what every member and family owes for the year."""

from kasse.models import Member, Payment


def compute_reference_year(payments: list[Payment]) -> int:
    """Determine the reference year from payment dates (max year in bank.csv)."""
    raise NotImplementedError


def compute_member_fee(member: Member, reference_year: int) -> float:
    """Compute the full (or half) fee for a single member.

    Honorary: 0
    Student/Pensioner: 80 (or 40 if late joiner)
    Regular adult (age >= 18): 120 (or 60 if late joiner)
    Regular child/teen (age < 18): 60 (or 30 if late joiner)
    """
    raise NotImplementedError


def compute_family_effective_total(family_members: list[Member], reference_year: int) -> float:
    """Compute the effective family total (sum of individual fees, capped at 260)."""
    raise NotImplementedError
