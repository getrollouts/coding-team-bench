#!/usr/bin/env python3
"""T11: Events: registration processing, capacity, waiting list, and fees.

Implements:
- R-70: Places
- R-71: Price
- R-72: Charging
- F-60: event_participants.csv
- F-61: events_summary.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import EventParticipant, EventSummary
from club_admin.io import write_csv_file


def process_events(data: dict) -> tuple[list[EventParticipant], list[EventSummary]]:
    """Process events per R-70 to R-72.

    Args:
        data: Pipeline data dict.

    Returns:
        Tuple of (EventParticipant list, EventSummary list).
    """
    raise NotImplementedError


def write_event_participants(data: dict) -> None:
    """Write event_participants.csv (F-60).

    Args:
        data: Pipeline data dict with 'event_participants' list.
    """
    participants = data.get('event_participants', [])
    if not participants:
        df = pd.DataFrame(columns=['event_id', 'reg_id', 'member_id', 'guest_name',
                                   'status', 'fee'])
    else:
        df = pd.DataFrame([
            {'event_id': p.event_id, 'reg_id': p.reg_id, 'member_id': p.member_id,
             'guest_name': p.guest_name, 'status': p.status, 'fee': p.fee}
            for p in participants
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'event_participants.csv', df)


def write_events_summary(data: dict) -> None:
    """Write events_summary.csv (F-61).

    Args:
        data: Pipeline data dict with 'events_summary' list.
    """
    summaries = data.get('events_summary', [])
    if not summaries:
        df = pd.DataFrame(columns=['event_id', 'name', 'date', 'capacity',
                                   'places_taken', 'waitlist', 'income_members',
                                   'income_guests'])
    else:
        df = pd.DataFrame([
            {'event_id': s.event_id, 'name': s.name, 'date': s.date,
             'capacity': s.capacity, 'places_taken': s.places_taken,
             'waitlist': s.waitlist, 'income_members': s.income_members,
             'income_guests': s.income_guests}
            for s in summaries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'events_summary.csv', df)
