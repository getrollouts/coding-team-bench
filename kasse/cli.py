"""Command-line interface and orchestration for the club fee management program."""

import os
import sys

from kasse.models import Member, Payment
from kasse import storage
from kasse import fees
from kasse import matching
from kasse import reminders
from kasse import report


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Orchestrates the entire workflow.

    Steps:
    1. Read members and payments from CSV files.
    2. Compute fees for all members.
    3. Match bank payments to members.
    4. Calculate final amounts owed.
    5. Generate reminder letters.
    6. Generate yearly summary.
    7. Write owed.csv.

    Args:
        members_path: Path to members CSV.
        bank_path: Path to bank CSV.
        output_dir: Output directory for all files.
    """
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Read input files
    members: list[Member] = storage.read_members(members_path)
    payments: list[Payment] = storage.read_payments(bank_path)

    # Step 2: Compute fees
    owed: dict[str, float] = fees.compute_all_fees(members)

    # Step 3: Match payments - also need to track unmatched payments
    # We need to call a function that returns both matched payments and unmatched
    # For now, we'll match and track unmatched separately
    member_payments: dict[str, list[float]] = {}
    matched_payment_set: set[int] = set()
    for i, payment in enumerate(payments):
        matched_ids = matching.match_payment_to_member(payment, members)
        if matched_ids:
            for member_id in matched_ids:
                if member_id not in member_payments:
                    member_payments[member_id] = []
                member_payments[member_id].append(float(payment.amount))
            matched_payment_set.add(i)

    # Collect unmatched payments
    unmatched_payments: list[Payment] = [payments[i] for i in range(len(payments)) if i not in matched_payment_set]

    # Step 4: Generate reminders for members who still owe money
    members_with_balance: list[tuple[str, float]] = []
    for member in members:
        member_id = member.member_id
        if member.status == 'honorary':
            continue
        amount_owed = owed.get(member_id, 0.0)
        # Subtract payments made
        payments_received = sum(member_payments.get(member_id, []))
        remaining = amount_owed - payments_received
        if remaining > 0:
            members_with_balance.append((member_id, round(remaining, 2)))

    reminders.generate_reminders(members_with_balance, output_dir)

    # Step 5: Generate yearly summary
    report.generate_summary(members, payments, owed, unmatched_payments, output_dir)

    # Step 6: Write owed.csv
    rows: list[list[str]] = []
    for member in members:
        member_id = member.member_id
        if member.status == 'honorary':
            continue
        amount_owed = owed.get(member_id, 0.0)
        payments_received = sum(member_payments.get(member_id, []))
        remaining = amount_owed - payments_received
        if remaining > 0:
            rows.append([member_id, f"{remaining:.2f}"])

    storage.write_csv_atomic(
        os.path.join(output_dir, 'owed.csv'),
        ['member_id', 'amount'],
        rows
    )


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
