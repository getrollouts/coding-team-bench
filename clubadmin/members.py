"""Member change processing and current members (F-01, F-03, F-04)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import Member, MemberChange, Config, AuditEntry, RejectedChange


def apply_member_changes(
    members: List[Member],
    changes: List[MemberChange],
    config: Config,
) -> tuple:
    """Apply member changes and produce members_current, rejected_changes, audit.

    Args:
        members: List of Member objects from members.csv.
        changes: List of MemberChange objects from member_changes.csv.
        config: Program configuration.

    Returns:
        Tuple of (members_current, rejected_changes, audit_entries).
    """
    raise NotImplementedError


def write_members_current(
    members: List[Member],
    output_dir: str,
) -> None:
    """Write members_current.csv to output_dir.

    Args:
        members: List of current Member objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError


def write_rejected_changes(
    rejected: List[RejectedChange],
    output_dir: str,
) -> None:
    """Write rejected_changes.csv to output_dir.

    Args:
        rejected: List of RejectedChange objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError


def write_audit(
    audit: List[AuditEntry],
    output_dir: str,
) -> None:
    """Write audit.csv to output_dir.

    Args:
        audit: List of AuditEntry objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
