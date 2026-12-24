"""Audit log writing (T02)."""
from __future__ import annotations
import os
import csv


def write_audit(audit_lines: list[dict], output_dir: str) -> None:
    """Write audit.csv (F-04)."""
    filepath = os.path.join(output_dir, "audit.csv")
    os.makedirs(output_dir, exist_ok=True)
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "change_id", "member_id", "field", "old_value", "new_value"], lineterminator="\n")
        writer.writeheader()
        for line in audit_lines:
            writer.writerow(line)
