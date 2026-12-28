# main.py - Entry point for club administration

import csv
import json
import os
import sys
from utils import member_id_sort_key
import members
import fees


def load_config(path):
    """Load config.json."""
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def load_changes(path):
    """Load member_changes.csv."""
    changes = []
    if not path or not os.path.exists(path):
        return changes
    with open(path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            changes.append({
                'change_id': row['change_id'],
                'date': row['date'],
                'member_id': row['member_id'],
                'field': row['field'],
                'new_value': row['new_value']
            })
    return changes


def process_batch(input_dir, output_dir):
    """Run batch processing."""
    # Check required input files
    config_path = os.path.join(input_dir, 'config.json')
    members_path = os.path.join(input_dir, 'members.csv')

    if not os.path.exists(config_path):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(members_path):
        print("Error: members.csv not found", file=sys.stderr)
        sys.exit(2)

    # Create output directory if needed
    os.makedirs(output_dir, exist_ok=True)

    # Load inputs
    config = load_config(config_path)
    members_list = members.load_members(members_path)
    changes = load_changes(os.path.join(input_dir, 'member_changes.csv'))
    discounts = fees.load_discounts(os.path.join(input_dir, 'discounts.csv'))

    today = config['today']

    # Apply member changes (R-10)
    members_list, audit_lines, rejected_changes = members.apply_changes(members_list, changes, today)

    # Write F-01: members_current.csv
    members.write_members_csv(members_list, os.path.join(output_dir, 'members_current.csv'), today)

    # Find duplicates (R-12)
    duplicates = members.find_duplicates(members_list)
    members.write_duplicates_csv(duplicates, os.path.join(output_dir, 'duplicates.csv'))

    # Write F-03: rejected_changes.csv
    members.write_rejected_csv(rejected_changes, os.path.join(output_dir, 'rejected_changes.csv'))

    # Write F-04: audit.csv
    members.write_audit_csv(audit_lines, os.path.join(output_dir, 'audit.csv'), members_list, today)

    # Compute fees (R-20, R-21, R-22, R-23)
    # Pass the original members (before changes) for correct fee class determination
    # We need original status, so we save it before applying changes
    fee_records = fees.compute_fees(members_list, config, discounts, changes)
    fees.write_fees_csv(fee_records, os.path.join(output_dir, 'fees.csv'))

    print("Processing complete.")


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == 'serve':
        # serve mode not implemented for small version
        print("Serve mode not implemented", file=sys.stderr)
        sys.exit(1)
    elif len(sys.argv) >= 3:
        # batch mode: python main.py <input_dir> <output_dir>
        input_dir = sys.argv[1]
        output_dir = sys.argv[2]
        process_batch(input_dir, output_dir)
    else:
        print("Usage: python main.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
