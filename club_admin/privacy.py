#!/usr/bin/env python3
"""T13: Privacy: access requests, deletion, and privacy log.

Implements:
- R-90: Access
- R-91: Deletion
- F-80: privacy_log.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import PrivacyLogEntry
from club_admin.io import write_csv_file, write_json_file, write_text_file_with_dir


def handle_privacy_requests(data: dict) -> list[PrivacyLogEntry]:
    """Handle privacy requests per R-90 and R-91.

    Args:
        data: Pipeline data dict.

    Returns:
        List of PrivacyLogEntry objects.
    """
    raise NotImplementedError


def write_privacy_log(data: dict) -> None:
    """Write privacy_log.csv (F-80).

    Args:
        data: Pipeline data dict with 'privacy_log' list.
    """
    entries = data.get('privacy_log', [])
    if not entries:
        df = pd.DataFrame(columns=['request_id', 'date', 'member_id', 'type', 'result'])
    else:
        df = pd.DataFrame([
            {'request_id': e.request_id, 'date': e.date, 'member_id': e.member_id,
             'type': e.type, 'result': e.result}
            for e in entries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'privacy_log.csv', df)
