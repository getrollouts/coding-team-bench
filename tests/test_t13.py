"""Tests for T13: Events processing."""

import unittest
import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.events import process_events


class TestProcessEvents(unittest.TestCase):
    """Test cases for process_events."""

    def setUp(self):
        """Set up test fixtures."""
        self.members = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe", "birth_date": "1990-01-15", "street": "123 Main St", "zip": "1234", "city": "City", "email": "john@example.ch", "iban": "CH12345", "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith", "birth_date": "2015-06-20", "street": "456 Oak St", "zip": "5678", "city": "City", "email": "jane@example.ch", "iban": "CH67890", "family_id": "F002", "status": "regular", "joined": "2020-01-01", "left": ""},
            {"member_id": "M0003", "first_name": "Bob", "last_name": "Jones", "birth_date": "1950-03-10", "street": "789 Pine St", "zip": "9012", "city": "City", "email": "bob@example.ch", "iban": "CH11111", "family_id": "", "status": "honorary", "joined": "2010-01-01", "left": ""},
        ]
        self.events = [
            {"event_id": "E01", "name": "Test Event", "date": "2026-06-15", "capacity": 2, "fee_member": 50, "fee_guest": 30, "deadline": "2026-06-10"},
        ]
        self.config = {
            "year": 2026,
            "today": "2026-12-15",
            "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        }

    def test_basic_registration(self):
        """Test basic registration with place allocation."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(len(participants), 1)
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "50.00")
        self.assertEqual(summaries[0]["places_taken"], 1)
        self.assertEqual(summaries[0]["waitlist"], 0)

    def test_waitlist_allocation(self):
        """Test waitlist when capacity is full."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00", "cancelled_at": ""},
            {"reg_id": "R03", "event_id": "E01", "member_id": "M0003", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-03T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(len(participants), 3)
        # First two should have places
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[1]["status"], "place")
        # Third should be on waitlist
        self.assertEqual(participants[2]["status"], "waitlist")
        self.assertEqual(participants[2]["fee"], "0.00")  # Waitlist not charged
        self.assertEqual(summaries[0]["places_taken"], 2)
        self.assertEqual(summaries[0]["waitlist"], 1)

    def test_cancellation_frees_place(self):
        """Test that cancellation frees a place and waitlist member gets it."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": "2026-06-05T10:00:00"},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00", "cancelled_at": ""},
            {"reg_id": "R03", "event_id": "E01", "member_id": "M0003", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-03T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        # R01 cancelled, R03 should move from waitlist to place
        r01 = [p for p in participants if p["reg_id"] == "R01"][0]
        r03 = [p for p in participants if p["reg_id"] == "R03"][0]
        self.assertEqual(r01["status"], "cancelled")
        self.assertEqual(r03["status"], "place")
        # Honorary members pay fee_member, so 50.00 is correct
        self.assertEqual(r03["fee"], "50.00")

    def test_under_12_child_free(self):
        """Test that children under 12 pay 0."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "0.00")  # Child under 12

    def test_honorary_member_pays_fee_member(self):
        """Test that honorary members pay fee_member."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0003", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "50.00")  # Honorary pays fee_member

    def test_guest_registration(self):
        """Test guest registration."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "", "guest_name": "Guest Name", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "30.00")  # Guest pays fee_guest
        self.assertEqual(participants[0]["guest_name"], "Guest Name")
        self.assertEqual(participants[0]["member_id"], "")

    def test_guest_under_12_free(self):
        """Test that guest children under 12 pay 0."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "", "guest_name": "Child Guest", "guest_birth_date": "2020-01-01", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "0.00")  # Child under 12

    def test_cancelled_late(self):
        """Test late cancellation (after deadline)."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": "2026-06-12T10:00:00"},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "cancelled_late")
        self.assertEqual(participants[0]["fee"], "50.00")  # Late cancellations still pay

    def test_cancelled_on_time(self):
        """Test on-time cancellation (before deadline)."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": "2026-06-08T10:00:00"},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(participants[0]["status"], "cancelled")
        self.assertEqual(participants[0]["fee"], "0.00")  # On-time cancellation, no charge

    def test_event_not_charged_if_future(self):
        """Test that future events are not charged."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        future_config = {"year": 2026, "today": "2026-06-10", "fees": {"adult": 120}}
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, future_config)
        
        self.assertEqual(participants[0]["status"], "place")
        self.assertEqual(participants[0]["fee"], "0.00")  # Event date (2026-06-15) > today (2026-06-10)

    def test_event_fee_items(self):
        """Test that event fee items are created correctly."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        self.assertEqual(len(event_fee_items), 1)
        self.assertEqual(event_fee_items[0]["member_id"], "M0001")
        self.assertEqual(event_fee_items[0]["kind"], "event")
        self.assertEqual(event_fee_items[0]["date"], "2026-06-15")
        self.assertEqual(event_fee_items[0]["amount_original"], 50.0)
        self.assertEqual(event_fee_items[0]["event_id"], "E01")

    def test_empty_registrations(self):
        """Test with no registrations."""
        participants, summaries, event_fee_items = process_events(self.members, self.events, [], self.config)
        
        self.assertEqual(len(participants), 0)
        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0]["places_taken"], 0)
        self.assertEqual(summaries[0]["waitlist"], 0)
        self.assertEqual(len(event_fee_items), 0)

    def test_multiple_events(self):
        """Test with multiple events."""
        events = [
            {"event_id": "E01", "name": "Event 1", "date": "2026-06-15", "capacity": 2, "fee_member": 50, "fee_guest": 30, "deadline": "2026-06-10"},
            {"event_id": "E02", "name": "Event 2", "date": "2026-07-15", "capacity": 3, "fee_member": 40, "fee_guest": 25, "deadline": "2026-07-10"},
        ]
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E02", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-07-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, events, registrations, self.config)
        
        self.assertEqual(len(summaries), 2)
        self.assertEqual(summaries[0]["event_id"], "E01")
        self.assertEqual(summaries[1]["event_id"], "E02")

    def test_cancellation_of_waitlist(self):
        """Test cancellation of a waitlist registration."""
        registrations = [
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00", "cancelled_at": ""},
            {"reg_id": "R03", "event_id": "E01", "member_id": "M0003", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-03T10:00:00", "cancelled_at": "2026-06-05T10:00:00"},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        # R03 was on waitlist, now cancelled (removed from waitlist)
        r03 = [p for p in participants if p["reg_id"] == "R03"][0]
        self.assertEqual(r03["status"], "cancelled")
        self.assertEqual(summaries[0]["waitlist"], 0)

    def test_sorting_by_event_id_then_registered_at(self):
        """Test that participants are sorted by event_id, registered_at, reg_id."""
        registrations = [
            {"reg_id": "R02", "event_id": "E01", "member_id": "M0002", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-02T10:00:00", "cancelled_at": ""},
            {"reg_id": "R01", "event_id": "E01", "member_id": "M0001", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
            {"reg_id": "R03", "event_id": "E01", "member_id": "M0003", "guest_name": "", "guest_birth_date": "", "registered_at": "2026-06-01T10:00:00", "cancelled_at": ""},
        ]
        participants, summaries, event_fee_items = process_events(self.members, self.events, registrations, self.config)
        
        # Should be sorted by registered_at, then reg_id
        self.assertEqual(participants[0]["reg_id"], "R01")  # 2026-06-01, R01
        self.assertEqual(participants[1]["reg_id"], "R03")  # 2026-06-01, R03
        self.assertEqual(participants[2]["reg_id"], "R02")  # 2026-06-02


if __name__ == "__main__":
    unittest.main()
