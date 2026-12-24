"""Member changes and audit log (T02) and members current + duplicates (T03)."""
from __future__ import annotations

from typing import Optional
from collections import defaultdict

from clubadmin.data_types import Member, Change


def apply_member_changes(
    members: list[Member],
    changes: list[Change],
    today: str,
) -> tuple[list[Member], list[Change], list[dict]]:
    """Apply member changes in date/change_id order.

    Returns (members_after_changes, rejected_changes, audit_lines).
    """
    raise NotImplementedError


def anonymize_member(member: Member) -> Member:
    """Anonymize a deleted member (R-91)."""
    raise NotImplementedError


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11)."""
    raise NotImplementedError


def find_duplicates(members: list[Member]) -> list[dict]:
    """Find probable duplicates (R-12).

    Returns list of dicts with member_id_a, member_id_b, reason.
    """
    raise NotImplementedError
