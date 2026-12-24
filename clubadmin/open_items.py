"""Open items management (T05)."""
from __future__ import annotations

import math
from collections import defaultdict

from clubadmin.data_types import OpenItem, Credit


def _round2(val):
    """Round to 2 decimals, half up (R-01)."""
    return math.floor(val * 100 + 0.5) / 100


def _get_member_id(m):
    """Get member_id from a member (dict or Member object)."""
    if isinstance(m, dict):
        return m['member_id']
    return m.member_id


def _get_joined(m):
    """Get joined date from a member (dict or Member object)."""
    if isinstance(m, dict):
        return m['joined']
    return m.joined


def _r30_sort_key(item):
    """Sort key for R-30 ordering.
    
    R-30: Within a member, items are ordered by year, then kind, then date.
    For cross-member sorting, we use member_id first.
    """
    kind_order = {
        'fee': 0,
        'event': 1,
        'return_fee': 2,
        'reminder_fee': 3,
    }
    kind_val = kind_order.get(item.kind, 4)
    return (item.year, kind_val, item.date, item.member_id, '')


def create_open_items(
    members: list[dict],
    fees: list[dict],
    open_items_prev: list[OpenItem],
    credits_prev: list[Credit],
    year: int,
) -> list[OpenItem]:
    """Create open items from previous items and current fees.

    Returns list of OpenItem objects sorted by R-30.
    Credits are NOT consumed here - they are consumed in allocate_payments (R-47).
    """
    member_joined = {}
    for m in members:
        member_joined[_get_member_id(m)] = _get_joined(m)

    items = []

    # 1. Add previous open items (dated 01-01 of their year)
    for oi in open_items_prev:
        if isinstance(oi, OpenItem):
            member_id = oi.member_id
            item_year = oi.year
            kind = oi.kind
            amount = oi.amount_original
            date = oi.date
        else:
            member_id = oi['member_id']
            item_year = int(oi['year'])
            kind = oi['kind']
            amount = float(oi['amount'])
            date = oi.get('date', f"{item_year}-01-01")

        items.append(OpenItem(
            member_id=member_id,
            year=item_year,
            kind=kind,
            date=date,
            amount_original=amount,
            amount_open=amount,
        ))

    # 2. Create new fee items from fees.csv (only if fee > 0)
    for fee in fees:
        if isinstance(fee, dict):
            member_id = fee['member_id']
            fee_year = int(fee['year'])
            fee_amount = float(fee['fee'])
        else:
            member_id = fee.member_id
            fee_year = fee.year
            fee_amount = fee.fee

        if fee_amount > 0:
            joined = member_joined.get(member_id, f"{year}-01-01")
            if joined > f"{year}-01-01":
                item_date = joined
            else:
                item_date = f"{year}-01-01"

            items.append(OpenItem(
                member_id=member_id,
                year=fee_year,
                kind='fee',
                date=item_date,
                amount_original=fee_amount,
                amount_open=fee_amount,
            ))

    # 3. Sort all items by R-30
    items.sort(key=lambda x: _r30_sort_key(x))

    return items
