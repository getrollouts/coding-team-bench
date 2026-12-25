"""Module T06: Event management.

Implements:
- process_events: Section 10, R-70, R-71, R-72
"""
from __future__ import annotations

from club_admin.models import Event, EventParticipant, EventSummary, Registration


def process_events(
    events: list[Event],
    registrations: list[Registration],
    today: str,
) -> tuple[list[EventParticipant], list[EventSummary]]:
    """Process event registrations."""
    raise NotImplementedError("T06")
