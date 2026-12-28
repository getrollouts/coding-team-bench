"""Audit log module (T04).

Implements R-13: Create audit log.
Produces F-04 (audit.csv).
"""
import os
import csv
from typing import List

from src.data_types import AuditLine


def write_audit(audit_lines: List[AuditLine], output_dir: str) -> None:
    """Write F-04 audit.csv.

    Args:
        audit_lines: List of audit lines in order of processing,
            followed by deletions.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
