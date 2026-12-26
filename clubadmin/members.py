"""Member changes, current member list, duplicate detection, and audit log.

Implements T02, T03, T04:
- T02: Apply member changes, produce members_current.csv, rejected_changes.csv
- T03: Detect duplicates, produce duplicates.csv
- T04: Produce audit.csv
"""

from typing import List, Dict, Any, Optional


def apply_member_changes(members: List[Dict[str, str]], changes: List[Dict[str, str]],
                         today: str) -> tuple:
    """Apply member changes and produce the current member list.

    R-10: Apply changes in order of date, then change_id.
    R-13: Create audit lines for applied changes.
    R-91: Anonymize deleted members.

    Args:
        members: List of member dictionaries from members.csv.
        changes: List of change dictionaries from member_changes.csv.
        today: Today's date string (YYYY-MM-DD).

    Returns:
        A tuple of (members_current, rejected_changes, audit_entries):
        - members_current: List of member dicts as of today
        - rejected_changes: List of rejected change dicts
        - audit_entries: List of audit entry dicts
    """
    raise NotImplementedError


def detect_duplicates(members: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Detect probable duplicate members.

    R-12: Two members are duplicates if same email (case-insensitive)
    or same birth date with Levenshtein distance <= 2 between normalized names.

    Args:
        members: List of member dictionaries.

    Returns:
        List of duplicate pair dicts with member_id_a, member_id_b, reason.
    """
    raise NotImplementedError


def normalize_name(text: str) -> str:
    """Normalize a name for comparison.

    R-11: Lower case, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space.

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


def get_fee_class(status: str, birth_date: str, date: str) -> str:
    """Determine the fee class for a member on a given day.

    R-20: honorary > youth (<18) > student > pensioner (or >=65) > adult.

    Args:
        status: Member status.
        birth_date: Member birth date.
        date: The date to check.

    Returns:
        The fee class string.
    """
    raise NotImplementedError
