"""Tests for T14: Events (R-70, R-71, R-72)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.events import process_events
from clubadmin.data_types import EventParticipant, EventSummary


def run_tests():
    """Run all tests for T14."""
    errors = []

    # Test 1: Basic event processing with capacity limit
    try:
        events = [
            {"event_id": "E01", "name": "Summer Party", "date": "2026-06-15",
             "capacity": 2, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00",
             "cancelled_at": ""},
            {"reg_id": "R03", "event_id": "E01", "member_id": "M0003",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-03T10:00:00",
             "cancelled_at": ""},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith",
             "birth_date": "1990-05-15", "status": "regular", "email": "", "iban": ""},
            {"member_id": "M0003", "first_name": "Bob", "last_name": "Jones",
             "birth_date": "2010-01-01", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        assert len(participants) == 3
        # R03 should be on waitlist since capacity=2
        r03 = [p for p in participants if p.reg_id == "R03"][0]
        assert r03.status == "waitlist", f"Expected waitlist, got {r03.status}"
        assert r03.fee == 0.0

        assert len(summaries) == 1
        s = summaries[0]
        assert s.event_id == "E01"
        assert s.places_taken == 2
        assert s.waitlist == 1
        assert s.income_members == 60.0  # 2 * 30
        assert s.income_guests == 0.0

    except Exception as e:
        errors.append(f"Test 1: {e}")

    # Test 2: Cancellation frees a place from waitlist
    # R01 gets place, R02 on waitlist, R01 cancelled -> R02 gets place
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 1, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            # R01: gets place (first registration)
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
            # R02: on waitlist
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00",
             "cancelled_at": ""},
            # R01 cancelled (second entry for same reg_id, processed as cancellation)
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": "2026-06-05T10:00:00"},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith",
             "birth_date": "1990-05-15", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        # R02 should get the place after R01 cancels
        r02 = [p for p in participants if p.reg_id == "R02"][0]
        assert r02.status == "place", f"Expected place, got {r02.status}"
        # R01 should be cancelled
        r01s = [p for p in participants if p.reg_id == "R01"]
        assert len(r01s) == 2  # Two entries for R01
        r01_cancelled = [p for p in r01s if p.status == "cancelled"][0]
        assert r01_cancelled.status == "cancelled"

    except Exception as e:
        errors.append(f"Test 2: {e}")

    # Test 3: Guest fee
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 5, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "",
             "guest_name": "Guest Name", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
        ]
        members = []
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        r01 = participants[0]
        assert r01.status == "place"
        assert r01.fee == 20.0, f"Expected 20.0, got {r01.fee}"
        assert summaries[0].income_guests == 20.0

    except Exception as e:
        errors.append(f"Test 3: {e}")

    # Test 4: Child under 12 pays 0
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 5, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
        ]
        members = [
            {"member_id": "M0001", "first_name": "Child", "last_name": "Person",
             "birth_date": "2018-01-01", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        r01 = participants[0]
        assert r01.status == "place"
        assert r01.fee == 0.0, f"Expected 0.0, got {r01.fee}"

    except Exception as e:
        errors.append(f"Test 4: {e}")

    # Test 5: Event date > today is not charged
    try:
        events = [
            {"event_id": "E01", "name": "Future Party", "date": "2027-06-15",
             "capacity": 5, "fee_member": 30, "fee_guest": 20, "deadline": "2027-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        r01 = participants[0]
        assert r01.status == "place"
        assert r01.fee == 0.0, f"Expected 0.0 for future event, got {r01.fee}"
        assert summaries[0].income_members == 0.0

    except Exception as e:
        errors.append(f"Test 5: {e}")

    # Test 6: Honorary member pays fee_member
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 5, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
        ]
        members = [
            {"member_id": "M0001", "first_name": "Honorary", "last_name": "Person",
             "birth_date": "1950-01-01", "status": "honorary", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        r01 = participants[0]
        assert r01.status == "place"
        assert r01.fee == 30.0, f"Expected 30.0 for honorary, got {r01.fee}"

    except Exception as e:
        errors.append(f"Test 6: {e}")

    # Test 7: cancelled_late status
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 5, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": "2026-06-12T10:00:00"},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        r01 = participants[0]
        assert r01.status == "cancelled_late", f"Expected cancelled_late, got {r01.status}"
        assert r01.fee == 30.0, f"Expected 30.0 for cancelled_late, got {r01.fee}"

    except Exception as e:
        errors.append(f"Test 7: {e}")

    # Test 8: Sorting of participants by event_id
    try:
        events = [
            {"event_id": "E02", "name": "Event 2", "date": "2026-06-15",
             "capacity": 10, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
            {"event_id": "E01", "name": "Event 1", "date": "2026-06-15",
             "capacity": 10, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R02", "event_id": "E02", "member_id": "M0002",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00",
             "cancelled_at": ""},
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith",
             "birth_date": "1990-05-15", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        # E01 should come before E02 in output
        assert participants[0].event_id == "E01"
        assert participants[1].event_id == "E02"

    except Exception as e:
        errors.append(f"Test 8: {e}")

    # Test 9: Waitlist cancellation removes from waitlist
    try:
        events = [
            {"event_id": "E01", "name": "Party", "date": "2026-06-15",
             "capacity": 1, "fee_member": 30, "fee_guest": 20, "deadline": "2026-06-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00",
             "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00",
             "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002",
             "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00",
             "cancelled_at": "2026-06-05T10:00:00"},
        ]
        members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1980-01-01", "status": "regular", "email": "", "iban": ""},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith",
             "birth_date": "1990-05-15", "status": "regular", "email": "", "iban": ""},
        ]
        config = {"year": 2026, "today": "2026-07-01"}
        today = "2026-07-01"

        participants, summaries, event_items = process_events(events, registrations, members, config, today)

        # R02 should be cancelled (was on waitlist, then cancelled)
        r02 = [p for p in participants if p.reg_id == "R02"][0]
        assert r02.status == "cancelled", f"Expected cancelled, got {r02.status}"

    except Exception as e:
        errors.append(f"Test 9: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All T14 tests passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
