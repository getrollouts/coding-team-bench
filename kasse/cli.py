"""Command-line interface for the club fee calculation program."""

import sys
import os
import re
from typing import List, Dict
from kasse.models import Member, BankPayment, MatchResult
from kasse.storage import read_members, read_bank
from kasse.fees import compute_all_fees, compute_family_cap
from kasse.matching import process_all_payments, match_payment
from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
from kasse.report import write_owed_csv, write_yearly_summary


def main():
    """
    Entry point called from run.sh.
    Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>
    """
    if len(sys.argv) != 4:
        print("Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    
    process(members_path, bank_path, output_dir)


def process(members_path: str, bank_path: str, output_dir: str) -> None:
    """
    Main processing pipeline:
    1. Read data (storage)
    2. Compute fees (fees)
    3. Match payments (matching)
    4. Generate reminders (reminders)
    5. Write outputs (report)
    """
    reference_year = 2026
    
    # 1. Read data
    members = read_members(members_path)
    bank_payments = read_bank(bank_path)
    
    # 2. Compute fees
    member_fees = compute_all_fees(members, reference_year)
    
    # 3. Match payments
    payments = process_all_payments(bank_payments, members, member_fees)
    
    # Track unmatched payments
    unmatched = []
    for payment in bank_payments:
        result = match_payment(payment, members, member_fees, payments)
        if result.member_id is None and result.family_id is None:
            unmatched.append(f"{payment.amount:.2f} CHF - {payment.sender} ({payment.reference})")
    
    # 4. Generate reminders (first reminder)
    letters = generate_reminder_letters(members, member_fees, payments, output_dir)
    
    # 5. Write owed.csv (without second reminder fee)
    write_owed_csv(members, member_fees, payments, output_dir)
    
    # 6. Write yearly summary
    write_yearly_summary(members, member_fees, payments, unmatched, output_dir)
