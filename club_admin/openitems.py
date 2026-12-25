"""Module T07: Open items and credit management.

Implements:
- compute_open_items: Section 5, R-30, R-47
"""
from __future__ import annotations

from club_admin.models import Credit, Event, EventParticipant, Fee, OpenItem, OpenItemPrev


def compute_open_items(
    fees: list[Fee],
    open_items_prev: list[OpenItemPrev],
    credits_prev: list,
    events: list[Event],
    participants: list[EventParticipant],
    year: int,
) -> tuple[list[OpenItem], list[Credit]]:
    """Create open items and apply previous credits."""
    raise NotImplementedError("T07")
