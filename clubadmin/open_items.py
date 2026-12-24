"""Open items management (T05)."""
from __future__ import annotations

from clubadmin.data_types import OpenItem, Credit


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
    
    Order: older year first; within a year: fee, event, return_fee, reminder_fee;
    then by date; then event_id.
    """
    kind_order = {
        'fee': 0,
        'event': 1,
        'return_fee': 2,
        'reminder_fee': 3,
    }
    kind_val = kind_order.get(item.kind, 4)
    # For event items, we also need to sort by event_id, but OpenItem doesn't have event_id
    # We'll use a placeholder (empty string)
    return (item.year, kind_val, item.date, '')


def create_open_items(
    members: list[dict],
    fees: list[dict],
    open_items_prev: list[OpenItem],
    credits_prev: list[Credit],
    year: int,
) -> list[OpenItem]:
    """Create open items from previous items and current fees.

    Returns list of OpenItem objects sorted by R-30.
    """
    # Build a lookup for member join dates
    member_joined = {}
    for m in members:
        member_joined[_get_member_id(m)] = _get_joined(m)

    # Build credits lookup: member_id -> total credit amount
    credit_map = {}
    for c in credits_prev:
        if isinstance(c, Credit):
            mid = c.member_id
            amt = c.amount
        else:
            mid = c['member_id']
            amt = c['amount']
        credit_map[mid] = credit_map.get(mid, 0) + amt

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
            # Date is 01-01 of the year or join date if later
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

    # 3. Apply credits from credits_prev.csv (R-47)
    # Credits are used before bank lines, to pay open items in R-30 order
    for member_id, credit_amount in credit_map.items():
        if credit_amount <= 0:
            continue
        # Find all open items for this member, sorted by R-30
        member_items = [oi for oi in items if oi.member_id == member_id]
        member_items.sort(key=lambda x: _r30_sort_key(x))

        remaining_credit = credit_amount
        for oi in member_items:
            if remaining_credit <= 0:
                break
            if oi.amount_open > 0:
                payment = min(remaining_credit, oi.amount_open)
                oi.amount_open -= payment
                remaining_credit -= payment

    # 4. Sort all items by R-30
    items.sort(key=lambda x: _r30_sort_key(x))

    return items
