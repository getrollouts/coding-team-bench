#!/usr/bin/env python3
"""T04: Open items: combining previous items, fees, and event fees.

Implements:
- R-30: Order of items
- F-24: open_items.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import OpenItem
from club_admin.io import write_csv_file


def create_open_items(data: dict) -> list[OpenItem]:
    """Create open items per section 5 and R-30.

    Args:
        data: Pipeline data dict.

    Returns:
        List of OpenItem objects.
    """
    raise NotImplementedError


def write_open_items(data: dict) -> None:
    """Write open_items.csv (F-24).

    Args:
        data: Pipeline data dict with 'open_items' list.
    """
    items = data.get('open_items', [])
    if not items:
        df = pd.DataFrame(columns=['member_id', 'year', 'kind', 'date',
                                   'amount_original', 'amount_open'])
    else:
        df = pd.DataFrame([
            {'member_id': i.member_id, 'year': i.year, 'kind': i.kind,
             'date': i.date, 'amount_original': i.amount_original,
             'amount_open': i.amount_open}
            for i in items
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'open_items.csv', df)
