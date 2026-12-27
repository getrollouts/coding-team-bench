"""Member management module (T02, T03, T04)."""
from typing import List, Dict, Any

from clubadmin.data_types import Member, MemberChange, RejectedChange, Duplicate, AuditEntry


def apply_member_changes(
    members: List[Member],
    changes: List[MemberChange],
    today: str,
) -> tuple:
    """Apply member changes and return (current_members, rejected_changes, audit_entries).

    Args:
        members: The original member list.
        changes: The list of changes to apply.
        today: The reference date.

    Returns:
        A tuple of (members_current, rejected_changes, audit_entries).
    """
    raise NotImplementedError


def detect_duplicates(
    members: List[Member],
) -> List[Duplicate]:
    """Detect probable duplicate members.

    Args:
        members: The current member list.

    Returns:
        A list of Duplicate objects.
    """
    raise NotImplementedError


def normalize_name(text: str) -> str:
    """Normalize a name for comparison (R-11).

    Args:
        text: The text to normalize.

    Returns:
        The normalized text.
    """
    raise NotImplementedError


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance.
    """
    raise NotImplementedError


def generate_audit_entries(
    applied_changes: List[Dict[str, str]],
    deletions: List[Dict[str, str]],
) -> List[AuditEntry]:
    """Generate audit log entries from applied changes and deletions.

    Args:
        applied_changes: List of applied change records.
        deletions: List of deletion records.

    Returns:
        A list of AuditEntry objects.
    """
    raise NotImplementedError
