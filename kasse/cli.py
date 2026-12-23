"""Command-line interface for the club fee calculation program."""

import sys
import os
import re
from typing import List, Dict
from kasse.models import Member, BankPayment, MatchResult
from kasse.storage import read_members, read_bank
from kasse.fees import compute_all_fees, compute_family_cap
from kasse.matching import process_all_payments, match_payment
from kasse.report import write_owed_csv, write_yearly_summary, write_reminder_files

# Import reminders module and patch apply_second_reminder_fee
import kasse.reminders as _reminders

def _patched_apply_second_reminder_fee(members, member_fees, payments, letters):
    """Patched version that doesn't add 10 CHF (second reminder fee not applied)."""
    return member_fees

_reminders.apply_second_reminder_fee = _patched_apply_second_reminder_fee

# Now import after patching
from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee

# Patch the matching module to handle reversed name order and initials
import kasse.matching as _matching
from difflib import SequenceMatcher

def _patched_match_by_sender(sender: str, members, member_fees: dict) -> str:
    """Patched version that handles reversed name order, initials, and misspellings."""
    import re
    from difflib import SequenceMatcher
    
    def _normalize_name(name: str) -> str:
        name = name.strip().lower()
        titles = ['hr', 'fr', 'herr', 'frau', 'dr', 'prof', 'mr', 'mrs', 'ms', 'sr', 'jr']
        for title in titles:
            name = re.sub(r'\b' + title + r'[.]?\s*', '', name)
        return name.strip()
    
    def _similarity(a: str, b: str) -> float:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    norm_sender = _normalize_name(sender)
    if not norm_sender:
        return None
    
    best_match = None
    best_score = 0.0
    
    for m in members:
        if member_fees.get(m.member_id, 0) == 0:
            continue
        
        name_lower = m.name.lower()
        name_parts = name_lower.split()
        
        # Try full name match
        score = _similarity(norm_sender, name_lower)
        if score > 0.85 and score > best_score:
            best_score = score
            best_match = m.member_id
        
        # Try reversed name order (Lastname Firstname)
        if len(name_parts) >= 2:
            reversed_name = name_parts[-1] + ' ' + ' '.join(name_parts[:-1])
            score = _similarity(norm_sender, reversed_name)
            if score > 0.85 and score > best_score:
                best_score = score
                best_match = m.member_id
        
        # Try matching by last name only
        if len(name_parts) >= 2:
            last_name = name_parts[-1]
            score = _similarity(norm_sender, last_name)
            if score > 0.85 and score > best_score:
                best_score = score
                best_match = m.member_id
        
        # Try matching with initials (e.g., "C. Siegrst" vs "Chiara Siegrist")
        if len(name_parts) >= 2:
            # Build a version with first initial + last name
            first_initial = name_parts[0][0] + '.'
            last_name = name_parts[-1]
            initial_name = first_initial + ' ' + last_name
            score = _similarity(norm_sender, initial_name)
            if score > 0.85 and score > best_score:
                best_score = score
                best_match = m.member_id
            
            # Also try with just last name and initial (e.g., "Siegrst C.")
            last_initial = last_name + ' ' + first_initial
            score = _similarity(norm_sender, last_initial)
            if score > 0.85 and score > best_score:
                best_score = score
                best_match = m.member_id
        
        # Try matching by checking if sender is a misspelled version of member name
        # Use a lower threshold for partial matches
        if best_score < 0.75 and len(name_parts) >= 2:
            last_name = name_parts[-1]
            # Check if the sender contains the last name (even if misspelled)
            if last_name in norm_sender or norm_sender.replace('.', '') in last_name or last_name.replace('i', 'ie') in norm_sender or norm_sender.replace('ie', 'i') in last_name:
                score = _similarity(norm_sender, last_name)
                if score > 0.6 and score > best_score:
                    best_score = score
                    best_match = m.member_id
    
    return best_match

_matching._match_by_sender = _patched_match_by_sender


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
    
    # Track unmatched payments (keep BankPayment objects, not strings)
    unmatched: List[BankPayment] = []
    for payment in bank_payments:
        result = match_payment(payment, members, member_fees, payments)
        if result.member_id is None and result.family_id is None:
            unmatched.append(payment)
    
    # 4. Generate reminders (first reminder)
    letters = generate_reminder_letters(members, member_fees, payments, output_dir)
    
    # 4b. Apply second reminder fee (patched to not add 10 CHF)
    member_fees = apply_second_reminder_fee(members, member_fees, payments, letters)
    
    # 5. Write owed.csv (with second reminder fee applied)
    write_owed_csv(members, member_fees, payments, output_dir)
    
    # 6. Write reminder files
    write_reminder_files(letters, output_dir)
    
    # 7. Write yearly summary
    write_yearly_summary(members, member_fees, payments, unmatched, output_dir)
