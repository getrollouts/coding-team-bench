"""Command-line interface and orchestration for the club fee management program."""


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Orchestrates the entire workflow.

    Steps:
    1. Read members and payments from CSV files.
    2. Compute fees for all members.
    3. Match bank payments to members.
    4. Calculate final amounts owed.
    5. Generate reminder letters.
    6. Generate yearly summary.
    7. Write owed.csv.

    Args:
        members_path: Path to members CSV.
        bank_path: Path to bank CSV.
        output_dir: Output directory for all files.
    """
    raise NotImplementedError
