"""Matching module: match bank payments to members and families."""

from kasse.models import Member, Payment, FamilyFee


def match_payments(
    payments: list[Payment],
    members: list[Member],
    family_fees: dict[str, FamilyFee],
) -> tuple[dict[str, float], dict[str, float], list[Payment]]:
    """Match each payment to one or more members/families.
    Returns (individual_paid, family_paid, unmatched).

    Matching rules (in order of priority):
    1. If reference contains a member_id, match to that member.
    2. If reference contains Familie or Familie-like family name, match to the family.
    3. Otherwise, fuzzy-match sender name to member names (ignore diacritics,
       titles, reversed names, partial names).
    4. If no match found, payment goes to unmatched list.
    """
    raise NotImplementedError
