#!/usr/bin/env python3
"""Tests for T11: Events: registration processing, capacity, waiting list, and fees.

Tests R-70, R-71, R-72, F-60, F-61.
"""

import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.events import (
    process_events,
    write_event_participants,
    write_events_summary,
    _compute_fee,
    _round2,
)
from club_admin.datatypes import EventParticipant, EventSummary
import pandas as pd


def test_round2_basic():
    """Test basic rounding."""
    assert _round2(1.005) == 1.01
    assert _round2(1.004) == 1.0
    assert _round2(0.0) == 0.0
    assert _round2(100.0) == 100.0
    assert _round2(35.505) == 35.51


def test_compute_fee_member_regular():
    """Test member fee computation."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "1990-01-01", "status": "regular"},
    ])
    # Adult member
    fee = _compute_fee("M0001", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 20.0


def test_compute_fee_member_honorary():
    """Test honorary member pays fee_member."""
    members_df = pd.DataFrame([
        {"member_id": "M0002", "birth_date": "1950-01-01", "status": "honorary"},
    ])
    fee = _compute_fee("M0002", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 20.0


def test_compute_fee_child_under_12():
    """Test child under 12 pays 0."""
    members_df = pd.DataFrame([
        {"member_id": "M0003", "birth_date": "2020-01-01", "status": "regular"},
    ])
    # Born 2020-01-01, event 2026-05-01 -> age ~6.3 years
    fee = _compute_fee("M0003", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 0.0


def test_compute_fee_guest():
    """Test guest fee computation."""
    members_df = pd.DataFrame()
    # Guest with no birth_date
    fee = _compute_fee("", "John Guest", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 50.0


def test_compute_fee_guest_child():
    """Test child guest pays 0."""
    members_df = pd.DataFrame()
    # Guest born 2020-01-01, event 2026-05-01 -> age ~6.3 years
    fee = _compute_fee("", "John Guest", "2020-01-01", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 0.0


def test_compute_fee_no_member():
    """Test unknown member returns 0."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "1990-01-01", "status": "regular"},
    ])
    fee = _compute_fee("M9999", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 0.0


def test_process_events_basic():
    """Test basic event processing."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
        {"reg_id": "R003", "event_id": "E01", "member_id": "", "guest_name": "Guest1",
         "guest_birth_date": "", "registered_at": "2026-04-03T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "1990-01-01", "street": "2 Main St", "zip": "12345",
         "city": "City", "email": "bob@test.ch", "iban": "CH456", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert len(participants) == 3
    assert len(summaries) == 1

    # Check first two get places (capacity=2)
    statuses = {p.reg_id: p.status for p in participants}
    assert statuses["R001"] == "place"
    assert statuses["R002"] == "place"
    # Third goes to waitlist
    assert statuses["R003"] == "waitlist"

    # Check summary
    summary = summaries[0]
    assert summary.places_taken == 2
    assert summary.waitlist == 1


def test_process_events_cancellation():
    """Test cancellation handling."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
        {"reg_id": "R002", "event_id": "E01", "member_id": "", "guest_name": "Guest1",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
        {"reg_id": "R003", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-03T10:00:00",
         "cancelled_at": "2026-04-20T10:00:00"},  # Cancel before deadline
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Charlie", "last_name": "Brown",
         "birth_date": "1990-01-01", "street": "3 Main St", "zip": "12345",
         "city": "City", "email": "charlie@test.ch", "iban": "CH789", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    # R001 and R002 get places (capacity=2), R003 goes to waitlist
    # R003 cancels before deadline -> cancelled, no place to free (waitlist removal)
    statuses = {p.reg_id: p.status for p in participants}
    assert statuses["R001"] == "place"
    assert statuses["R002"] == "place"
    assert statuses["R003"] == "cancelled"


def test_process_events_cancelled_late():
    """Test late cancellation."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00",
         "cancelled_at": "2026-04-28T10:00:00"},  # Cancel after deadline
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    statuses = {p.reg_id: p.status for p in participants}
    assert statuses["R001"] == "cancelled_late"


def test_process_events_event_in_future():
    """Test that future events are not charged."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Future Event", "date": "2027-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2027-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    # Event date 2027-05-01 > today 2026-11-19, so not charged
    for p in participants:
        assert p.fee == 0.0


def test_process_events_empty_data():
    """Test with no events."""
    data = {
        "events": pd.DataFrame(),
        "registrations": pd.DataFrame(),
        "members_current": pd.DataFrame(),
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)
    assert participants == []
    assert summaries == []


def test_process_events_sorting():
    """Test that output is sorted by event_id, registered_at, reg_id."""
    events_df = pd.DataFrame([
        {"event_id": "E02", "name": "Event B", "date": "2026-05-01",
         "capacity": 5, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
        {"event_id": "E01", "name": "Event A", "date": "2026-05-01",
         "capacity": 5, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R002", "event_id": "E02", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "1990-01-01", "street": "2 Main St", "zip": "12345",
         "city": "City", "email": "bob@test.ch", "iban": "CH456", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    # Summaries should be sorted by event_id
    assert summaries[0].event_id == "E01"
    assert summaries[1].event_id == "E02"


def test_process_events_waitlist_promotion():
    """Test that cancellation promotes from waitlist."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00",
         "cancelled_at": "2026-04-20T10:00:00"},  # R001 cancels before deadline
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
        {"reg_id": "R003", "event_id": "E01", "member_id": "M003", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-03T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "1990-01-01", "street": "2 Main St", "zip": "12345",
         "city": "City", "email": "bob@test.ch", "iban": "CH456", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M003", "first_name": "Charlie", "last_name": "Davis",
         "birth_date": "1990-01-01", "street": "3 Main St", "zip": "12345",
         "city": "City", "email": "charlie@test.ch", "iban": "CH789", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    # R001 and R002 have places (capacity=2), R003 on waitlist
    # R001 cancels -> place freed -> R003 promoted from waitlist to place
    statuses = {p.reg_id: p.status for p in participants}
    assert statuses["R001"] == "cancelled"
    assert statuses["R002"] == "place"
    assert statuses["R003"] == "place"


def test_compute_fee_nan_member_id():
    """Test that NaN member_id is treated as guest."""
    members_df = pd.DataFrame()
    import math
    # NaN float
    fee = _compute_fee(float("nan"), "Guest Name", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 50.0


def test_process_events_same_time_reg_before_cancel():
    """Test that registrations before cancellations at same time.
    
    When a registration and cancellation happen at the same time for the same reg_id,
    the registration is processed first (per R-70), placing the person,
    then the cancellation removes them.
    """
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test", "date": "2026-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
        # R002 cancels at same time as registering
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00",
         "cancelled_at": "2026-04-02T10:00:00"},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "1990-01-01", "street": "2 Main St", "zip": "12345",
         "city": "City", "email": "bob@test.ch", "iban": "CH456", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    # R001 has the only place. R002: register first (same time) -> waitlist,
    # then cancel at same time -> removed from waitlist
    statuses = {p.reg_id: p.status for p in participants}
    assert statuses["R001"] == "place"
    assert statuses["R002"] == "cancelled"


if __name__ == "__main__":
    tests = [
        test_round2_basic,
        test_compute_fee_member_regular,
        test_compute_fee_member_honorary,
        test_compute_fee_child_under_12,
        test_compute_fee_guest,
        test_compute_fee_guest_child,
        test_compute_fee_no_member,
        test_process_events_basic,
        test_process_events_cancellation,
        test_process_events_cancelled_late,
        test_process_events_event_in_future,
        test_process_events_empty_data,
        test_process_events_sorting,
        test_process_events_waitlist_promotion,
        test_compute_fee_nan_member_id,
        test_process_events_same_time_reg_before_cancel,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
