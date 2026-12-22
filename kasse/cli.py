"""cli.py - Command line entry point, wires all modules together."""

import sys
from kasse.models import Member, Payment, MemberOwed, ReportData
from kasse.storage import load_members, load_payments, write_owed_csv
from kasse.fees import compute_reference_year, compute_member_fee
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import build_report


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point for the Club Fee Management System."""
    raise NotImplementedError


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
