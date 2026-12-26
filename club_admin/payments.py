#!/usr/bin/env python3
"""T07: Payment allocation, credits, returns, and financial outputs.

Implements:
- R-46: Allocation
- R-47: Credits
- R-48: Returns
- F-20: allocations.csv
- F-21: unmatched.csv
- F-22: credits.csv
- F-23: owed.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import Allocation, UnmatchedPayment, CreditRecord, OwedRecord
from club_admin.io import write_csv_file


def allocate_payments(data: dict) -> None:
    """Allocate payments to open items per R-46.

    Args:
        data: Pipeline data dict.
    """
    raise NotImplementedError


def use_credits(data: dict) -> None:
    """Use credits per R-47.

    Args:
        data: Pipeline data dict.
    """
    raise NotImplementedError


def process_returns(data: dict) -> None:
    """Process returns per R-48.

    Args:
        data: Pipeline data dict.
    """
    raise NotImplementedError


def write_allocations(data: dict) -> None:
    """Write allocations.csv (F-20).

    Args:
        data: Pipeline data dict with 'allocations' list.
    """
    allocations = data.get('allocations', [])
    if not allocations:
        df = pd.DataFrame(columns=['booking_id', 'date', 'member_id', 'rule',
                                   'item_year', 'item_kind', 'amount'])
    else:
        df = pd.DataFrame([
            {'booking_id': a.booking_id, 'date': a.date, 'member_id': a.member_id,
             'rule': a.rule, 'item_year': a.item_year, 'item_kind': a.item_kind,
             'amount': a.amount}
            for a in allocations
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'allocations.csv', df)


def write_unmatched(data: dict) -> None:
    """Write unmatched.csv (F-21).

    Args:
        data: Pipeline data dict with 'unmatched' list.
    """
    unmatched = data.get('unmatched', [])
    if not unmatched:
        df = pd.DataFrame(columns=['booking_id', 'date', 'amount', 'sender',
                                   'reference', 'reason'])
    else:
        df = pd.DataFrame([
            {'booking_id': u.booking_id, 'date': u.date, 'amount': u.amount,
             'sender': u.sender, 'reference': u.reference, 'reason': u.reason}
            for u in unmatched
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'unmatched.csv', df)


def write_credits(data: dict) -> None:
    """Write credits.csv (F-22).

    Args:
        data: Pipeline data dict with 'credits' list.
    """
    credits = data.get('credits', [])
    if not credits:
        df = pd.DataFrame(columns=['member_id', 'amount'])
    else:
        df = pd.DataFrame([
            {'member_id': c.member_id, 'amount': c.amount}
            for c in credits
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'credits.csv', df)


def write_owed(data: dict) -> None:
    """Write owed.csv (F-23).

    Args:
        data: Pipeline data dict with 'owed' list.
    """
    owed = data.get('owed', [])
    if not owed:
        df = pd.DataFrame(columns=['member_id', 'amount'])
    else:
        df = pd.DataFrame([
            {'member_id': o.member_id, 'amount': o.amount}
            for o in owed
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'owed.csv', df)
