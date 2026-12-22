"""Generate reminder letter files for the club fee management program."""


def generate_reminders(members_with_balance: list[tuple[str, float]], output_dir: str) -> None:
    """Generate reminder letter files for members who still owe money.

    First reminders are generated for all members with a positive balance.
    Second reminders (with 10 CHF fee) are generated for members who
    have not paid 30 days after the first reminder date (2026-02-01).

    Args:
        members_with_balance: List of (member_id, amount_owed) tuples.
        output_dir: The output directory path.
    """
    raise NotImplementedError
