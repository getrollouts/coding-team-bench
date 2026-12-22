"""Report module: generates the yearly summary report."""

from kasse.models import MatchedPayment, Member


def generate_yearly_summary(
    owed: dict[str, float],
    matched: list[MatchedPayment],
    members: list[Member],
    output_dir: str,
) -> str:
    """Generate the yearly summary report.

    Includes:
    - Income per category (adult, child, student, pensioner, family)
    - Outstanding balance
    - List of unmatched payments

    Args:
        owed: Mapping of member_id to amount owed.
        matched: List of MatchedPayment from matching.
        members: List of all members.
        output_dir: Directory to write the report.
    Returns:
        Path to the generated report file.
    """
    raise NotImplementedError
