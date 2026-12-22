"""CLI entry point: orchestrate the club fee calculator."""

import sys
import os

from .storage import read_members, read_bank_payments, write_owed_csv
from .fees import calculate_fees
from .matching import match_payments
from .reminders import generate_reminders
from .report import generate_report


def main():
    """Main entry point for the CLI."""
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]

    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Read input files
    members = read_members(members_path)
    payments = read_bank_payments(bank_path)

    # Step 2: Determine the reference year from bank payments
    year = int(payments[0].date.split('-')[0])

    # Step 3: Calculate fees
    fee_map = calculate_fees(members, year)

    # Step 4: Match payments
    paid_map, unmatched = match_payments(payments, members, fee_map)

    # Step 5: Compute final owed amounts
    owed_list = []
    for member in members:
        fee = fee_map.get(member.member_id, 0)
        paid = paid_map.get(member.member_id, 0)
        owed = max(fee - paid, 0)
        owed_list.append((member.member_id, owed))

    # Step 6: Write owed.csv
    write_owed_csv(owed_list, output_dir)

    # Step 7: Generate reminders
    owed_dict = {mid: amt for mid, amt in owed_list if amt > 0}
    generate_reminders(owed_dict, members, output_dir)

    # Step 8: Generate yearly summary report
    generate_report(members, payments, fee_map, paid_map, unmatched, output_dir)

    print(f"Done. Output written to {output_dir}")


if __name__ == '__main__':
    main()
