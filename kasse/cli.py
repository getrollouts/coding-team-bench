"""Command-line interface for the sports club fee system."""

import argparse
import sys
from pathlib import Path

from kasse.storage import read_members, read_bank, write_owed_csv
from kasse.fees import calculate_fee, calculate_family_fees
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import generate_summary


def parse_args(argv=None):
    """Parse command line arguments: members.csv, bank.csv, output_dir.

    Args:
        argv: Command line arguments (defaults to sys.argv[1:]).

    Returns:
        Parsed arguments namespace with members, bank, and output_dir.
    """
    raise NotImplementedError


def main(argv=None):
    """Main entry point. Orchestrates the full pipeline.

    Reads member and bank data, calculates fees, matches payments,
    generates reminders and summary, and writes owed.csv.

    Args:
        argv: Command line arguments (defaults to sys.argv[1:]).
    """
    raise NotImplementedError
