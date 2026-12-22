"""CLI module: entry point for the Club Fee Calculator."""

import sys
from datetime import date

from kasse.fees import compute_all_fees
from kasse.matching import match_payments
from kasse.report import generate_yearly_summary
from kasse.reminders import generate_reminders
from kasse.storage import read_members, read_payments, write_owed_csv


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point for the club fee calculator.

    Args:
        members_path: Path to members.csv.
        bank_path: Path to bank.csv.
        output_dir: Directory for output files.
    """
    raise NotImplementedError
