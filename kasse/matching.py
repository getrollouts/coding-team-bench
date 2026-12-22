"""matching.py - Assign bank payments to members and families."""

from kasse.models import Member, Payment


def match_payments(payments: list[Payment], members: list[Member], reference_year: int) -> dict:
    """Match each payment to a member or family.

    Returns a dict mapping member_id to total amount paid.
    Matching priority:
    1. M### in reference -> direct member match
    2. "Familie" in reference -> family match by name or sender
    3. Individual name match -> member match

    Unmatched payments are silently ignored.
    """
    raise NotImplementedError
