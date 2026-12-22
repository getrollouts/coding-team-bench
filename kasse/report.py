"""Report module: generate yearly summary for the general assembly."""

from kasse.models import Member, Payment, SummaryData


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
    raise NotImplementedError
