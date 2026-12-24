"""Member processing module (T02, T03)."""
from __future__ import annotations
from typing import Optional
from .data_types import Member, MemberChange, RejectedChange, AuditEntry, Duplicate


def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Apply member changes (R-10) and detect rejected changes (F-03).

    Args:
        members: List of members from members.csv.
        changes: List of member changes from member_changes.csv.
        today: Today's date as YYYY-MM-DD.

    Returns:
        Tuple of (updated_members, rejected_changes, audit_entries).
    """
    raise NotImplementedError


def detect_duplicates(members: list[Member]) -> list[Duplicate]:
    """Detect probable duplicate members (R-12, F-02).

    Args:
        members: List of members (after applying changes).

    Returns:
        List of duplicate pairs.
    """
    raise NotImplementedError


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, umlauts converted (ae/oe/ue/ss), accents removed,
    non-alphanumeric replaced by space, spaces collapsed.

    Args:
        name: The name to normalize.

    Returns:
        Normalized name string.
    """
    raise NotImplementedError


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        Integer Levenshtein distance.
    """
    raise NotImplementedError


def anonymize_deleted_member(member: Member) -> Member:
    """Anonymize a deleted member (R-91).

    Sets first_name to 'deleted', clears other PII fields.

    Args:
        member: The member to anonymize.

    Returns:
        Anonymized member.
    """
    raise NotImplementedError
