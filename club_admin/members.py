"""Module T02/T03: Member changes and duplicate detection.

Implements:
- apply_member_changes: Section 3, R-10, R-13
- detect_duplicates: R-11, R-12
"""
from __future__ import annotations

from club_admin.models import (
    AuditEntry,
    Duplicate,
    Member,
    MemberChange,
    RejectedChange,
)


def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Apply member changes and produce current member list."""
    raise NotImplementedError("T02")


def detect_duplicates(members: list[Member]) -> list[Duplicate]:
    """Detect duplicate members."""
    raise NotImplementedError("T03")
