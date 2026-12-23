"""Report module: generate yearly summary for the general assembly."""

from datetime import date
from kasse.models import Member, Payment, SummaryData


def _get_category(member: Member) -> str:
    """Determine the category for a member."""
    if member.status == "honorary":
        return "honorary"
    if member.status == "student":
        return "students"
    if member.status == "pensioner":
        return "pensioners"
    # regular status - check age
    # A member is under 18 if they turn 18 after Dec 31 of 2026
    # i.e., if birth_date > 2008-12-31, they are a child
    cutoff = date(2008, 12, 31)
    if member.birth_date < cutoff:
        return "adults"
    else:
        return "children"


def generate_summary(
    members: list[Member],
    member_fees: dict[str, float],
    individual_paid: dict[str, float],
    family_paid: dict[str, float],
    unmatched: list[Payment],
) -> SummaryData:
    """Generate a yearly summary with income by category,
    total paid, total outstanding, and unmatched payments.
    """
    # Income by category
    income_by_category: dict[str, float] = {
        "adults": 0.0,
        "children": 0.0,
        "students": 0.0,
        "pensioners": 0.0,
        "honorary": 0.0,
    }

    total_outstanding = 0.0
    total_paid = 0.0

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    for member in members:
        category = _get_category(member)
        fee = member_fees.get(member.member_id, 0.0)
        income_by_category[category] = income_by_category.get(category, 0.0) + fee

        individual = individual_paid.get(member.member_id, 0.0)
        total_paid += individual

        # Calculate outstanding for this member
        owed = max(0.0, fee - individual)
        total_outstanding += owed

    # Add family payments to total_paid
    for fid, amount in family_paid.items():
        total_paid += amount

    return SummaryData(
        income_by_category=income_by_category,
        total_paid=total_paid,
        total_outstanding=total_outstanding,
        unmatched_payments=unmatched,
    )
