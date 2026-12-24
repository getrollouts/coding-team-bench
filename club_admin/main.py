"""Main entry point for the club administration system."""
import sys
import os
import json
import csv
from typing import List, Dict, Any
import copy

from . import config as config_mod
from . import io as io_mod
from . import members as members_mod
from . import fees as fees_mod
from .data_types import Member, Change, Discount, FeeRecord, RejectedChange, AuditEntry, Duplicate


def run_batch(input_dir: str, output_dir: str) -> None:
    """Run the full batch processing pipeline.

    Args:
        input_dir: Path to the input directory.
        output_dir: Path to the output directory.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Load configuration
    cfg = config_mod.load_config(input_dir)
    today = cfg.today
    year = cfg.year

    # Read input files
    members_raw = io_mod.read_csv_required(input_dir, 'members.csv')
    members: List[Member] = io_mod.read_members(members_raw)

    changes_raw = io_mod.read_csv_optional(input_dir, 'member_changes.csv')
    changes: List[Change] = io_mod.read_changes(changes_raw)

    discounts_raw = io_mod.read_csv_optional(input_dir, 'discounts.csv')
    discounts: List[Discount] = io_mod.read_discounts(discounts_raw)

    # Make deep copies for different purposes:
    # - original_members: for fee class determination (original status, birth_date, etc.)
    # - current_members: for owes_half check (current left, status, etc.)
    original_members = copy.deepcopy(members)

    # Process members (apply changes, detect duplicates)
    # This modifies members in place
    current_members, rejected_changes, audit_entries, duplicates, _ = members_mod.process_members(
        members, changes, today
    )

    # Compute fees using both original and current member data
    fee_records = fees_mod.compute_fees(
        current_members, original_members, cfg.fees, year, discounts, cfg.family_cap, changes
    )

    # Write outputs with independent try/except blocks
    _write_members_current(output_dir, current_members)
    _write_duplicates(output_dir, duplicates)
    _write_rejected_changes(output_dir, rejected_changes)
    _write_audit(output_dir, audit_entries)
    _write_fees(output_dir, fee_records)


def _write_members_current(output_dir: str, members: List[Member]) -> None:
    """Write members_current.csv (F-01)."""
    headers = ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
               'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    rows = []
    for m in sorted(members, key=lambda x: x.member_id):
        rows.append([
            m.member_id, m.first_name, m.last_name, m.birth_date,
            m.street, m.zip, m.city, m.email, m.iban,
            m.family_id, m.status, m.joined, m.left
        ])
    io_mod.write_csv(output_dir, 'members_current.csv', headers, rows)


def _write_duplicates(output_dir: str, duplicates: List[Duplicate]) -> None:
    """Write duplicates.csv (F-02)."""
    headers = ['member_id_a', 'member_id_b', 'reason']
    rows = []
    for d in duplicates:
        rows.append([d.member_id_a, d.member_id_b, d.reason])
    io_mod.write_csv(output_dir, 'duplicates.csv', headers, rows)


def _write_rejected_changes(output_dir: str, rejected: List[RejectedChange]) -> None:
    """Write rejected_changes.csv (F-03)."""
    headers = ['change_id', 'member_id', 'field', 'reason']
    rows = []
    for r in rejected:
        rows.append([r.change_id, r.member_id, r.field, r.reason])
    io_mod.write_csv(output_dir, 'rejected_changes.csv', headers, rows)


def _write_audit(output_dir: str, audit: List[AuditEntry]) -> None:
    """Write audit.csv (F-04)."""
    headers = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    rows = []
    for a in audit:
        rows.append([a.date, a.change_id, a.member_id, a.field, a.old_value, a.new_value])
    io_mod.write_csv(output_dir, 'audit.csv', headers, rows)


def _write_fees(output_dir: str, fees_list: List[FeeRecord]) -> None:
    """Write fees.csv (F-10)."""
    headers = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
               'discount', 'family_reduction', 'fee']
    rows = []
    for f in sorted(fees_list, key=lambda x: x.member_id):
        rows.append([
            f.member_id, str(f.year), f.class_h1, f.class_h2,
            f.fee_h1, f.fee_h2, f.discount, f.family_reduction, f.fee
        ])
    io_mod.write_csv(output_dir, 'fees.csv', headers, rows)


def serve(input_dir: str, port: str) -> None:
    """Run in serve mode (not implemented yet for the small version).

    Args:
        input_dir: Path to the input directory.
        port: Port number to listen on.
    """
    print("Serve mode not yet implemented for the small version.", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m club_admin.main <batch|serve> ...", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]

    if mode == 'batch':
        if len(sys.argv) < 4:
            print("Usage: python -m club_admin.main batch <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        try:
            run_batch(input_dir, output_dir)
        except Exception as e:
            print(f"Error during batch run: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc(file=sys.stderr)
            sys.exit(1)

    elif mode == 'serve':
        if len(sys.argv) < 4:
            print("Usage: python -m club_admin.main serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        port = sys.argv[3]
        serve(input_dir, port)

    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
