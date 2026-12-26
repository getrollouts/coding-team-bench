#!/usr/bin/env python3
"""T03: Fee computation: classes, half-years, discounts, and family cap.

Implements:
- R-20: Fee class
- R-21: Half years
- R-22: Discount
- R-23: Family cap
- F-10: fees.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import FeeRecord
from club_admin.io import write_csv_file


def compute_fees(data: dict) -> list[FeeRecord]:
    """Compute fees per R-20 to R-23.

    Args:
        data: Pipeline data dict.

    Returns:
        List of FeeRecord objects.
    """
    raise NotImplementedError


def write_fees(data: dict) -> None:
    """Write fees.csv (F-10).

    Args:
        data: Pipeline data dict with 'fees' list.
    """
    fees = data.get('fees', [])
    if not fees:
        df = pd.DataFrame(columns=['member_id', 'year', 'class_h1', 'class_h2',
                                   'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
    else:
        df = pd.DataFrame([
            {'member_id': f.member_id, 'year': f.year, 'class_h1': f.class_h1,
             'class_h2': f.class_h2, 'fee_h1': f.fee_h1, 'fee_h2': f.fee_h2,
             'discount': f.discount, 'family_reduction': f.family_reduction, 'fee': f.fee}
            for f in fees
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'fees.csv', df)
