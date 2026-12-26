"""HTTP interface for the club administration system.

Implements T16:
- HTTP server with JSON responses
- GET /members/<member_id> returns member row from F-01 with owed amount from F-23
- GET /open_items returns rows from F-24 (sorted per R-02 and R-30)
- GET /report returns F-70 object
- GET /health returns {status: ok}
"""

import json
import re
import http.server
import csv
import os
import tempfile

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
                # Sort according to R-02 and R-30
                sorted_items = self._sort_open_items(self.open_items_data)
                self._send_json(sorted_items)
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
                    # Find the member (members_data is sorted per F-01)
                    member = None
                    for row in self.members_data:
                        if row.get("member_id") == member_id:
                            member = dict(row)
                            break
                    if member is not None:
                        # Find the owed amount from owed_data
                        owed_val = 0.0
                        for row in self.owed_data:
                            if row.get("member_id") == member_id:
                                owed_val = float(row.get("amount", 0))
                                break
                        member["owed"] = owed_val
                        self._send_json(member)
                    else:
                        self._send_json({"error": "not found"}, status=404)
                else:
                    self._send_json({"error": "no data"}, status=500)
            else:
                self._send_json({"error": "not found"}, status=404)

    @staticmethod
    def _numeric_sort_key(value):
        """Return a sort key that treats ids consistently.
        
        R-02/R-03: ids that consist only of digits are compared as numbers.
        For ids with a prefix followed by digits (like M0001, E2, E10), 
        we sort by prefix first, then by the numeric part as a number.
        """
        if value is None:
            return (1, 0, "")
        value_str = str(value)
        
        # Check if the value is purely numeric
        if value_str.isdigit() and value_str:
            return (0, int(value_str), "")
        
        # Try to extract a numeric suffix (e.g., M0001 -> M, 1)
        match = re.match(r"^(.*?)(\d+)$", value_str)
        if match:
            prefix = match.group(1)
            numeric_part = int(match.group(2))
            return (0, numeric_part, prefix)
        
        # Pure string
        return (1, 0, value_str)

    def _sort_open_items(self, items):
        """Sort open items according to R-02 and R-30.

        R-02: sorted by member_id ascending, then by date ascending,
              then by the other columns as written in the header, ascending.

        R-30: Order of items within a member:
              - older year first
              - within a year: fee, event, return_fee, reminder_fee
              - then by date
              - then event_id

        F-24 columns: member_id, year, kind, date, amount_original, amount_open
        """
        kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

        def sort_key(item):
            member_id = item.get("member_id", "")
            year = item.get("year", "")
            # Handle both string and int year values
            try:
                year_num = int(year)
            except (ValueError, TypeError):
                year_num = 0
            kind = item.get("kind", "")
            date = item.get("date", "")
            event_id = item.get("event_id", "")
            amount_original = item.get("amount_original", "0")
            amount_open = item.get("amount_open", "0")

            # Convert amounts to float for numeric sorting
            try:
                amount_original_num = float(amount_original)
            except (ValueError, TypeError):
                amount_original_num = 0.0
            try:
                amount_open_num = float(amount_open)
            except (ValueError, TypeError):
                amount_open_num = 0.0

            return (
                self._numeric_sort_key(member_id),
                year_num,
                kind_order.get(kind, 99),
                date,
                self._numeric_sort_key(event_id),
                amount_original_num,
                amount_open_num,
            )

        return sorted(items, key=sort_key)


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
            reader = csv.DictReader(f)
            members_data = list(reader)
    except Exception:
        members_data = []

    # F-23: owed.csv
    owed_data = None
    try:
        with open(os.path.join(tmp_out, "owed.csv"), encoding="utf-8") as f:
            reader = csv.DictReader(f)
            owed_data = list(reader)
    except Exception:
        owed_data = []

    # F-24: open_items.csv
    open_items_data = None
    try:
        with open(os.path.join(tmp_out, "open_items.csv"), encoding="utf-8") as f:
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
