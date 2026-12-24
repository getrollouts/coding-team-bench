"""Main entry point for the club administration system."""
import sys
import os
import json
import csv
import traceback

# Add the project root to sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from club.input import read_config, read_members, read_member_changes, read_discounts
from club.members import apply_changes, detect_duplicates
from club.fees import compute_fees
from club.output import write_members_current, write_duplicates, write_rejected_changes, write_audit, write_fees


def member_to_dict(member):
    """Convert a Member to a dictionary."""
    return {
        'member_id': member.member_id,
        'first_name': member.first_name,
        'last_name': member.last_name,
        'birth_date': member.birth_date,
        'street': member.street,
        'zip': member.zip,
        'city': member.city,
        'email': member.email,
        'iban': member.iban,
        'family_id': member.family_id,
        'status': member.status,
        'joined': member.joined,
        'left': member.left
    }


def audit_to_dict(entry):
    """Convert an AuditEntry to a dictionary."""
    return {
        'date': entry.date,
        'change_id': entry.change_id,
        'member_id': entry.member_id,
        'field': entry.field,
        'old_value': entry.old_value,
        'new_value': entry.new_value
    }


def rejected_to_dict(rejected):
    """Convert a RejectedChange to a dictionary."""
    return {
        'change_id': rejected.change_id,
        'member_id': rejected.member_id,
        'field': rejected.field,
        'reason': rejected.reason
    }


def duplicate_to_dict(dup):
    """Convert a Duplicate to a dictionary."""
    return {
        'member_id_a': dup.member_id_a,
        'member_id_b': dup.member_id_b,
        'reason': dup.reason
    }


def fee_to_dict(fee):
    """Convert a Fee to a dictionary."""
    return {
        'member_id': fee.member_id,
        'year': str(fee.year),
        'class_h1': fee.class_h1,
        'class_h2': fee.class_h2,
        'fee_h1': "{:.2f}".format(fee.fee_h1),
        'fee_h2': "{:.2f}".format(fee.fee_h2),
        'discount': "{:.2f}".format(fee.discount),
        'family_reduction': "{:.2f}".format(fee.family_reduction),
        'fee': "{:.2f}".format(fee.fee)
    }


def run_batch(input_dir, output_dir):
    """Run the batch processing pipeline."""
    config_path = os.path.join(input_dir, 'config.json')
    members_path = os.path.join(input_dir, 'members.csv')

    if not os.path.exists(config_path):
        print("Error: Required file config.json not found in " + input_dir, file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(members_path):
        print("Error: Required file members.csv not found in " + input_dir, file=sys.stderr)
        sys.exit(2)

    os.makedirs(output_dir, exist_ok=True)

    print("Reading input files...", file=sys.stderr)
    config = read_config(input_dir)
    members = read_members(input_dir)
    changes = read_member_changes(input_dir)
    discounts = read_discounts(input_dir)

    today = config.today
    year = config.year

    # Step 1: Apply member changes (T02) -> F-03, F-04
    print("Applying member changes...", file=sys.stderr)
    try:
        original_members = list(members)
        updated_members, audit_entries, rejected_changes = apply_changes(members, changes, today)
        rejected_dicts = [rejected_to_dict(r) for r in rejected_changes]
        write_rejected_changes(os.path.join(output_dir, 'rejected_changes.csv'), rejected_dicts)
        audit_dicts = [audit_to_dict(a) for a in audit_entries]
        write_audit(os.path.join(output_dir, 'audit.csv'), audit_dicts)
        print("  Applied " + str(len(audit_entries)) + " changes, rejected " + str(len(rejected_changes)), file=sys.stderr)
    except Exception as e:
        print("  Warning: Failed to apply changes: " + str(e), file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        write_rejected_changes(os.path.join(output_dir, 'rejected_changes.csv'), [])
        write_audit(os.path.join(output_dir, 'audit.csv'), [])
        updated_members = members

    # Step 2: Detect duplicates and produce members_current (T03) -> F-01, F-02
    print("Detecting duplicates...", file=sys.stderr)
    try:
        duplicates = detect_duplicates(updated_members)
        members_dicts = [member_to_dict(m) for m in updated_members]
        write_members_current(os.path.join(output_dir, 'members_current.csv'), members_dicts)
        duplicates_dicts = [duplicate_to_dict(d) for d in duplicates]
        write_duplicates(os.path.join(output_dir, 'duplicates.csv'), duplicates_dicts)
        print("  Found " + str(len(duplicates)) + " duplicate pairs", file=sys.stderr)
    except Exception as e:
        print("  Warning: Failed to detect duplicates: " + str(e), file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        members_dicts = [member_to_dict(m) for m in updated_members]
        write_members_current(os.path.join(output_dir, 'members_current.csv'), members_dicts)
        write_duplicates(os.path.join(output_dir, 'duplicates.csv'), [])

    # Step 3: Compute fees (T04) -> F-10
    print("Computing fees...", file=sys.stderr)
    try:
        fees = compute_fees(original_members, updated_members, config, discounts, changes)
        fees_dicts = [fee_to_dict(f) for f in fees]
        write_fees(os.path.join(output_dir, 'fees.csv'), fees_dicts)
        print("  Computed " + str(len(fees)) + " fee records", file=sys.stderr)
    except Exception as e:
        print("  Warning: Failed to compute fees: " + str(e), file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        write_fees(os.path.join(output_dir, 'fees.csv'), [])

    print("Batch processing complete.", file=sys.stderr)


def run_serve(input_dir, port):
    """Run the HTTP server (placeholder for section 13)."""
    print("Serve mode on port " + port + " not yet implemented.", file=sys.stderr)
    sys.exit(1)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python main.py <batch|serve> <input_dir> <output_dir|port>", file=sys.stderr)
        sys.exit(2)

    command = sys.argv[1]

    if command == 'batch':
        if len(sys.argv) < 4:
            print("Usage: python main.py batch <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(2)
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        run_batch(input_dir, output_dir)
    elif command == 'serve':
        if len(sys.argv) < 4:
            print("Usage: python main.py serve <input_dir> <port>", file=sys.stderr)
            sys.exit(2)
        input_dir = sys.argv[2]
        port = sys.argv[3]
        run_serve(input_dir, port)
    else:
        print("Unknown command: " + command, file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
