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
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import JournalEntry, TrialBalanceRow, ClosingReport
from club_admin.io import write_csv_file, write_json_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def create_journal(data: dict) -> list[JournalEntry]:
    """Create journal entries per R-51."""
    config = data.get('config', {})
    year = config.get('year', 2026)
    
    open_items = data.get('open_items', [])
    allocations = data.get('allocations', [])
    opening_balances_df = data.get('opening_balances', pd.DataFrame())
    expenses_df = data.get('expenses', pd.DataFrame())
    fees_df = data.get('fees', [])
    unmatched = data.get('unmatched', [])
    
    entries = []
    entry_id = 0
    
    # 1. Opening balances (sorted by account)
    if isinstance(opening_balances_df, pd.DataFrame) and not opening_balances_df.empty:
        rows = []
        for _, row in opening_balances_df.iterrows():
            account = str(row.get('account', '')).strip()
            balance = _round2(float(row.get('balance', 0)))
            if account == '9100' and balance == 0.0:
                continue
            if balance == 0.0:
                continue
            rows.append((account, balance))
        rows.sort(key=lambda x: x[0])
        for account, balance in rows:
            entry_id += 1
            if balance >= 0:
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=f'{year}-01-01',
                    debit=account,
                    credit='9100',
                    amount=balance,
                    text='Opening balance',
                ))
            else:
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=f'{year}-01-01',
                    debit='9100',
                    credit=account,
                    amount=_round2(abs(balance)),
                    text='Opening balance',
                ))
    
    # 2. Fee items (R-51 #1): debit 1100, credit 3000 - sorted by member_id
    if isinstance(fees_df, list):
        sorted_fees = sorted(fees_df, key=lambda r: r.member_id)
        for fee_rec in sorted_fees:
            if hasattr(fee_rec, 'fee') and fee_rec.fee > 0:
                entry_id += 1
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=f'{year}-01-01',
                    debit='1100',
                    credit='3000',
                    amount=_round2(fee_rec.fee),
                    text=f'Fee {year} {fee_rec.member_id}',
                ))
    
    # 3. Event items (R-51 #3): debit 1100, credit 3200 - sorted by event_id, member_id
    event_items = []
    for item in open_items:
        if item.kind == 'event' and item.amount_open > 0:
            # Extract event_id from item text or date
            event_items.append(item)
    event_items.sort(key=lambda x: (x.date, x.member_id))
    for item in event_items:
        entry_id += 1
        entries.append(JournalEntry(
            entry_id=entry_id,
            date=item.date,
            debit='1100',
            credit='3200',
            amount=_round2(item.amount_open),
            text=f'Event {item.member_id}',
        ))
    
    # 4. Reminder fee items: debit 1100, credit 3100
    for item in open_items:
        if item.kind == 'reminder_fee' and item.amount_open > 0:
            entry_id += 1
            entries.append(JournalEntry(
                entry_id=entry_id,
                date=item.date,
                debit='1100',
                credit='3100',
                amount=_round2(item.amount_open),
                text=f'Reminder fee {item.member_id}',
            ))
    
    # 5. Unassigned receipts (R-51 #10): debit 1000, credit 2100
    if unmatched:
        unmatched_sorted = sorted(unmatched, key=lambda u: u.get('booking_id', ''))
        for u in unmatched_sorted:
            reference = str(u.get('reference', '')).lower()
            if 'danke' in reference or 'spende' in reference:
                entry_id += 1
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=u.get('date', f'{year}-01-01'),
                    debit='1000',
                    credit='2100',
                    amount=_round2(u.get('amount', 0)),
                    text=f'Unassigned {u.get("booking_id", "")}',
                ))
    
    # 6. Payment entries (R-51 #1): debit 1000/1020, credit 3000/3200
    if allocations:
        payments_sorted = sorted(allocations, key=lambda a: a.get('booking_id', ''))
        for alloc in payments_sorted:
            rule = alloc.get('rule', '')
            if rule in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45'):
                amount = _round2(alloc.get('amount', 0))
                if amount <= 0:
                    continue
                entry_id += 1
                if alloc.get('item_kind') == 'fee':
                    entries.append(JournalEntry(
                        entry_id=entry_id,
                        date=alloc.get('date', ''),
                        debit='1000',
                        credit='3000',
                        amount=amount,
                        text=f'Payment {alloc.get("booking_id", "")}',
                    ))
                elif alloc.get('item_kind') == 'event':
                    entries.append(JournalEntry(
                        entry_id=entry_id,
                        date=alloc.get('date', ''),
                        debit='1000',
                        credit='3200',
                        amount=amount,
                        text=f'Payment {alloc.get("booking_id", "")}',
                    ))
    
    # 7. Credit entries (R-51 #11): debit 1000, credit 2000
    if allocations:
        credits_sorted = sorted(allocations, key=lambda a: a.get('booking_id', ''))
        for alloc in credits_sorted:
            if alloc.get('item_kind') == 'credit':
                amount = _round2(alloc.get('amount', 0))
                if amount <= 0:
                    continue
                entry_id += 1
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=alloc.get('date', ''),
                    debit='1000',
                    credit='2000',
                    amount=amount,
                    text=f'Credit {alloc.get("booking_id", "")}',
                ))
    
    # 8. Credit used entries: debit 2000, credit 1100
    if allocations:
        credit_used = sorted([a for a in allocations if a.get('rule') == 'R-47'], key=lambda a: a.get('member_id', ''))
        for alloc in credit_used:
            amount = _round2(alloc.get('amount', 0))
            if amount <= 0:
                continue
            entry_id += 1
            entries.append(JournalEntry(
                entry_id=entry_id,
                date=alloc.get('date', f'{year}-01-01'),
                debit='2000',
                credit='1100',
                amount=amount,
                text=f'Credit used {alloc.get("member_id", "")}',
            ))
    
    # 9. Expenses/Receipts (R-51 #5): debit 2000, credit 1000
    if isinstance(expenses_df, pd.DataFrame) and not expenses_df.empty:
        for _, row in expenses_df.iterrows():
            amount = _round2(float(row.get('amount', 0)))
            if amount > 0:
                entry_id += 1
                entries.append(JournalEntry(
                    entry_id=entry_id,
                    date=str(row.get('date', f'{year}-01-01')),
                    debit='2000',
                    credit='1000',
                    amount=amount,
                    text=str(row.get('text', '')),
                ))
    
    data['journal'] = entries
    return entries


def write_journal(data: dict) -> None:
    """Write journal.csv (F-30)."""
    entries = data.get('journal', [])
    output_dir = data['output_dirs']['output_dir']
    
    if not entries:
        df = pd.DataFrame(columns=['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
    else:
        df = pd.DataFrame([
            {
                'entry_id': e.entry_id,
                'date': e.date,
                'debit': e.debit,
                'credit': e.credit,
                'amount': f"{e.amount:.2f}",
                'text': e.text,
            }
            for e in entries
        ])
    
    write_csv_file(output_dir, 'journal.csv', df)


def write_trial_balance(data: dict) -> None:
    """Write trial_balance.csv (F-31)."""
    entries = data.get('journal', [])
    output_dir = data['output_dirs']['output_dir']
    
    accounts = {}
    for e in entries:
        for ac in [e.debit, e.credit]:
            if ac not in accounts:
                accounts[ac] = {'debit': 0.0, 'credit': 0.0}
            if ac == e.debit:
                accounts[ac]['debit'] = _round2(accounts[ac]['debit'] + e.amount)
            if ac == e.credit:
                accounts[ac]['credit'] = _round2(accounts[ac]['credit'] + e.amount)
    
    rows = []
    for ac in sorted(accounts.keys()):
        d = accounts[ac]['debit']
        c = accounts[ac]['credit']
        b = _round2(d - c)
        rows.append({
            'account': ac,
            'debit': f"{d:.2f}",
            'credit': f"{c:.2f}",
            'balance': f"{b:.2f}",
        })
    
    df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=['account', 'debit', 'credit', 'balance'])
    write_csv_file(output_dir, 'trial_balance.csv', df)


def write_closing(data: dict) -> None:
    """Write closing.json (F-32)."""
    entries = data.get('journal', [])
    config = data.get('config', {})
    year = config.get('year', 2026)
    
    income = 0.0
    expenses = 0.0
    account_balances = {}
    
    for e in entries:
        if e.credit == '3000':
            income += e.amount
        elif e.credit == '3200':
            income += e.amount
        elif e.debit == '2000':
            expenses += e.amount
        elif e.debit == '2100':
            expenses += e.amount
        elif e.debit == '3100':
            expenses += e.amount
        
        for ac in [e.debit, e.credit]:
            if ac not in account_balances:
                account_balances[ac] = 0.0
            if ac == e.debit:
                account_balances[ac] += e.amount
            else:
                account_balances[ac] -= e.amount
    
    income = _round2(income)
    expenses = _round2(expenses)
    result = _round2(income - expenses)
    
    balances = {}
    for ac, bal in sorted(account_balances.items()):
        if ac != '9100':  # Exclude the balancing account
            balances[ac] = _round2(bal)
    
    closing_data = {
        'year': year,
        'income': income,
        'expenses': expenses,
        'result': result,
        'balances': balances,
    }
    
    write_json_file(data['output_dirs']['output_dir'], 'closing.json', closing_data)
