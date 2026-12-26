#!/usr/bin/env python3
"""T14: HTTP server interface for lookup.

Implements section 13 of CLIENT_SPEC.md:
- GET /members/<member_id>
- GET /open_items
- GET /report
- GET /health
- 404 for unknown paths
"""

import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler


class ClubHandler(BaseHTTPRequestHandler):
    """HTTP request handler for club administration data."""

    # These are set by serve() before starting the server
    members_data = None  # dict of member_id -> row
    open_items_data = None  # list of open item rows
    report_data = None  # report dict

    def do_GET(self):
        """Handle GET requests."""
        path = self.path

        if path == '/health':
            self._send_json(200, {'status': 'ok'})
        elif path == '/open_items':
            self._send_json(200, self.open_items_data or [])
        elif path == '/report':
            self._send_json(200, self.report_data or {})
        elif path.startswith('/members/'):
            member_id = path[len('/members/'):]
            member = (self.members_data or {}).get(member_id)
            if member is not None:
                member['owed'] = member.get('owed', 0)
                self._send_json(200, member)
            else:
                self._send_json(404, {'error': 'not found'})
        else:
            self._send_json(404, {'error': 'not found'})

    def _send_json(self, status: int, data: dict) -> None:
        """Send a JSON response."""
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


def serve(input_dir: str, port: int) -> None:
    """Run the HTTP server.

    Performs the same processing as a batch run, then serves on the given port.

    Args:
        input_dir: Path to the input directory.
        port: Port to serve on.
    """
    # Import and run the main pipeline first
    from club_admin.main import main as run_pipeline
    import tempfile
    import os

    tmp_out = tempfile.mkdtemp(prefix='serve_')
    try:
        run_pipeline(input_dir, tmp_out)

        # Load the output data for the HTTP interface
        import pandas as pd
        from club_admin.io import read_csv_file, read_json_file

        # Load members_current
        members_df = read_csv_file(os.path.join(tmp_out, 'members_current.csv'))
        members_dict = {}
        if len(members_df) > 0:
            for _, row in members_df.iterrows():
                mid = row['member_id']
                members_dict[mid] = row.to_dict()

        # Load open_items
        oi_df = read_csv_file(os.path.join(tmp_out, 'open_items.csv'))
        oi_list = [row.to_dict() for _, row in oi_df.iterrows()] if len(oi_df) > 0 else []

        # Load report
        report_path = os.path.join(tmp_out, 'report.json')
        if os.path.exists(report_path):
            report_data = read_json_file(report_path)
        else:
            report_data = {}

        # Set data on handler
        ClubHandler.members_data = members_dict
        ClubHandler.open_items_data = oi_list
        ClubHandler.report_data = report_data

        server = HTTPServer(('127.0.0.1', int(port)), ClubHandler)
        print(f"Serving on http://127.0.0.1:{port}", file=sys.stderr)
        server.serve_forever()
    finally:
        import shutil
        shutil.rmtree(tmp_out, ignore_errors=True)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python server.py <input_dir> <port>", file=sys.stderr)
        sys.exit(1)
    serve(sys.argv[1], int(sys.argv[2]))
