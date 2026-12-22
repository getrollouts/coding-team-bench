"""CLI entry point for the Club Fee Management System."""
import sys
from typing import List, Dict
from datetime import date
from .models import Member, BankPayment, MemberFee, PaymentMatch, ReminderLetter, YearlySummary
from .storage import read_members, read_bank_payments, write_owed_csv, write_reminder_letter, write_summary
from .fees import compute_member_fee, apply_family_cap
from .matching import match_payments, apply_matched_payments
from .reminders import generate_reminders
from .report import generate_yearly_summary


def main() -> None:
    """Main entry point for the CLI."""
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_csv_path: str = sys.argv[1]
    bank_csv_path: str = sys.argv[2]
    output_dir: str = sys.argv[3]

    # Step 1: Read input files
    members: List[Member] = read_members(members_csv_path)
    payments: List[BankPayment] = read_bank_payments(bank_csv_path)

    # Step 2: Determine reference year from bank payment dates
    reference_year: int = 2026
    if payments:
        reference_year = payments[0].date.year

    # Step 3: Compute individual fees
    individual_fees: List[MemberFee] = []
    for member in members:
        fee: MemberFee = compute_member_fee(member, reference_year)
        individual_fees.append(fee)

    # Step 4: Apply family cap
    effective_fees: List[MemberFee] = apply_family_cap(individual_fees)

    # Step 5: Match payments
    matches: List[PaymentMatch] = match_payments(payments, members, effective_fees)

    # Step 6: Apply matched payments to balances
    owed: Dict[str, float] = apply_matched_payments(matches, effective_fees)

    # Step 7: Generate reminders
    reminders: List[ReminderLetter] = generate_reminders(owed, members)

    # Step 8: Generate yearly summary
    summary: YearlySummary = generate_yearly_summary(members, effective_fees, matches, owed)

    # Step 9: Write output files
    write_owed_csv(f"{output_dir}/owed.csv", owed)
    for letter in reminders:
        write_reminder_letter(f"{output_dir}/reminder_{letter.member_id}.txt", letter)
    write_summary(f"{output_dir}/summary.txt", summary)


if __name__ == "__main__":
    main()
