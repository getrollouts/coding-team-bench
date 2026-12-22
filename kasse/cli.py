"""Command-line interface for the sports club fee system."""

import argparse
import os
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from kasse.models import MemberBalance
from kasse.storage import read_members, read_bank, write_owed_csv, write_reminder, write_summary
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
    parser = argparse.ArgumentParser(description='Sports club fee calculation and payment matching')
    parser.add_argument('members_csv', help='Path to the members CSV file')
    parser.add_argument('bank_csv', help='Path to the bank CSV file')
    parser.add_argument('output_dir', help='Directory where output files will be written')
    return parser.parse_args(argv)


def main(argv=None):
    """Main entry point. Orchestrates the full pipeline."""
    args = parse_args(argv)

    members_csv = args.members_csv
    bank_csv = args.bank_csv
    output_dir = args.output_dir

    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Step 1: Read input data
    members = read_members(members_csv)
    payments = read_bank(bank_csv)

    # Step 2: Determine fee year from bank payments
    # Use the most common year from payment dates
    years = [p.date.year for p in payments]
    fee_year = Counter(years).most_common(1)[0][0]

    # Step 3: Calculate fees
    individual_fees = {}
    for member in members:
        fee = calculate_fee(member, fee_year)
        individual_fees[member.member_id] = fee

    family_fees = calculate_family_fees(members, fee_year)

    # Step 4: Match payments
    matched_payments, unmatched_payments = match_payments(payments, members, family_fees)

    # Step 5: Compute balances
    # Track total payments per member and per family
    member_payments = {m.member_id: 0.0 for m in members}
    family_payments = {fid: 0.0 for fid in family_fees}

    for match in matched_payments:
        if match.is_unmatched:
            continue
        if match.matched_family_id:
            family_payments[match.matched_family_id] += match.payment.amount
        for mid in match.matched_member_ids:
            member_payments[mid] += match.payment.amount

    # Build balances
    balances = []
    for member in members:
        mid = member.member_id
        individual_fee = individual_fees[mid]
        family_id = member.family_id

        # Skip honorary members
        if member.status == 'honorary':
            continue

        if family_id and family_id in family_fees:
            # Family member: distribute family remaining proportionally
            family_fee_info = family_fees[family_id]
            family_total_fee = family_fee_info.total_fee  # sum before cap
            family_capped_fee = family_fee_info.capped_fee
            family_paid = family_payments.get(family_id, 0.0)
            family_remaining = max(0, family_capped_fee - family_paid)

            if family_total_fee > 0:
                individual_share = individual_fee * (family_remaining / family_total_fee)
            else:
                individual_share = 0.0

            # Round to 1 decimal
            individual_share = round(individual_share, 1)

            # If remaining < 0.50, set to 0 (not included in owed.csv)
            if individual_share < 0.50:
                individual_share = 0.0

            total_paid = family_paid * (individual_fee / family_total_fee) if family_total_fee > 0 else 0.0
            total_paid = round(total_paid, 1)

            balances.append({
                'member_id': mid,
                'individual_fee': individual_fee,
                'total_paid': total_paid,
                'remaining': individual_share,
                'in_family': True,
                'family_id': family_id,
            })
        else:
            # Not in a family
            total_paid = member_payments.get(mid, 0.0)
            remaining = individual_fee - total_paid
            remaining = round(remaining, 1)
            if remaining < 0:
                remaining = 0.0

            balances.append({
                'member_id': mid,
                'individual_fee': individual_fee,
                'total_paid': total_paid,
                'remaining': remaining,
                'in_family': False,
                'family_id': None,
            })

    # Filter: only include members with remaining > 0
    owed_balances = [b for b in balances if b['remaining'] > 0]

    # Step 6: Write owed.csv
    write_owed_csv(os.path.join(output_dir, 'owed.csv'), owed_balances)

    # Step 7: Generate reminders
    first_reminder_date = date(fee_year, 2, 1)  # Default: Feb 1 of fee year

    # Build MemberBalance objects for reminders
    reminder_balances = []
    for b in balances:
        if b['remaining'] > 0:
            reminder_balances.append(MemberBalance(
                member_id=b['member_id'],
                individual_fee=b['individual_fee'],
                total_paid=b['total_paid'],
                remaining=b['remaining'],
                in_family=b['in_family'],
                family_id=b['family_id'],
            ))

    generate_reminders(members, reminder_balances, first_reminder_date, output_dir)

    # Step 8: Generate summary
    summary_content = generate_summary(members, reminder_balances, unmatched_payments, fee_year, output_dir)
    write_summary(os.path.join(output_dir, 'summary.txt'), summary_content)

    print(f"Processing complete. Output written to {output_dir}")


if __name__ == '__main__':
    main()
