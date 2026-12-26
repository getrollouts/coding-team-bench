"""HTTP interface for the club administration system.

Implements T16:
- T16: HTTP server with JSON responses
"""

import json
import threading
import http.server
import re
import tempfile
import os
import sys

from clubadmin.main import run_batch


class ClubAdminHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for the club administration system."""

    # Class-level attributes set by run_http_server
    members_data = None
    open_items_data = None
    report_data = None
    owed_data = None

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def _send_json(self, data, status=200):
        """Send a JSON response."""
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Handle GET requests."""
        path = self.path.rstrip("/")

        if path == "/health":
            self._send_json({"status": "ok"})

        elif path == "/open_items":
            if self.open_items_data is not None:
                self._send_json(self.open_items_data)
            else:
                self._send_json({"error": "no data"}, status=500)

        elif path == "/report":
            if self.report_data is not None:
                self._send_json(self.report_data)
            else:
                self._send_json({"error": "no data"}, status=500)

        else:
            # Try to match /members/<member_id>
            match = re.match(r"^/members/([^/]+)$", path)
            if match:
                member_id = match.group(1)
                if self.members_data is not None and self.owed_data is not None:
                    # Find the member
                    member = None
                    for row in self.members_data:
                        if row.get("member_id") == member_id:
                            member = row
                            break
                    if member is not None:
                        # Find the owed amount
                        owed = 0
                        for row in self.owed_data:
                            if row.get("member_id") == member_id:
                                owed = row.get("amount", 0)
                                break
                        member["owed"] = owed
                        self._send_json(member)
                    else:
                        self._send_json({"error": "not found"}, status=404)
                else:
                    self._send_json({"error": "no data"}, status=500)
            else:
                self._send_json({"error": "not found"}, status=404)


def run_http_server(input_dir: str, port: int) -> None:
    """Run the HTTP server.

    Section 13: HTTP server on 127.0.0.1:<port> with JSON responses.

    Args:
        input_dir: Path to the input directory.
        port: Port number to listen on.
    """
    # Run batch processing first
    tmp_out = tempfile.mkdtemp()
    run_batch(input_dir, tmp_out)

    # Read the output files that the HTTP server needs
    # F-01: members_current.csv
    members_data = None
    try:
        with open(os.path.join(tmp_out, "members_current.csv"), encoding="utf-8") as f:
            import csv
            reader = csv.DictReader(f)
            members_data = list(reader)
    except Exception:
        members_data = []

    # F-23: owed.csv
    owed_data = None
    try:
        with open(os.path.join(tmp_out, "owed.csv"), encoding="utf-8") as f:
            import csv
            reader = csv.DictReader(f)
            owed_data = list(reader)
    except Exception:
        owed_data = []

    # F-24: open_items.csv
    open_items_data = None
    try:
        with open(os.path.join(tmp_out, "open_items.csv"), encoding="utf-8") as f:
            import csv
            reader = csv.DictReader(f)
            open_items_data = list(reader)
    except Exception:
        open_items_data = []

    # F-70: report.json
    report_data = None
    try:
        with open(os.path.join(tmp_out, "report.json"), encoding="utf-8") as f:
            report_data = json.load(f)
    except Exception:
        report_data = {}

    # Set class-level data
    ClubAdminHandler.members_data = members_data
    ClubAdminHandler.owed_data = owed_data
    ClubAdminHandler.open_items_data = open_items_data
    ClubAdminHandler.report_data = report_data

    # Start the HTTP server
    server = http.server.HTTPServer(("127.0.0.1", port), ClubAdminHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
