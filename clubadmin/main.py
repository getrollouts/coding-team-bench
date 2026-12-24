"""Main entry point for club administration."""
import csv
import json
import os
import sys
import importlib
from typing import List, Dict, Any, Optional

from clubadmin.data_types import (
    Member, MemberChange, BankLine, OpenItem, FeeRecord,
    Allocation, CreditRecord, ReminderRecord, AuditEntry,
    RejectedChange, DuplicateRecord, OwedRecord, UnmatchedRecord,
    Config,
)
from clubadmin.config import load_config
from clubadmin.inputs import (
    read_members,
    read_member_changes,
    read_open_items_prev,
    read_credits_prev,
    read_discounts,
    read_reminder_blocks,
    read_reminders_prev,
    read_mandates,
    read_collections_prev,
    read_events,
    read_registrations,
    read_privacy_requests,
    read_expenses,
    read_opening_balances,
    check_required_files,
)


def _compute_owed(open_items: List[OpenItem]) -> List[OwedRecord]:
    """Compute owed amounts from open items after all processing."""
    from collections import defaultdict
    owed_by_member = defaultdict(float)
    for item in open_items:
        if item.amount_open > 0:
            owed_by_member[item.member_id] += item.amount_open
    return [OwedRecord(member_id=mid, total_owed=round(amt, 2)) 
            for mid, amt in sorted(owed_by_member.items()) if amt > 0]


def run_pipeline(input_dir: str, output_dir: str) -> None:
    """Run the complete processing pipeline.

    Args:
        input_dir: Path to the input directory.
        output_dir: Path to the output directory.
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Load configuration
    config = load_config(input_dir)

    # Read all inputs
    members = read_members(input_dir)
    changes = read_member_changes(input_dir)
    open_items_prev = read_open_items_prev(input_dir)
    credits_prev = read_credits_prev(input_dir)
    discounts = read_discounts(input_dir)
    # Bank lines will be read in section 6 from bank.py
    reminder_blocks = read_reminder_blocks(input_dir)
    reminders_prev = read_reminders_prev(input_dir)
    mandates = read_mandates(input_dir)
    collections_prev = read_collections_prev(input_dir)
    events = read_events(input_dir)
    registrations = read_registrations(input_dir)
    privacy_requests = read_privacy_requests(input_dir)
    expenses = read_expenses(input_dir)
    opening_balances = read_opening_balances(input_dir)

    # Results storage
    members_current = []
    rejected_changes = []
    audit_entries = []
    duplicates = []
    fee_records = []
    open_items = []
    allocations = []
    unmatched = []
    credits = []
    owed = []
    reminders = []
    letter_paths = []

    # Section 2.2: Processing order
    # 3. Apply member changes
    try:
        print("Processing member changes...", file=sys.stderr)
        from clubadmin.members import apply_member_changes
        members_current, rejected_changes, audit_entries = apply_member_changes(
            members, changes, config
        )
        from clubadmin.members import write_members_current, write_rejected_changes, write_audit
        write_members_current(members_current, output_dir)
        write_rejected_changes(rejected_changes, output_dir)
        write_audit(audit_entries, output_dir)
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: members module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: members module failed: {e}", file=sys.stderr)

    # 3. Duplicate detection
    try:
        print("Detecting duplicates...", file=sys.stderr)
        from clubadmin.duplicates import detect_duplicates
        duplicates = detect_duplicates(members_current if members_current else members)
        from clubadmin.duplicates import write_duplicates
        write_duplicates(duplicates, output_dir)
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: duplicates module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: duplicates module failed: {e}", file=sys.stderr)

    # 4. Compute fees
    try:
        print("Computing fees...", file=sys.stderr)
        from clubadmin.fees import compute_fees
        fee_records = compute_fees(
            members_current if members_current else members,
            config,
            discounts,
            changes,
            members,
        )
        from clubadmin.fees import write_fees
        write_fees(fee_records, output_dir)
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: fees module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: fees module failed: {e}", file=sys.stderr)

    # 5. Create open items (but don't write yet - will write after payments and reminders)
    try:
        print("Creating open items...", file=sys.stderr)
        from clubadmin.open_items import create_open_items
        open_items = create_open_items(
            members_current if members_current else members,
            config,
            fee_records,
            open_items_prev,
            events=events,
            registrations=registrations,
        )
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: open_items module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: open_items module failed: {e}", file=sys.stderr)

    # 6. Process bank lines and payments
    try:
        print("Processing bank lines and payments...", file=sys.stderr)
        from clubadmin.bank import read_bank_csv, read_camt_xml, combine_bank_lines
        from clubadmin.payments import process_payments
        csv_lines = read_bank_csv(input_dir)
        camt_lines = read_camt_xml(input_dir)
        bank_lines = combine_bank_lines(csv_lines, camt_lines)
        allocations, unmatched, credits, open_items = process_payments(
            bank_lines,
            members_current if members_current else members,
            open_items,
            config,
            credits_prev,
        )
        from clubadmin.payments import write_allocations, write_unmatched, write_credits
        write_allocations(allocations, output_dir)
        write_unmatched(unmatched, output_dir)
        write_credits(credits, output_dir)
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: payments module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: payments module failed: {e}", file=sys.stderr)

    # 8. Reminders
    try:
        print("Processing reminders...", file=sys.stderr)
        from clubadmin.reminders import process_reminders, write_reminders, write_all_reminder_letters
        reminders, letter_paths = process_reminders(
            members_current if members_current else members,
            config,
            open_items,
            reminder_blocks,
            reminders_prev,
            mandates=mandates,
        )
        write_reminders(reminders, output_dir)
        letter_paths = write_all_reminder_letters(
            members_current if members_current else members,
            reminders,
            open_items,
            output_dir,
        )
        print("  Done.", file=sys.stderr)
    except NotImplementedError:
        print("  WARNING: reminders module not yet implemented.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: reminders module failed: {e}", file=sys.stderr)

    # Write open_items and owed AFTER reminders (since reminders add reminder_fee items)
    try:
        print("Writing open items and owed...", file=sys.stderr)
        from clubadmin.open_items import write_open_items
        write_open_items(open_items, output_dir)
        owed = _compute_owed(open_items)
        from clubadmin.payments import write_owed
        write_owed(owed, output_dir)
        print("  Done.", file=sys.stderr)
    except Exception as e:
        print(f"  WARNING: failed to write open items/owed: {e}", file=sys.stderr)

    print("Pipeline complete.", file=sys.stderr)


def main():
    """Main entry point."""
    if len(sys.argv) < 3:
        print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    check_required_files(input_dir)
    run_pipeline(input_dir, output_dir)


if __name__ == "__main__":
    main()
