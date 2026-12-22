"""Command-line entry point for the sports club fee management system."""
import sys
from kasse.storage import read_members, read_payments, write_owed_csv, write_reminder_letters, write_summary
from kasse.fees import compute_all_obligations
from kasse.matching import match_all_payments, distribute_individual_payment, distribute_family_payment
from kasse.reminders import generate_reminders
from kasse.report import compute_summary


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Called from run.sh."""
    raise NotImplementedError
