"""Main flow for the club administration program.

No ticket owns this file. It orchestrates all modules and writes outputs.
"""
import os
import sys
import json
import csv
import tempfile
from decimal import Decimal, ROUND_HALF_UP

from clubadmin.io import (
    read_config, read_members, read_changes, read_discounts,
    write_csv_file, write_json_file, format_amount, round_amount
)
from clubadmin import MEMBER_COLUMNS


def run_batch(input_dir, output_dir):
    """Run the full batch processing.

    Args:
        input_dir: Path to input directory
        output_dir: Path to output directory
    """
    os.makedirs(output_dir, exist_ok=True)

    # Read inputs
    config = read_config(os.path.join(input_dir, "config.json"))
    members = read_members(os.path.join(input_dir, "members.csv"))
    changes = read_changes(os.path.join(input_dir, "member_changes.csv"))
    discounts = read_discounts(os.path.join(input_dir, "discounts.csv"))

    today = config.get("today", "")
    year = config.get("year", 2026)

    # Data structures
    members_current = []
    rejected_changes = []
    applied_changes = []
    deletions = []
    duplicates = []
    fees = []

    try:
        # Step 1: Apply member changes (T02)
        from clubadmin.changes import apply_changes
        updated_members, rejected_changes, applied_changes = apply_changes(members, changes, config)
    except NotImplementedError:
        print("WARNING: changes module not implemented yet", file=sys.stderr)
        updated_members = members
        rejected_changes = []
        applied_changes = []
    except Exception as e:
        print(f"WARNING: changes failed: {e}", file=sys.stderr)
        updated_members = members
        rejected_changes = []
        applied_changes = []

    # Step 2: Generate members_current (T03)
    try:
        from clubadmin.members import generate_members_current
        # deleted_members: only members explicitly deleted via privacy requests (R-91)
        # In the small version (sections 1-4), privacy requests are not implemented,
        # so deleted_members is always empty.
        deleted_member_ids = []
        members_current = generate_members_current(updated_members, deleted_member_ids)
        write_csv_file(
            os.path.join(output_dir, "members_current.csv"),
            members_current,
            MEMBER_COLUMNS
        )
    except NotImplementedError:
        print("WARNING: members module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: members failed: {e}", file=sys.stderr)

    # Step 3: Find duplicates (T04)
    try:
        from clubadmin.duplicates import find_duplicates
        duplicates = find_duplicates(members_current)
        write_csv_file(
            os.path.join(output_dir, "duplicates.csv"),
            duplicates,
            ["member_id_a", "member_id_b", "reason"]
        )
    except NotImplementedError:
        print("WARNING: duplicates module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: duplicates failed: {e}", file=sys.stderr)

    # Step 4: Write rejected changes (T02 output)
    try:
        rejected_rows = []
        for rc in rejected_changes:
            rejected_rows.append({
                "change_id": rc.get("change_id", ""),
                "member_id": rc.get("member_id", ""),
                "field": rc.get("field", ""),
                "reason": rc.get("reason", "")
            })
        write_csv_file(
            os.path.join(output_dir, "rejected_changes.csv"),
            rejected_rows,
            ["change_id", "member_id", "field", "reason"]
        )
    except Exception as e:
        print(f"WARNING: rejected_changes write failed: {e}", file=sys.stderr)

    # Step 5: Generate audit log (T05)
    try:
        from clubadmin.audit import generate_audit
        audit_rows = generate_audit(applied_changes, deletions)
        write_csv_file(
            os.path.join(output_dir, "audit.csv"),
            audit_rows,
            ["date", "change_id", "member_id", "field", "old_value", "new_value"]
        )
    except NotImplementedError:
        print("WARNING: audit module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: audit failed: {e}", file=sys.stderr)

    # Step 6: Compute fees (T06)
    # Use original members for status, but update left dates from members_current
    try:
        from clubadmin.fees import compute_fees
        # Create a copy of original members with updated left dates from members_current
        members_for_fees = []
        members_current_lookup = {m["member_id"]: m for m in members_current}
        for m in members:
            m_copy = dict(m)
            if m["member_id"] in members_current_lookup:
                current = members_current_lookup[m["member_id"]]
                if current.get("left", ""):
                    m_copy["left"] = current["left"]
            members_for_fees.append(m_copy)
        
        fees = compute_fees(members_for_fees, config, discounts)
        write_csv_file(
            os.path.join(output_dir, "fees.csv"),
            fees,
            ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
             "discount", "family_reduction", "fee"]
        )
    except NotImplementedError:
        print("WARNING: fees module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: fees failed: {e}", file=sys.stderr)


def main():
    """Entry point."""
    args = sys.argv[1:]

    if len(args) < 2:
        print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
        print("       python -m clubadmin.main serve <input_dir> <port>", file=sys.stderr)
        sys.exit(1)

    command = args[0]

    if command == "serve":
        # Not implemented in small version
        print("Serve mode not implemented in small version", file=sys.stderr)
        sys.exit(1)
    else:
        input_dir = args[0]
        output_dir = args[1]
        run_batch(input_dir, output_dir)


if __name__ == "__main__":
    main()
