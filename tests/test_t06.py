"""Tests for T06: Event management (R-70, R-71, R-72)."""
from __future__ import annotations

import unittest

from club_admin.events import process_events, _is_under_12, _calculate_fee, round_amount
from club_admin.models import Event, Registration, Member, EventParticipant, EventSummary


class TestRoundAmount(unittest.TestCase):
    def test_round_half_up(self):
        self.assertEqual(round_amount(0.005), 0.01)
        self.assertEqual(round_amount(0.015), 0.02)
        self.assertEqual(round_amount(0.025), 0.03)
        self.assertEqual(round_amount(1.5), 1.50)
        self.assertEqual(round_amount(2.5), 2.50)


class TestIsUnder12(unittest.TestCase):
    def test_under_12(self):
        # Born 2015-06-15, event 2026-01-01 -> age 10
        self.assertTrue(_is_under_12("2015-06-15", "2026-01-01"))

    def test_exactly_12(self):
        # Born 2014-06-15, event 2026-06-15 -> exactly 12
        self.assertFalse(_is_under_12("2014-06-15", "2026-06-15"))

    def test_just_before_12(self):
        # Born 2014-06-15, event 2026-06-14 -> 11 years 364 days
        self.assertTrue(_is_under_12("2014-06-15", "2026-06-14"))

    def test_over_12(self):
        # Born 2010-01-01, event 2026-01-01 -> age 16
        self.assertFalse(_is_under_12("2010-01-01", "2026-01-01"))

    def test_no_birth_date(self):
        self.assertFalse(_is_under_12("", "2026-01-01"))


class TestCalculateFee(unittest.TestCase):
    def test_member_regular(self):
        event = Event("E01", "Test", "2026-01-01", 10, 30.0, 20.0, "2025-12-01")
        reg = Registration("R01", "E01", "M0001", "", "", "2025-12-01T10:00:00", "")
        fee = _calculate_fee(event, reg, "regular", "1990-01-01", "2026-01-01")
        self.assertEqual(fee, 30.0)

    def test_member_honorary(self):
        event = Event("E01", "Test", "2026-01-01", 10, 30.0, 20.0, "2025-12-01")
        reg = Registration("R01", "E01", "M0001", "", "", "2025-12-01T10:00:00", "")
        fee = _calculate_fee(event, reg, "honorary", "1990-01-01", "2026-01-01")
        self.assertEqual(fee, 30.0)

    def test_member_under_12(self):
        event = Event("E01", "Test", "2026-01-01", 10, 30.0, 20.0, "2025-12-01")
        reg = Registration("R01", "E01", "M0001", "", "", "2025-12-01T10:00:00", "")
        fee = _calculate_fee(event, reg, "regular", "2015-06-15", "2026-01-01")
        self.assertEqual(fee, 0.0)

    def test_guest_regular(self):
        event = Event("E01", "Test", "2026-01-01", 10, 30.0, 20.0, "2025-12-01")
        reg = Registration("R01", "E01", "", "John", "", "2025-12-01T10:00:00", "")
        fee = _calculate_fee(event, reg, "", "", "2026-01-01")
        self.assertEqual(fee, 20.0)

    def test_guest_under_12(self):
        event = Event("E01", "Test", "2026-01-01", 10, 30.0, 20.0, "2025-12-01")
        reg = Registration("R01", "E01", "", "Baby", "2020-06-15", "2025-12-01T10:00:00", "")
        fee = _calculate_fee(event, reg, "", "", "2026-01-01")
        self.assertEqual(fee, 0.0)


class TestProcessEvents(unittest.TestCase):
    def test_basic_registration(self):
        events = [Event("E01", "Test Event", "2026-06-01", 2, 50.0, 30.0, "2026-05-01")]
        members = [Member("M0001", "John", "Doe", "1990-01-01", "Street 1", "1234", "City",
                          "john@example.com", "CH123", "", "regular", "2020-01-01", "")]
        registrations = [
            Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", ""),
        ]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(len(participants), 1)
        self.assertEqual(len(summaries), 1)
        p = participants[0]
        self.assertEqual(p.status, "place")
        self.assertEqual(p.fee, 50.0)
        s = summaries[0]
        self.assertEqual(s.places_taken, 1)
        self.assertEqual(s.waitlist, 0)
        self.assertEqual(s.income_members, 50.0)
        self.assertEqual(s.income_guests, 0.0)

    def test_capacity_full(self):
        events = [Event("E01", "Test", "2026-06-01", 1, 50.0, 30.0, "2026-05-01")]
        members = [
            Member("M0001", "John", "Doe", "1990-01-01", "S1", "1234", "C", "j@e.com", "CH1", "", "regular", "2020-01-01", ""),
            Member("M0002", "Jane", "Doe", "1991-01-01", "S2", "1234", "C", "ja@e.com", "CH2", "", "regular", "2020-01-01", ""),
        ]
        registrations = [
            Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", ""),
            Registration("R02", "E01", "M0002", "", "", "2026-04-02T10:00:00", ""),
        ]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(len(participants), 2)
        self.assertEqual(participants[0].status, "place")
        self.assertEqual(participants[1].status, "waitlist")
        s = summaries[0]
        self.assertEqual(s.places_taken, 1)
        self.assertEqual(s.waitlist, 1)

    def test_cancellation(self):
        events = [Event("E01", "Test", "2026-06-01", 2, 50.0, 30.0, "2026-05-15")]
        members = [
            Member("M0001", "John", "Doe", "1990-01-01", "S1", "1234", "C", "j@e.com", "CH1", "", "regular", "2020-01-01", ""),
        ]
        registrations = [
            Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", "2026-05-10T10:00:00"),
        ]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(participants[0].status, "cancelled")
        self.assertEqual(participants[0].fee, 0.0)

    def test_cancelled_late(self):
        events = [Event("E01", "Test", "2026-06-01", 2, 50.0, 30.0, "2026-05-15")]
        members = [
            Member("M0001", "John", "Doe", "1990-01-01", "S1", "1234", "C", "j@e.com", "CH1", "", "regular", "2020-01-01", ""),
        ]
        registrations = [
            Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", "2026-05-20T10:00:00"),
        ]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(participants[0].status, "cancelled_late")
        self.assertEqual(participants[0].fee, 50.0)

    def test_event_in_future(self):
        events = [Event("E01", "Test", "2027-06-01", 2, 50.0, 30.0, "2027-05-01")]
        members = [Member("M0001", "John", "Doe", "1990-01-01", "S1", "1234", "C", "j@e.com", "CH1", "", "regular", "2020-01-01", "")]
        registrations = [Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", "")]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(participants[0].status, "place")
        self.assertEqual(participants[0].fee, 0.0)

    def test_guest(self):
        events = [Event("E01", "Test", "2026-06-01", 2, 50.0, 30.0, "2026-05-01")]
        members = []
        registrations = [Registration("R01", "E01", "", "Guest Name", "", "2026-04-01T10:00:00", "")]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        self.assertEqual(participants[0].status, "place")
        self.assertEqual(participants[0].fee, 30.0)
        s = summaries[0]
        self.assertEqual(s.income_guests, 30.0)
        self.assertEqual(s.income_members, 0.0)

    def test_sorting(self):
        events = [Event("E01", "Test", "2026-06-01", 10, 50.0, 30.0, "2026-05-01")]
        members = [
            Member("M0001", "John", "Doe", "1990-01-01", "S1", "1234", "C", "j@e.com", "CH1", "", "regular", "2020-01-01", ""),
            Member("M0002", "Jane", "Doe", "1991-01-01", "S2", "1234", "C", "ja@e.com", "CH2", "", "regular", "2020-01-01", ""),
        ]
        registrations = [
            Registration("R02", "E01", "M0002", "", "", "2026-04-02T10:00:00", ""),
            Registration("R01", "E01", "M0001", "", "", "2026-04-01T10:00:00", ""),
        ]
        participants, summaries = process_events(events, registrations, members, "2026-06-15")

        # Should be sorted by registered_at, then reg_id
        self.assertEqual(participants[0].reg_id, "R01")
        self.assertEqual(participants[1].reg_id, "R02")


if __name__ == "__main__":
    unittest.main()
