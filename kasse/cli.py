"""Command-line entry point for the Sports Club Fee Management System."""

import argparse
import os


def main():
    """Main entry point for the CLI."""
    raise NotImplementedError


def determine_current_year(payments, members):
    """Determine the current year from the data (uses bank payment dates)."""
    raise NotImplementedError


def apply_payments(members, matched_payments):
    """Apply matched payments to member accounts."""
    raise NotImplementedError


def calculate_owed_amounts(members):
    """Calculate final owed amounts for all members."""
    raise NotImplementedError


if __name__ == '__main__':
    main()
