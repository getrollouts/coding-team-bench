#!/usr/bin/env python3
"""Tests for C15: R-71 Handle passive members in event pricing.

Tests that passive members are treated as regular paying members
(they pay fee_member if 12+, same as regular members).
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.events import (
    process_events,
    write_event_participants,
    write_events_summary,
    _compute_fee,
    _round2,
    create_event_open_items,
)
from club_admin.datatypes import EventParticipant, EventSummary
import pandas as pd


def test_compute_fee_passive_over_12():
    """Test passive member over 12 pays fee_member."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "1990-01-01", "status": "passive"},
    ])
    fee = _compute_fee("M0001", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 20.0


def test_compute_fee_passive_under_12():
    """Test passive child under 12 pays 0 (same as regular)."""
    members_df = pd.DataFrame([
        {"member_id": "M0002", "birth_date": "2020-01-01", "status": "passive"},
    ])
    fee = _compute_fee("M0002", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 0.0


def test_compute_fee_passive_vs_regular():
    """Test passive member pays same as regular member."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "1990-01-01", "status": "passive"},
        {"member_id": "M0002", "birth_date": "1990-01-01", "status": "regular"},
    ])
    fee_passive = _compute_fee("M0001", "", "", "2026-05-01", 20.0, 50.0, members_df)
    fee_regular = _compute_fee("M0002", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee_passive == fee_regular == 20.0


def test_compute_fee_passive_vs_honorary():
    """Test passive member pays same as honorary for over-12."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "1990-01-01", "status": "passive"},
        {"member_id": "M0002", "birth_date": "1990-01-01", "status": "honorary"},
    ])
    fee_passive = _compute_fee("M0001", "", "", "2026-05-01", 20.0, 50.0, members_df)
    fee_honorary = _compute_fee("M0002", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee_passive == fee_honorary == 20.0


def test_compute_fee_regular_child_under_12():
    """Test regular child under 12 still pays 0."""
    members_df = pd.DataFrame([
        {"member_id": "M0001", "birth_date": "2020-01-01", "status": "regular"},
    ])
    fee = _compute_fee("M0001", "", "", "2026-05-01", 20.0, 50.0, members_df)
    assert fee == 0.0


def test_process_events_passive_member():
    """Test that passive members are charged correctly."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert len(participants) == 1
    assert participants[0].status == "place"
    assert participants[0].fee == 20.0
    assert len(summaries) == 1
    assert summaries[0].income_members == 20.0


def test_process_events_passive_child_under_12():
    """Test passive child under 12 pays 0."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "2020-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert len(participants) == 1
    assert participants[0].status == "place"
    assert participants[0].fee == 0.0  # under 12 pays 0
    assert len(summaries) == 1
    assert summaries[0].income_members == 0.0


def test_process_events_passive_cancelled_late():
    """Test passive member with late cancellation still pays."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00",
         "cancelled_at": "2026-04-28T10:00:00"},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert participants[0].status == "cancelled_late"
    assert participants[0].fee == 20.0


def test_process_events_passive_future_event():
    """Test passive member with future event is not charged."""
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
         "status": "passive", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert participants[0].fee == 0.0


def test_process_events_mixed_passive_regular():
    """Test mixed passive and regular members in same event."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 2, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "2020-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "2020-01-01", "street": "2 Main St", "zip": "12345",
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

    fees = {p.reg_id: p.fee for p in participants}
    assert fees["R001"] == 0.0  # passive child under 12 pays 0
    assert fees["R002"] == 0.0  # regular child under 12 pays 0
    assert summaries[0].income_members == 0.0


def test_process_events_passive_waitlist():
    """Test passive member on waitlist is not charged."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00", "cancelled_at": ""},
        {"reg_id": "R002", "event_id": "E01", "member_id": "M002", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-02T10:00:00", "cancelled_at": ""},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
        {"member_id": "M002", "first_name": "Bob", "last_name": "Jones",
         "birth_date": "1990-01-01", "street": "2 Main St", "zip": "12345",
         "city": "City", "email": "bob@test.ch", "iban": "CH456", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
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
    assert statuses["R001"] == "place"
    assert statuses["R002"] == "waitlist"
    fees = {p.reg_id: p.fee for p in participants}
    assert fees["R001"] == 20.0
    assert fees["R002"] == 0.0


def test_process_events_passive_cancelled():
    """Test passive member with early cancellation is not charged."""
    events_df = pd.DataFrame([
        {"event_id": "E01", "name": "Test Event", "date": "2026-05-01",
         "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
    ])
    registrations_df = pd.DataFrame([
        {"reg_id": "R001", "event_id": "E01", "member_id": "M001", "guest_name": "",
         "guest_birth_date": "", "registered_at": "2026-04-01T10:00:00",
         "cancelled_at": "2026-04-20T10:00:00"},
    ])
    members_df = pd.DataFrame([
        {"member_id": "M001", "first_name": "Alice", "last_name": "Smith",
         "birth_date": "1990-01-01", "street": "1 Main St", "zip": "12345",
         "city": "City", "email": "alice@test.ch", "iban": "CH123", "family_id": "",
         "status": "passive", "joined": "2020-01-01", "left": ""},
    ])

    data = {
        "events": events_df,
        "registrations": registrations_df,
        "members_current": members_df,
        "config": {"today": "2026-11-19"},
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    participants, summaries = process_events(data)

    assert participants[0].status == "cancelled"
    assert participants[0].fee == 0.0


def test_create_event_open_items_passive():
    """Test that passive member event fees create open items."""
    participants = [
        EventParticipant(
            event_id="E01",
            reg_id="R001",
            member_id="M001",
            guest_name="",
            status="place",
            fee=20.0,
        ),
    ]
    data = {
        "event_participants": participants,
        "events": pd.DataFrame([
            {"event_id": "E01", "name": "Test", "date": "2026-05-01",
             "capacity": 1, "fee_member": 20.0, "fee_guest": 50.0, "deadline": "2026-04-25"},
        ]),
    }

    items = create_event_open_items(data)
    assert len(items) == 1
    assert items[0].member_id == "M001"
    assert items[0].amount_open == 20.0
    assert items[0].kind == "event"


if __name__ == "__main__":
    tests = [
        test_compute_fee_passive_over_12,
        test_compute_fee_passive_under_12,
        test_compute_fee_passive_vs_regular,
        test_compute_fee_passive_vs_honorary,
        test_compute_fee_regular_child_under_12,
        test_process_events_passive_member,
        test_process_events_passive_child_under_12,
        test_process_events_passive_cancelled_late,
        test_process_events_passive_future_event,
        test_process_events_mixed_passive_regular,
        test_process_events_passive_waitlist,
        test_process_events_passive_cancelled,
        test_create_event_open_items_passive,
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
