"""Generate yearly summary report."""

from kasse.models import Member, MemberBalance, UnmatchedPayment


def generate_summary(
    members: list[Member],
    balances: list[MemberBalance],
    unmatched: list[UnmatchedPayment],
    fee_year: int,
    output_dir: str,
) -> str:
    """Generate yearly summary text.

    Includes:
    - Income per category (adults, children, students, pensioners)
    - Amount still open (outstanding)
    - List of unmatched payments

    Args:
        members: List of all Member dataclass instances.
        balances: List of MemberBalance dataclass instances.
        unmatched: List of UnmatchedPayment dataclass instances.
        fee_year: The fee year (e.g., 2026).
        output_dir: Directory where summary.txt will be written.

    Returns:
        The summary content as a string.
    """
    raise NotImplementedError
