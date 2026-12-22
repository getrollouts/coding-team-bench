"""Generate the yearly summary report for the club fee management program."""

from kasse.models import Member, Payment


def generate_summary(members: list[Member], payments: list[Payment],
                     owed: dict[str, float], unmatched: list[Payment],
                     output_dir: str) -> None:
    """Generate the yearly summary report.

    The summary includes:
    - Total income per category (adult, child, student, pensioner)
    - Total amount still open (outstanding)
    - List of unmatched payments

    Args:
        members: List of all Member objects.
        payments: List of all Payment objects.
        owed: Dictionary mapping member_id to amount owed.
        unmatched: List of Payment objects that could not be matched.
        output_dir: The output directory path.
    """
    raise NotImplementedError
