"""Open items management (T05 - R-30)."""
from __future__ import annotations
from decimal import Decimal
from .data_types import OpenItem, FeeRecord, Member


def build_open_items(
    open_items_prev: list[OpenItem],
    fees: list[FeeRecord],
    members: list[Member],
) -> list[OpenItem]:
    """Build open items from previous items and fees (R-30).

    Args:
        open_items_prev: Previous year open items from open_items_prev.csv.
        fees: Fee records from F-10.
        members: Current members (after applying changes).

    Returns:
        List of OpenItem objects ordered per R-30.
    """
    items = []

    # 1. Items from open_items_prev.csv
    # Each item is dated 01-01 of their year, with the amount from the CSV
    for item in open_items_prev:
        items.append(OpenItem(
            member_id=item.member_id,
            year=item.year,
            kind=item.kind,
            date=f"{item.year}-01-01",
            amount_original=item.amount_original,
            amount_open=item.amount_original,
            event_id=item.event_id,
        ))

    # 2. Year fee items from F-10 (kind='fee')
    # Dated 01-01 of the year or the join date if later
    members_map = {m.member_id: m for m in members}
    for fee in fees:
        if fee.fee > 0:
            member = members_map.get(fee.member_id)
            if member:
                join_date = member.joined
            else:
                join_date = "0001-01-01"
            fee_date = join_date if join_date > f"{fee.year}-01-01" else f"{fee.year}-01-01"
            items.append(OpenItem(
                member_id=fee.member_id,
                year=fee.year,
                kind="fee",
                date=fee_date,
                amount_original=fee.fee,
                amount_open=fee.fee,
                event_id="",
            ))

    # 3. Sort per R-30: member_id, older year first, within year:
    #    fee, event, return_fee, reminder_fee; then by date; then event_id
    items.sort(key=lambda x: (x.member_id, x.year, _item_sort_key(x.kind), x.date, x.event_id))
    return items


def _item_sort_key(kind: str) -> int:
    """Sort key for open item kinds (R-30).

    Order: fee=0, event=1, return_fee=2, reminder_fee=3
    """
    order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    return order.get(kind, 99)


def sort_open_items(items: list[OpenItem]) -> list[OpenItem]:
    """Sort open items per R-30: member_id, older year first, within year:
    fee, event, return_fee, reminder_fee; then by date; then event_id."""
    items.sort(key=lambda x: (x.member_id, x.year, _item_sort_key(x.kind), x.date, x.event_id))
    return items
