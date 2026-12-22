"""CLI entry-point for the Club Fee Management System."""
from __future__ import annotations
import sys
import os
import shutil
import tempfile
from .storage import read_members, read_bank_payments, determine_reference_year, write_owed_csv
from .fees import compute_fees
from .matching import match_payments, compute_balances


def main() -> None:
    """Parse CLI arguments and orchestrate the program."""
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Step 1: Read input files
    members = read_members(members_path)
    payments = read_bank_payments(bank_path)
    
    # Step 2: Determine reference year
    ref_year = determine_reference_year(payments)
    print(f"Reference year: {ref_year}")
    
    # Step 3: Compute fees
    fees_map = compute_fees(members, ref_year)
    print(f"Computed fees for {len(fees_map)} members")
    
    # Step 4: Match payments
    payment_map, unmatched = match_payments(payments, members, fees_map, ref_year)
    print(f"Matched payments for {len(payment_map)} members, {len(unmatched)} unmatched")
    
    # Step 5: Compute balances
    balances = compute_balances(members, fees_map, payment_map)
    
    # Step 6: Write owed.csv
    write_owed_csv(balances, output_dir)
    
    # Step 7: Generate reminders
    try:
        from .reminders import generate_reminders
        generate_reminders(balances, output_dir)
    except ImportError:
        print("Reminders module not available, skipping")
    
    # Step 8: Generate summary
    try:
        from .report import generate_summary
        generate_summary(members, fees_map, payment_map, balances, output_dir)
    except ImportError:
        print("Report module not available, skipping")
    
    print(f"Done. Output written to {output_dir}")


if __name__ == "__main__":
    main()
