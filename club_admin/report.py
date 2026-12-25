"""Module T12: Reports.

Implements:
- create_report: Section 11, F-70
"""
from __future__ import annotations

from club_admin.models import Allocation, Fee, JournalEntry, Member, OpenItem


def create_report(
    config: dict,
    members: list[Member],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    journal: list[JournalEntry],
) -> dict:
    """Create report.json."""
    raise NotImplementedError("T12")
