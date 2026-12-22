"""Command-line interface and orchestration for the kassenprogramm."""

import sys
import os
from datetime import date

from kasse.storage import read_members, read_payments, write_owed_csv, write_reminder_letter, write_summary_report
from kasse.fees import compute_all_balances
from kasse.matching import match_payments, apply_payments_to_balances
from kasse.reminders import send_reminders
from kasse.report import write_summary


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
    if len(sys.argv) != 4:
        print("Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)

    members_csv_path = sys.argv[1]
    bank_csv_path = sys.argv[2]
    output_dir = sys.argv[3]

    # Validate input files exist
    if not os.path.isfile(members_csv_path):
        print(f"Error: members file not found: {members_csv_path}", file=sys.stderr)
        sys.exit(1)
    if not os.path.isfile(bank_csv_path):
        print(f"Error: bank file not found: {bank_csv_path}", file=sys.stderr)
        sys.exit(1)

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # 1. Read input data
    members = read_members(members_csv_path)
    payments = read_payments(bank_csv_path)

    # Determine reference year from the payments or from the current year
    # Use the year from the first payment date, or default to 2026
    if payments:
        reference_year = payments[0].date.year
    else:
        reference_year = date.today().year

    reference_date = date(reference_year, 12, 31)

    # 2. Calculate fees for all members
    balances = compute_all_balances(members, reference_year)

    # 3. Match bank payments to members/families
    matched_payments, unmatched_payments = match_payments(members, payments)

    # 4. Apply payments to balances
    apply_payments_to_balances(matched_payments, balances)

    # 5. Send reminders
    reminded = send_reminders(balances, output_dir, reference_date)

    # 6. Write output files
    # Write owed.csv
    owed_path = os.path.join(output_dir, "owed.csv")
    write_owed_csv(owed_path, list(balances.values()))

    # Write summary report
    summary_path = os.path.join(output_dir, "summary.txt")
    write_summary(balances, unmatched_payments, output_dir, reference_date)

    print(f"Processing complete. Output written to {output_dir}/")
    print(f"  - {owed_path}")
    print(f"  - {summary_path}")
    if reminded:
        print(f"  - {len(reminded)} reminder letter(s) sent")
    print(f"  - {len(unmatched_payments)} unmatched payment(s)")


if __name__ == "__main__":
    main()
