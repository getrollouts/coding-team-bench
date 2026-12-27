"""HTTP server module (T17)."""
import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Dict, Any, List


class ClubHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the club administration system."""

    members_data: Dict[str, Dict[str, Any]] = {}
    open_items_data: List[Dict[str, Any]] = []
    report_data: Dict[str, Any] = {}

    def do_GET(self):
        """Handle GET requests."""
        if self.path == "/health":
            self._send_json({"status": "ok"})
        elif self.path == "/open_items":
            self._send_json(self.open_items_data)
        elif self.path == "/report":
            self._send_json(self.report_data)
        elif self.path.startswith("/members/"):
            member_id = self.path[len("/members/"):]
            member = self.members_data.get(member_id)
            if member:
                owed_amount = float(member.get("owed", 0))
                result = dict(member)
                result["owed"] = owed_amount
                self._send_json(result)
            else:
                self._send_error(404, "not found")
        else:
            self._send_error(404, "not found")

    def _send_json(self, data: Any):
        """Send a JSON response."""
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, code: int, message: str):
        """Send an error response."""
        body = json.dumps({"error": message}, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


def run_server(input_dir: str, port: int):
    """Run the HTTP server.

    Args:
        input_dir: The input directory.
        port: The port to listen on.
    """
    # Import main processing to run the batch pipeline first
    from clubadmin.main import run_batch

    output_dir = f"/tmp/clubadmin_serve_{port}"
    run_batch(input_dir, output_dir)

    # Load output data
    import csv
    import json as json_mod

    members_file = os.path.join(output_dir, "members_current.csv")
    if os.path.exists(members_file):
        with open(members_file, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ClubHandler.members_data[row["member_id"]] = row

    owed_file = os.path.join(output_dir, "owed.csv")
    if os.path.exists(owed_file):
        with open(owed_file, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                mid = row["member_id"]
                if mid in ClubHandler.members_data:
                    ClubHandler.members_data[mid]["owed"] = row["amount"]

    open_items_file = os.path.join(output_dir, "open_items.csv")
    if os.path.exists(open_items_file):
        with open(open_items_file, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            ClubHandler.open_items_data = list(reader)

    report_file = os.path.join(output_dir, "report.json")
    if os.path.exists(report_file):
        with open(report_file, encoding="utf-8") as f:
            ClubHandler.report_data = json_mod.load(f)

    server = HTTPServer(("127.0.0.1", port), ClubHandler)
    print(f"Server running on http://127.0.0.1:{port}", file=sys.stderr)
    server.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        run_server(sys.argv[1], int(sys.argv[2]))
    else:
        print("Usage: python server.py <input_dir> <port>", file=sys.stderr)
        sys.exit(2)
