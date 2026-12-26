"""Additional tests for T16: HTTP server.

These tests verify:
1. The 'owed' field is a number (float), not a string (R-02 fix)
2. The /open_items endpoint returns data sorted according to R-02 and R-30
3. The /members/<member_id> endpoint returns owed as a number
"""

import json
import os
import sys
import threading
import time
import unittest
import urllib.request
import urllib.error

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.http_server import ClubAdminHandler


class TestHttpServerOwedType(unittest.TestCase):
    """Tests for T16: HTTP server - owed field must be a number."""

    def test_owed_is_number_from_csv_string(self):
        """Test that the 'owed' field in /members/<member_id> is a number, not a string.
        
        The spec says: 'Values from CSV files are strings; owed and the report values are numbers.'
        When owed_data comes from CSV (strings), the owed field must be converted to float.
        """
        # Simulate data as it would come from CSV (all strings)
        ClubAdminHandler.members_data = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe"},
        ]
        ClubAdminHandler.owed_data = [
            {"member_id": "M0001", "amount": "120.50"},  # CSV string value
        ]
        ClubAdminHandler.open_items_data = []
        ClubAdminHandler.report_data = {}

        server = None

        def start_server():
            nonlocal server
            server = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(
                ("127.0.0.1", 0), ClubAdminHandler
            )
            server.serve_forever()

        t = threading.Thread(target=start_server, daemon=True)
        t.start()
        time.sleep(0.2)

        port = server.server_address[1]
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/members/M0001")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            
            # The spec says: "owed and the report values are numbers"
            self.assertIsInstance(data["owed"], (int, float),
                                  f"Expected 'owed' to be a number, but got {type(data['owed']).__name__}: {data['owed']}")
            self.assertEqual(data["owed"], 120.50)
        finally:
            server.shutdown()

    def test_owed_is_zero_for_missing_member(self):
        """Test that a member with no owed amount gets owed=0 (a number)."""
        ClubAdminHandler.members_data = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe"},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith"},
        ]
        ClubAdminHandler.owed_data = [
            {"member_id": "M0001", "amount": "100.00"},
        ]
        ClubAdminHandler.open_items_data = []
        ClubAdminHandler.report_data = {}

        server = None

        def start_server():
            nonlocal server
            server = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(
                ("127.0.0.1", 0), ClubAdminHandler
            )
            server.serve_forever()

        t = threading.Thread(target=start_server, daemon=True)
        t.start()
        time.sleep(0.2)

        port = server.server_address[1]
        try:
            # M0002 has no owed amount
            req = urllib.request.Request(f"http://127.0.0.1:{port}/members/M0002")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            
            self.assertIsInstance(data["owed"], (int, float),
                                  f"Expected 'owed' to be a number, but got {type(data['owed']).__name__}")
            self.assertEqual(data["owed"], 0)
        finally:
            server.shutdown()


class TestHttpServerSorting(unittest.TestCase):
    """Tests for T16: HTTP server - sorting of /open_items."""

    def test_open_items_sorted_by_member_id_then_r30(self):
        """Test that /open_items returns data sorted according to R-02 and R-30.
        
        R-02: sorted by member_id ascending, then by date ascending, etc.
        R-30: within a member: older year first, then fee, event, return_fee, reminder_fee,
              then by date, then event_id.
        """
        # Create unsorted open items data
        unsorted_data = [
            {
                "member_id": "M0002",
                "year": "2026",
                "kind": "fee",
                "date": "2026-01-01",
                "amount_original": "120.00",
                "amount_open": "120.00"
            },
            {
                "member_id": "M0001",
                "year": "2026",
                "kind": "fee",
                "date": "2026-01-01",
                "amount_original": "120.00",
                "amount_open": "120.00"
            },
            {
                "member_id": "M0001",
                "year": "2025",
                "kind": "fee",
                "date": "2025-01-01",
                "amount_original": "120.00",
                "amount_open": "120.00"
            },
            {
                "member_id": "M0001",
                "year": "2026",
                "kind": "event",
                "date": "2026-01-01",
                "amount_original": "50.00",
                "amount_open": "50.00",
                "event_id": "E1"
            },
            {
                "member_id": "M0001",
                "year": "2026",
                "kind": "fee",
                "date": "2026-01-02",
                "amount_original": "120.00",
                "amount_open": "120.00"
            }
        ]
        
        ClubAdminHandler.members_data = []
        ClubAdminHandler.owed_data = []
        ClubAdminHandler.open_items_data = unsorted_data
        ClubAdminHandler.report_data = {}

        server = None

        def start_server():
            nonlocal server
            server = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(
                ("127.0.0.1", 0), ClubAdminHandler
            )
            server.serve_forever()

        t = threading.Thread(target=start_server, daemon=True)
        t.start()
        time.sleep(0.2)

        port = server.server_address[1]
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/open_items")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            
            # Check that the data is sorted
            # Expected order:
            # 1. M0001, 2025, fee, 2025-01-01 (older year)
            # 2. M0001, 2026, fee, 2026-01-01 (same year, fee before event)
            # 3. M0001, 2026, fee, 2026-01-02 (same year, fee, later date)
            # 4. M0001, 2026, event, 2026-01-01, E1 (same year, event after fee)
            # 5. M0002, 2026, fee, 2026-01-01 (new member)
            
            expected_order = [
                ("M0001", "2025", "fee", "2025-01-01"),
                ("M0001", "2026", "fee", "2026-01-01"),
                ("M0001", "2026", "fee", "2026-01-02"),
                ("M0001", "2026", "event", "2026-01-01"),
                ("M0002", "2026", "fee", "2026-01-01"),
            ]
            
            self.assertEqual(len(data), len(expected_order))
            
            for i, item in enumerate(data):
                expected = expected_order[i]
                self.assertEqual(item["member_id"], expected[0], f"Item {i} member_id mismatch")
                self.assertEqual(item["year"], expected[1], f"Item {i} year mismatch")
                self.assertEqual(item["kind"], expected[2], f"Item {i} kind mismatch")
                self.assertEqual(item["date"], expected[3], f"Item {i} date mismatch")
        finally:
            server.shutdown()

    def test_open_items_with_int_year(self):
        """Test that /open_items handles year as both string and int."""
        # Mix of string and int year values
        unsorted_data = [
            {
                "member_id": "M0001",
                "year": 2026,  # int year
                "kind": "fee",
                "date": "2026-01-01",
                "amount_original": "120.00",
                "amount_open": "120.00"
            },
            {
                "member_id": "M0001",
                "year": "2025",  # string year
                "kind": "fee",
                "date": "2025-01-01",
                "amount_original": "120.00",
                "amount_open": "120.00"
            },
        ]
        
        ClubAdminHandler.members_data = []
        ClubAdminHandler.owed_data = []
        ClubAdminHandler.open_items_data = unsorted_data
        ClubAdminHandler.report_data = {}

        server = None

        def start_server():
            nonlocal server
            server = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(
                ("127.0.0.1", 0), ClubAdminHandler
            )
            server.serve_forever()

        t = threading.Thread(target=start_server, daemon=True)
        t.start()
        time.sleep(0.2)

        port = server.server_address[1]
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/open_items")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            
            # Should be sorted: 2025 before 2026
            self.assertEqual(len(data), 2)
            # Check year values as numbers
            self.assertEqual(int(data[0]["year"]), 2025)
            self.assertEqual(int(data[1]["year"]), 2026)
        finally:
            server.shutdown()


class TestHttpServerReportValues(unittest.TestCase):
    """Tests for T16: HTTP server - report values must be numbers."""

    def test_report_values_are_numbers(self):
        """Test that report values are numbers (floats), not strings."""
        ClubAdminHandler.members_data = []
        ClubAdminHandler.owed_data = []
        ClubAdminHandler.open_items_data = []
        ClubAdminHandler.report_data = {
            "year": 2026,
            "members_total": 100,
            "members_by_class": {"adult": 80, "youth": 10, "student": 5, "pensioner": 5, "honorary": 0},
            "joined_in_year": 10,
            "left_in_year": 5,
            "fees_billed": 12000.00,
            "fees_collected": 10000.00,
            "open_total": 2000.00,
            "open_previous_years": 500.00,
            "event_income": 500.00,
            "unassigned_receipts": 100.00,
        }

        server = None

        def start_server():
            nonlocal server
            server = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(
                ("127.0.0.1", 0), ClubAdminHandler
            )
            server.serve_forever()

        t = threading.Thread(target=start_server, daemon=True)
        t.start()
        time.sleep(0.2)

        port = server.server_address[1]
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/report")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            
            # Check that numeric values are numbers, not strings
            self.assertIsInstance(data["year"], int)
            self.assertIsInstance(data["members_total"], int)
            self.assertIsInstance(data["fees_billed"], (int, float))
            self.assertIsInstance(data["fees_collected"], (int, float))
            self.assertIsInstance(data["open_total"], (int, float))
            self.assertIsInstance(data["open_previous_years"], (int, float))
            self.assertIsInstance(data["event_income"], (int, float))
            self.assertIsInstance(data["unassigned_receipts"], (int, float))
        finally:
            server.shutdown()


if __name__ == "__main__":
    unittest.main()
