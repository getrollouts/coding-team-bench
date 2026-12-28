"""
Audit log module (T04).

Implements R-13: Create audit log.
Produces F-04 (audit.csv).
"""
import os
import csv
from typing import List

from src.data_types import AuditLine


def write_audit(audit_lines: List[AuditLine], output_dir: str) -> None:
    """Write F-04 audit.csv.

    Every applied change produces one audit line with date, change_id,
    member_id, field, old_value, new_value. In the order changes were
    applied, followed by deletions (R-91): one line each with
    date=request date, change_id=request_id, field='*', old_value empty,
    new_value='deleted'.

    Args:
        audit_lines: List of audit lines in order of processing,
            followed by deletions.
        output_dir: Path to the output directory.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "audit.csv")
    headers = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        # Sort audit lines by date, then change_id (numeric if possible)
        def sort_key(line):
            try:
                cid = int(line.change_id)
            except ValueError:
                cid = float('inf')
            return (line.date, cid, line.member_id, line.field)
        sorted_lines = sorted(audit_lines, key=sort_key)
        for line in sorted_lines:
            writer.writerow([
                line.date,
                line.change_id,
                line.member_id,
                line.field,
                line.old_value,
                line.new_value,
            ])
