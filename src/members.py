"""Member changes application module (T02).

Implements R-10 (applying changes), R-11 (normalised names).
Produces F-01 (members_current.csv) and F-03 (rejected_changes.csv).
"""
import os
import csv
from typing import List, Tuple

from src.data_types import Member, MemberChange, RejectedChange, AuditLine


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space.

    Args:
        name: The name string to normalize.

    Returns:
        The normalized name string.
    """
    raise NotImplementedError


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance (integer).
    """
    raise NotImplementedError


def apply_changes(
    members: List[Member],
    changes: List[MemberChange],
    today: str,
) -> Tuple[List[Member], List[RejectedChange], List[AuditLine]]:
    """Apply member changes and produce outputs (R-10).

    Changes with date <= today are applied in order of date, then change_id.
    For field=status, the change takes effect from the change date.
    For other fields, only the final value counts.
    field=left sets the leaving date.
    Unknown members and unknown fields produce rejected changes.

    Args:
        members: List of original members.
        changes: List of member changes to apply.
        today: Today's date string (YYYY-MM-DD).

    Returns:
        Tuple of (updated members, rejected changes, audit lines).
    """
    raise NotImplementedError


def write_members_current(members: List[Member], output_dir: str) -> None:
    """Write F-01 members_current.csv.

    Args:
        members: List of updated members.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError


def write_rejected_changes(rejected: List[RejectedChange], output_dir: str) -> None:
    """Write F-03 rejected_changes.csv.

    Args:
        rejected: List of rejected changes.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
