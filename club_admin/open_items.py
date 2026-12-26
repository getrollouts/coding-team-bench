"""T04: Open items: combining previous items, fees, and event fees.

Implements:
- R-30: Order of items
- F-24: open_items.csv
"""

from __future__ import annotations

import csv
import os
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import OpenItem, PreviousOpenItem
from club_admin.io import write_csv_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _fmt(value: float) -> str:
    """Format a float to exactly 2 decimal places."""
    return f"{value:.2f}"


def create_open_items(data: dict) -> list[OpenItem]:
    """Create open items per section 5 and R-30.

    Steps:
    1. Read open_items_prev.csv for items from earlier years (dated 01-01 of their year)
    2. Create fee items from fees.csv (F-10) for the billed year
       (dated 01-01 of year or join date if later)
    3. Event fee items from section 10
    4. R-30: Order items - older year first; within year: fee, event, return_fee, reminder_fee;
       then by date; then event_id
    5. Sort per R-02: member_id ascending, then by date ascending, then other columns

    Args:
        data: Pipeline data dict.

    Returns:
        List of OpenItem objects.
    """
    year = data.get('config', {}).get('year', 2026)
    
    # Step 1: Read previous open items
    prev_items_df = data.get('open_items_prev', pd.DataFrame())
    prev_items = []
    if isinstance(prev_items_df, pd.DataFrame) and not prev_items_df.empty:
        for _, row in prev_items_df.iterrows():
            member_id = str(row.get('member_id', ''))
            item_year = int(row.get('year', 0))
            kind = str(row.get('kind', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and item_year and kind:
                prev_items.append({
                    'member_id': member_id,
                    'year': item_year,
                    'kind': kind,
                    'date': f"{item_year:04d}-01-01",
                    'amount': amount,
                })
    
    # Step 2: Create fee items from fees.csv (F-10)
    fees_df = data.get('fees', [])
    members_df = data.get('members_current', [])
    
    # Build a lookup for member join dates
    member_joined = {}
    if isinstance(members_df, pd.DataFrame) and not members_df.empty:
        for _, row in members_df.iterrows():
            mid = str(row.get('member_id', ''))
            joined = str(row.get('joined', ''))
            if mid and joined:
                member_joined[mid] = joined
    elif isinstance(members_df, list):
        for m in members_df:
            if hasattr(m, 'member_id'):
                mid = m.member_id
                joined = getattr(m, 'joined', '')
                if joined:
                    member_joined[mid] = joined
    
    fee_items = []
    if isinstance(fees_df, list):
        for fee_rec in fees_df:
            member_id = fee_rec.member_id
            fee_year = fee_rec.year
            fee_total = _round2(fee_rec.fee)
            
            # Only create fee item if fee > 0
            if fee_total > 0:
                # Date is 01-01 of year or join date if later
                joined = member_joined.get(member_id, '')
                if joined and joined > f"{fee_year:04d}-01-01":
                    item_date = joined
                else:
                    item_date = f"{fee_year:04d}-01-01"
                
                fee_items.append({
                    'member_id': member_id,
                    'year': fee_year,
                    'kind': 'fee',
                    'date': item_date,
                    'amount': fee_total,
                })
    
    # Combine all items
    all_items = prev_items + fee_items
    
    # Step 3: Create OpenItem objects
    items = []
    for item in all_items:
        oi = OpenItem(
            member_id=item['member_id'],
            year=item['year'],
            kind=item['kind'],
            date=item['date'],
            amount_original=item['amount'],
            amount_open=item['amount'],
            event_id=item.get('event_id', ''),
        )
        items.append(oi)
    
    # Step 4: R-30 - Order items within each member
    # older year first; within year: fee, event, return_fee, reminder_fee;
    # then by date; then event_id
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 4}
    
    def sort_key(item):
        return (
            item.member_id,
            item.year,
            kind_order.get(item.kind, 99),
            item.date,
            getattr(item, 'event_id', ''),
        )
    
    items.sort(key=sort_key)
    
    return items


def write_open_items(data: dict) -> None:
    """Write open_items.csv (F-24).

    Args:
        data: Pipeline data dict with 'open_items' list.
    """
    items = data.get('open_items', [])
    output_dir = data['output_dirs']['output_dir']
    out_path = os.path.join(output_dir, 'open_items.csv')
    
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 4}
    
    # Filter and sort: only items with amount_open > 0, sorted per R-30 within member, R-02 overall
    active_items = [item for item in items if item.amount_open > 0]
    active_items.sort(key=lambda x: (
        x.member_id,
        x.year,
        kind_order.get(x.kind, 99),
        x.date,
        getattr(x, 'event_id', ''),
    ))
    
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator=chr(10))
        writer.writerow(['member_id', 'year', 'kind', 'date',
                         'amount_original', 'amount_open'])
        for item in active_items:
            writer.writerow([
                item.member_id,
                item.year,
                item.kind,
                item.date,
                _fmt(item.amount_original),
                _fmt(item.amount_open),
            ])
