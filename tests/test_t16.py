"""Tests for T16: HTTP server."""

import json
import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestHttpServer(unittest.TestCase):
    """Tests for the HTTP server implementation."""

    def test_run_http_server_exists(self):
        """Test that run_http_server function exists with correct signature."""
        from clubadmin.http_server import run_http_server
        import inspect
        sig = inspect.signature(run_http_server)
        params = list(sig.parameters.keys())
        self.assertIn("input_dir", params)
        self.assertIn("port", params)

    def test_handler_class_exists(self):
        """Test that ClubAdminHandler class exists."""
        from clubadmin.http_server import ClubAdminHandler
        self.assertTrue(hasattr(ClubAdminHandler, "do_GET"))

    def test_health_endpoint(self):
        """Test that the /health endpoint returns {status: ok}."""
        from clubadmin.http_server import ClubAdminHandler, run_http_server

        # Create a minimal test
        handler = ClubAdminHandler
        handler.members_data = []
        handler.owed_data = []
        handler.open_items_data = []
        handler.report_data = {}

        # Create a mock server and test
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
            req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            self.assertEqual(data["status"], "ok")
        finally:
            server.shutdown()

    def test_members_endpoint(self):
        """Test that /members/<member_id> returns member with owed amount."""
        from clubadmin.http_server import ClubAdminHandler

        handler = ClubAdminHandler
        handler.members_data = [
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe"},
            {"member_id": "M0002", "first_name": "Jane", "last_name": "Smith"},
        ]
        handler.owed_data = [
            {"member_id": "M0001", "amount": 120.50},
        ]
        handler.open_items_data = []
        handler.report_data = {}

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
            # Test existing member
            req = urllib.request.Request(f"http://127.0.0.1:{port}/members/M0001")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            self.assertEqual(data["member_id"], "M0001")
            self.assertEqual(data["owed"], 120.50)
            self.assertEqual(data["first_name"], "John")

            # Test member with no owed amount
            req = urllib.request.Request(f"http://127.0.0.1:{port}/members/M0002")
            resp = urllib.request.urlopen(req, timeout=5)
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read())
            self.assertEqual(data["member_id"], "M0002")
            self.assertEqual(data["owed"], 0)

            # Test non-existing member
            req = urllib.request.Request(f"http://127.0.0.1:{port}/members/M9999")
            try:
                resp = urllib.request.urlopen(req, timeout=5)
                self.fail("Expected 404")
            except urllib.error.HTTPError as e:
                self.assertEqual(e.code, 404)
        finally:
            server.shutdown()

    def test_open_items_endpoint(self):
        """Test that /open_items returns list of open items."""
        from clubadmin.http_server import ClubAdminHandler

        handler = ClubAdminHandler
        handler.members_data = []
        handler.owed_data = []
        handler.report_data = {}
        handler.open_items_data = [
            {"member_id": "M0001", "year": 2026, "kind": "fee", "date": "2026-01-01",
             "amount_original": "120.00", "amount_open": "120.00"},
        ]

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
            self.assertIsInstance(data, list)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["member_id"], "M0001")
        finally:
            server.shutdown()

    def test_report_endpoint(self):
        """Test that /report returns the report object."""
        from clubadmin.http_server import ClubAdminHandler

        handler = ClubAdminHandler
        handler.members_data = []
        handler.owed_data = []
        handler.open_items_data = []
        handler.report_data = {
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
            self.assertEqual(data["year"], 2026)
            self.assertEqual(data["members_total"], 100)
        finally:
            server.shutdown()

    def test_404_for_unknown_path(self):
        """Test that unknown paths return 404."""
        from clubadmin.http_server import ClubAdminHandler

        handler = ClubAdminHandler
        handler.members_data = []
        handler.owed_data = []
        handler.open_items_data = []
        handler.report_data = {}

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
            req = urllib.request.Request(f"http://127.0.0.1:{port}/unknown")
            try:
                resp = urllib.request.urlopen(req, timeout=5)
                self.fail("Expected 404")
            except urllib.error.HTTPError as e:
                self.assertEqual(e.code, 404)
                data = json.loads(e.read())
                self.assertEqual(data["error"], "not found")
        finally:
            server.shutdown()


if __name__ == "__main__":
    unittest.main()
