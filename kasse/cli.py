"""Command-line interface and orchestration for the kassenprogramm."""


def main() -> None:
    """Main entry point for the CLI.

    Parses command-line arguments, orchestrates the full pipeline:
    1. Read members and payments from CSV files
    2. Calculate fees for all members
    3. Match bank payments to members/families
    4. Apply payments to balances
    5. Send reminders
    6. Write output files (owed.csv, reminder letters, summary)
    """
    raise NotImplementedError
