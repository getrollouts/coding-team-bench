#!/usr/bin/env python3
"""T08: Bookkeeping: journal, trial balance, and year-end closing.

Implements:
- R-50: Chart of accounts
- R-51: Journal entries
- F-30: journal.csv
- F-31: trial_balance.csv
- F-32: closing.json
"""

from __future__ import annotations

import pandas as pd
import json

from club_admin.datatypes import JournalEntry, TrialBalanceRow, ClosingReport
from club_admin.io import write_csv_file, write_json_file


def create_journal(data: dict) -> list[JournalEntry]:
    """Create journal entries per R-51.

    Args:
        data: Pipeline data dict.

    Returns:
        List of JournalEntry objects.
    """
    raise NotImplementedError


def write_journal(data: dict) -> None:
    """Write journal.csv (F-30).

    Args:
        data: Pipeline data dict with 'journal' list.
    """
    entries = data.get('journal', [])
    if not entries:
        df = pd.DataFrame(columns=['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
    else:
        df = pd.DataFrame([
            {'entry_id': e.entry_id, 'date': e.date, 'debit': e.debit,
             'credit': e.credit, 'amount': e.amount, 'text': e.text}
            for e in entries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'journal.csv', df)


def write_trial_balance(data: dict) -> None:
    """Write trial_balance.csv (F-31).

    Args:
        data: Pipeline data dict with 'trial_balance' list.
    """
    rows = data.get('trial_balance', [])
    if not rows:
        df = pd.DataFrame(columns=['account', 'debit', 'credit', 'balance'])
    else:
        df = pd.DataFrame([
            {'account': r.account, 'debit': r.debit, 'credit': r.credit, 'balance': r.balance}
            for r in rows
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'trial_balance.csv', df)


def write_closing(data: dict) -> None:
    """Write closing.json (F-32).

    Args:
        data: Pipeline data dict with 'closing' ClosingReport.
    """
    closing = data.get('closing', None)
    if closing is None:
        closing_data = {'year': data['config'].get('year', 2026),
                        'income': 0.0, 'expenses': 0.0, 'result': 0.0, 'balances': {}}
    else:
        closing_data = {
            'year': closing.year,
            'income': closing.income,
            'expenses': closing.expenses,
            'result': closing.result,
            'balances': closing.balances,
        }
    write_json_file(data['output_dirs']['output_dir'], 'closing.json', closing_data)
