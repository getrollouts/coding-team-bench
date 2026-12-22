"""Command-line entry point for the Sports Club Fee Management System."""

import argparse
import os
import re
from datetime import date

from kasse.models import BankPayment, Member, UnmatchedPayment
from kasse.storage import (
    read_bank_payments,
    read_members,
    write_owed_csv,
    write_reminder_letter,
    write_summary_report,
)
from kasse.fees import compute_all_fees
from kasse.matching import match_all_payments
from kasse.report import generate_summary_report
from kasse.reminders import generate_all_reminders


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(description="Sports Club Fee Management System")
    parser.add_argument("members_csv", help="Path to members CSV file")
    parser.add_argument("bank_csv", help="Path to bank payments CSV file")
    parser.add_argument("output_dir", help="Directory for output files")
    args = parser.parse_args()

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)

    # Step 1: Read data
    members: list[Member] = read_members(args.members_csv)
    payments: list[BankPayment] = read_bank_payments(args.bank_csv)

    # Step 2: Determine current year from data
    current_year = determine_current_year(payments, members)

    # Step 3: Calculate fees
    members = compute_all_fees(members, current_year)

    # Step 4: Match payments
    matched_payments, unmatched_payments = match_all_payments(payments, members)

    # Step 5: Apply payments to members
    apply_payments(members, matched_payments)

    # Step 6: Calculate final owed amounts
    calculate_owed_amounts(members)

    # Step 7: Write owed.csv
    owed_data = [(m.member_id, round(m.amount_owed, 2)) for m in members if m.amount_owed > 0]
    owed_data.sort(key=lambda x: x[0])
    write_owed_csv(os.path.join(args.output_dir, "owed.csv"), owed_data)

    # Step 8: Generate reminder letters
    generate_all_reminders(
        [m for m in members if m.amount_owed > 0], args.output_dir
    )

    # Step 9: Generate yearly summary
    summary = generate_summary_report(
        members, matched_payments, unmatched_payments, current_year
    )
    write_summary_report(os.path.join(args.output_dir, "summary.txt"), summary)


def determine_current_year(payments: list[BankPayment], members: list[Member]) -> int:
    """Determine the current year from the data (uses bank payment dates)."""
    if payments:
        years = [p.date.year for p in payments]
        return max(years)
    elif members:
        join_years = [m.joined.year for m in members]
        return max(join_years)
    else:
        return 2026


def apply_payments(members: list[Member], matched_payments: list[BankPayment]) -> None:
    """Apply matched payments to member accounts."""
    member_paid: dict[str, float] = {m.member_id: 0.0 for m in members}

    for payment in matched_payments:
        if payment.matched_member_ids is None:
            continue
        matched_ids = payment.matched_member_ids
        total_matched = payment.matched_amount

        if len(matched_ids) == 1:
            mid = matched_ids[0]
            if mid in member_paid:
                member_paid[mid] += total_matched
        else:
            family_members = [m for m in members if m.member_id in matched_ids]
            total_capped = sum(m.capped_fee for m in family_members)
            if total_capped > 0:
                for m in family_members:
                    share = (m.capped_fee / total_capped) * total_matched
                    if m.member_id in member_paid:
                        member_paid[m.member_id] += share

    for member in members:
        member.amount_paid = member_paid.get(member.member_id, 0.0)


def calculate_owed_amounts(members: list[Member]) -> None:
    """Calculate final owed amounts for all members."""
    for member in members:
        owed = member.capped_fee - member.amount_paid
        if owed < 0:
            owed = 0.0
        member.amount_owed = owed


if __name__ == "__main__":
    main()
