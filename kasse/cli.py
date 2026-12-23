"""Command-line interface for the club fee calculation program."""

import sys
from typing import Optional


def main():
    """
    Entry point called from run.sh.
    Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>
    """
    raise NotImplementedError


def process(members_path: str, bank_path: str, output_dir: str) -> None:
    """
    Main processing pipeline:
    1. Read data (storage)
    2. Compute fees (fees)
    3. Match payments (matching)
    4. Generate reminders (reminders)
    5. Write outputs (report)
    """
    raise NotImplementedError
