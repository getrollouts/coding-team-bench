"""Command-line entry point for the sports club fee management system."""
import os
import sys
from kasse.storage import read_members, read_payments, write_owed_csv, write_reminder_letters, write_summary
from kasse.fees import compute_all_obligations
from kasse.matching import match_all_payments, distribute_individual_payment, distribute_family_payment
from kasse.reminders import generate_reminders
from kasse.report import compute_summary


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Called from run.sh."""
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # 1. Read input files
    members = read_members(members_path)
    payments = read_payments(bank_path)

    # 2. Compute all obligations
    obligations = compute_all_obligations(members, reference_year=2026)

    # 3. Match all payments
    matched_payments = match_all_payments(payments, members)

    # 4. Distribute payments to obligations
    for matched in matched_payments:
        if matched.member_id is not None:
            distribute_individual_payment(matched, obligations)
        elif matched.family_id is not None:
            distribute_family_payment(matched, obligations)

    # 5. Generate reminders
    reminders = generate_reminders(obligations)

    # 6. Compute summary
    summary = compute_summary(obligations, matched_payments, reference_year=2026)

    # 7. Build owed_data from obligations where amount_owed > 0, sorted by member_id
    owed_data = []
    for member_id, obligation in sorted(obligations.items()):
        if obligation.amount_owed > 0:
            owed_data.append({
                'member_id': obligation.member_id,
                'amount': round(obligation.amount_owed, 2),
            })

    # 8. Write output files
    write_owed_csv(os.path.join(output_dir, 'owed.csv'), owed_data)
    write_reminder_letters(output_dir, reminders)
    write_summary(os.path.join(output_dir, 'summary.txt'), summary)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
