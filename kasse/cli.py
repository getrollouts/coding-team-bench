"""Command line interface: parses arguments, orchestrates the pipeline, writes outputs."""

import sys
from pathlib import Path

from .fees import calculate_all_fees
from .matching import match_all_payments
from .report import generate_yearly_summary
from .reminders import (
    apply_reminder_fees,
    generate_first_reminder,
    generate_second_reminder,
)
from .storage import (
    read_bank_payments,
    read_members,
    write_owed_csv,
    write_reminder_letter,
    write_yearly_summary,
)


def main() -> None:
    """Main entry point for the program.

    Usage: python -m kasse <members.csv> <bank.csv> <output_dir>

    Expects three command-line arguments:
        sys.argv[1]: Path to members.csv
        sys.argv[2]: Path to bank.csv
        sys.argv[3]: Output directory path
    """
    raise NotImplementedError
