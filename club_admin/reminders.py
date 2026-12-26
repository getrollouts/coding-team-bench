#!/usr/bin/env python3
"""T09: Reminders: level determination, fees, and letter generation.

Implements:
- R-60: Due
- R-61: Level
- R-62: Not reminded
- R-63: Fee
- F-40: reminders.csv
- F-41: letters/<member_id>.txt
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import ReminderRecord
from club_admin.io import write_csv_file, write_text_file_with_dir


def compute_reminders(data: dict) -> list[ReminderRecord]:
    """Compute reminders per R-60 to R-63.

    Args:
        data: Pipeline data dict.

    Returns:
        List of ReminderRecord objects.
    """
    raise NotImplementedError


def write_reminders(data: dict) -> None:
    """Write reminders.csv (F-40).

    Args:
        data: Pipeline data dict with 'reminders' list.
    """
    reminders = data.get('reminders', [])
    if not reminders:
        df = pd.DataFrame(columns=['member_id', 'year', 'level', 'open_amount', 'fee'])
    else:
        df = pd.DataFrame([
            {'member_id': r.member_id, 'year': r.year, 'level': r.level,
             'open_amount': r.open_amount, 'fee': r.fee}
            for r in reminders
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'reminders.csv', df)


def write_letters(data: dict) -> None:
    """Write letter files (F-41).

    Args:
        data: Pipeline data dict with 'reminders' list and 'members_current'.
    """
    raise NotImplementedError
