"""fees.py - Calculate what every member and family owes for the year."""

from datetime import datetime
from kasse.models import Member, Payment


def compute_reference_year(payments):
    """Determine the reference year from payment dates (max year in bank.csv)."""
    if not payments:
        return 0
    max_year = 0
    for p in payments:
        try:
            dt = datetime.strptime(p.date, "%Y-%m-%d")
            if dt.year > max_year:
                max_year = dt.year
        except (ValueError, TypeError):
            pass
    return max_year


def compute_member_fee(member, reference_year):
    """Compute the full (or half) fee for a single member.

    Honorary: 0
    Student/Pensioner: 80 (or 40 if late joiner)
    Regular adult (age >= 18): 120 (or 60 if late joiner)
    Regular child/teen (age < 18): 60 (or 30 if late joiner)
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Determine base fee from status
    if member.status in ("student", "pensioner"):
        base_fee = 80.0
    elif member.status == "regular":
        # Determine age: reference_year - birth_year
        try:
            birth_date = datetime.strptime(member.birth_date, "%Y-%m-%d")
            age = reference_year - birth_date.year
        except (ValueError, TypeError):
            age = 0
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0
    else:
        # Unknown or empty status -> treat as regular
        try:
            birth_date = datetime.strptime(member.birth_date, "%Y-%m-%d")
            age = reference_year - birth_date.year
        except (ValueError, TypeError):
            age = 0
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0

    # Check if late joiner: only apply half-fee if joined after June in the reference year
    try:
        joined_date = datetime.strptime(member.joined, "%Y-%m-%d")
        if joined_date.month > 6 and joined_date.year == reference_year:
            base_fee = base_fee / 2.0
    except (ValueError, TypeError):
        pass

    return base_fee


def compute_family_effective_total(family_members, reference_year):
    """Compute the effective family total (sum of individual fees, capped at 260)."""
    total = 0.0
    for m in family_members:
        total += compute_member_fee(m, reference_year)
    return min(total, 260.0)
