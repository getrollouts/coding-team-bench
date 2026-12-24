#!/usr/bin/env python3
"""Entry point for the club administration program."""
import sys
import os
import json
import csv
import io
import tempfile
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from datetime import date, datetime
from dataclasses import dataclass, field, asdict
from typing import Optional

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin import input_reader
from clubadmin import members
from clubadmin import fees


def round_amount(value):
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def fmt_amount(value):
    """Format an amount to exactly 2 decimal places."""
    return f"{value:.2f}"


def write_csv_file(filepath, rows, fieldnames):
    """Write rows to a CSV file with the given fieldnames."""
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def batch_run(input_dir, output_dir):
    """Execute the batch processing pipeline."""
    os.makedirs(output_dir, exist_ok=True)

    # Read config
    config = input_reader.read_config(input_dir)
    if config is None:
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)

    year = config['year']
    today_str = config['today']
    today = date.fromisoformat(today_str)

    # Read members
    members_data = input_reader.read_members(input_dir)

    # Read member changes
    changes_data = input_reader.read_member_changes(input_dir)

    # Read discounts
    discounts_data = input_reader.read_discounts(input_dir)

    # Track members_current for downstream steps
    members_current = []

    # Step 1: Apply member changes (T02) -> F-01, F-03, F-04
    try:
        rejected_changes = members.apply_changes(
            members_data, changes_data, config, today
        )
        rejected_changes_list = rejected_changes['rejected']
        audit_entries = rejected_changes['audit']

        write_csv_file(
            os.path.join(output_dir, 'rejected_changes.csv'),
            rejected_changes_list,
            ['change_id', 'member_id', 'field', 'reason']
        )
        write_csv_file(
            os.path.join(output_dir, 'audit.csv'),
            audit_entries,
            ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
        )
        print("OK: rejected_changes.csv, audit.csv", file=sys.stderr)
    except NotImplementedError:
        print("WARNING: apply_changes not yet implemented (T02)", file=sys.stderr)
        write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), [],
                       ['change_id', 'member_id', 'field', 'reason'])
        write_csv_file(os.path.join(output_dir, 'audit.csv'), [],
                       ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    except Exception as e:
        print(f"ERROR in apply_changes: {e}", file=sys.stderr)

    # Step 2: Produce members_current.csv (T03)
    try:
        members_current = members.produce_members_current(
            members_data, changes_data, config, today
        )
        write_csv_file(
            os.path.join(output_dir, 'members_current.csv'),
            members_current,
            ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
             'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
        )
        print("OK: members_current.csv", file=sys.stderr)
    except NotImplementedError:
        print("WARNING: produce_members_current not yet implemented (T03)", file=sys.stderr)
        write_csv_file(os.path.join(output_dir, 'members_current.csv'), [],
                       ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                        'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])
    except Exception as e:
        print(f"ERROR in produce_members_current: {e}", file=sys.stderr)

    # Step 3: Detect duplicates (T04) - depends on members_current
    try:
        if members_current:
            duplicates = members.detect_duplicates(members_current)
            write_csv_file(
                os.path.join(output_dir, 'duplicates.csv'),
                duplicates,
                ['member_id_a', 'member_id_b', 'reason']
            )
            print("OK: duplicates.csv", file=sys.stderr)
        else:
            print("WARNING: no members_current data for duplicates", file=sys.stderr)
            write_csv_file(os.path.join(output_dir, 'duplicates.csv'), [],
                           ['member_id_a', 'member_id_b', 'reason'])
    except NotImplementedError:
        print("WARNING: detect_duplicates not yet implemented (T04)", file=sys.stderr)
        write_csv_file(os.path.join(output_dir, 'duplicates.csv'), [],
                       ['member_id_a', 'member_id_b', 'reason'])
    except Exception as e:
        print(f"ERROR in detect_duplicates: {e}", file=sys.stderr)

    # Step 4: Compute fees (T05, T06) - depends on members_current
    try:
        if members_current:
            fees_list = fees.compute_fees(members_current, config, discounts_data, year, members_data, changes_data)
            write_csv_file(
                os.path.join(output_dir, 'fees.csv'),
                fees_list,
                ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                 'discount', 'family_reduction', 'fee']
            )
            print("OK: fees.csv", file=sys.stderr)
        else:
            print("WARNING: no members_current data for fees", file=sys.stderr)
            write_csv_file(os.path.join(output_dir, 'fees.csv'), [],
                           ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                            'discount', 'family_reduction', 'fee'])
    except NotImplementedError:
        print("WARNING: compute_fees not yet implemented (T05/T06)", file=sys.stderr)
        write_csv_file(os.path.join(output_dir, 'fees.csv'), [],
                       ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                        'discount', 'family_reduction', 'fee'])
    except Exception as e:
        print(f"ERROR in compute_fees: {e}", file=sys.stderr)

    print("Batch run complete.", file=sys.stderr)


def serve_run(input_dir, port):
    """Execute the processing and serve HTTP interface."""
    tmp_out = tempfile.mkdtemp(prefix='serve_')
    batch_run(input_dir, tmp_out)
    print(f"Serving on port {port}...", file=sys.stderr)
    print("HTTP interface not yet implemented.", file=sys.stderr)


def main():
    if len(sys.argv) < 2:
        print("Usage: python __main__.py <batch|serve> ...", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]

    if mode == 'batch':
        if len(sys.argv) < 4:
            print("Usage: python __main__.py batch <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        batch_run(input_dir, output_dir)

    elif mode == 'serve':
        if len(sys.argv) < 4:
            print("Usage: python __main__.py serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        port = int(sys.argv[3])
        serve_run(input_dir, port)

    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
