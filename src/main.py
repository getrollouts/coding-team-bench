"""Main entry point for the club administration system.

Usage:
    bash run.sh <input_dir> <output_dir>
    bash run.sh serve <input_dir> <port>

Reads all inputs, processes them in order (members, fees), and writes outputs.
"""
import sys
import os
import json
import csv
import io
from typing import List, Dict, Any

from src.input import read_config, read_members, read_member_changes, read_discounts
from src.members import apply_changes, write_members_current, write_rejected_changes
from src.duplicates import detect_duplicates, write_duplicates
from src.audit import write_audit
from src.fees import compute_fees, write_fees
from src.data_types import Config, Member, MemberChange, FeeRecord, RejectedChange, AuditLine, DuplicatePair


def write_csv_file(path: str, headers: List[str], rows: List[List[str]]) -> None:
    """Write a CSV file with headers.

    Args:
        path: Output file path.
        headers: Column headers.
        rows: List of row lists (all strings).
    """
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)


def run_batch(input_dir: str, output_dir: str) -> None:
    """Run the full batch processing pipeline.

    Each step is wrapped in its own try/except so that a NotImplementedError
    or failure in one step only leaves its own outputs out, while all other
    outputs are still written.

    Args:
        input_dir: Path to input directory.
        output_dir: Path to output directory.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Read inputs
    config = read_config(input_dir)
    members = read_members(input_dir)
    changes = read_member_changes(input_dir)
    discounts = read_discounts(input_dir)

    # Initialize output variables with defaults
    updated_members: List[Member] = []
    rejected: List[RejectedChange] = []
    audit_lines: List[AuditLine] = []
    duplicates: List[DuplicatePair] = []
    final_fees: List[FeeRecord] = []

    # Step 1: Apply member changes (T02) -> F-01, F-03
    try:
        updated_members, rejected, audit_lines = apply_changes(members, changes, config.today)
        write_members_current(updated_members, output_dir)
        write_rejected_changes(rejected, output_dir)
    except NotImplementedError:
        print("WARNING: members module not yet implemented (NotImplementedError)", file=sys.stderr)
    except Exception as e:
        print(f"ERROR in members step: {e}", file=sys.stderr)

    # Step 2: Detect duplicates (T03) -> F-02
    try:
        duplicates = detect_duplicates(updated_members)
        write_duplicates(duplicates, output_dir)
    except (NameError, NotImplementedError):
        print("WARNING: duplicates module not yet implemented", file=sys.stderr)
    except Exception as e:
        print(f"ERROR in duplicates step: {e}", file=sys.stderr)

    # Step 3: Audit log (T04) -> F-04
    try:
        write_audit(audit_lines, output_dir)
    except (NameError, NotImplementedError):
        print("WARNING: audit module not yet implemented", file=sys.stderr)
    except Exception as e:
        print(f"ERROR in audit step: {e}", file=sys.stderr)

    # Step 4: Compute fees (T05, T06) -> F-10
    try:
        final_fees = compute_fees(updated_members, config, discounts)
        write_fees(final_fees, output_dir)
    except (NameError, NotImplementedError):
        print("WARNING: fees module not yet implemented", file=sys.stderr)
    except Exception as e:
        print(f"ERROR in fees step: {e}", file=sys.stderr)


def main():
    """Main entry point.

    Expected argv layout (when called from run.sh):
      [script, input_dir, output_dir]
    For serve mode:
      [script, 'serve', input_dir, port]
    """
    if len(sys.argv) < 3:
        print("Usage: python src/main.py <input_dir> <output_dir>", file=sys.stderr)
        print("       python src/main.py serve <input_dir> <port>", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "serve":
        if len(sys.argv) < 4:
            print("Error: port required for serve mode", file=sys.stderr)
            sys.exit(1)
        # Serve mode not implemented yet for small version
        print("Serve mode not available in small version", file=sys.stderr)
        sys.exit(1)
    else:
        input_dir = sys.argv[1]
        output_dir = sys.argv[2]
        run_batch(input_dir, output_dir)


if __name__ == "__main__":
    main()
