"""Module T07: Open items and credit management.

Implements:
- compute_open_items: Section 5, R-30, R-47
"""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Credit, Event, EventParticipant, Fee, OpenItem, OpenItemPrev


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def compute_open_items(
    fees: list[Fee],
    open_items_prev: list[OpenItemPrev],
    credits_prev: list,
    events: list[Event],
    participants: list[EventParticipant],
    year: int,
    members: list | None = None,
) -> tuple[list[OpenItem], list[Credit], list]:
    """Create open items and apply previous credits (R-47).
    
    Returns:
        - open_items: list of OpenItem with amount_open after R-47 application
        - credits: remaining credits after R-47 application
        - r47_allocations: list of dicts with credit allocations made
    """
    all_items: list[dict] = []
    
    # 1. Add open items from previous years (open_items_prev.csv)
    for item in open_items_prev:
        all_items.append({
            'member_id': item.member_id,
            'year': item.year,
            'kind': item.kind,
            'date': f"{item.year}-01-01",
            'amount_original': item.amount,
            'amount_open': item.amount,
            'event_id': '',
        })
    
    # 2. Build a lookup of join dates from members
    join_dates = {}
    if members:
        for m in members:
            if m.member_id and m.joined:
                join_dates[m.member_id] = m.joined
    
    # 3. Add year fee items from F-10
    for fee in fees:
        if fee.fee > 0:
            # Use join date if later than 01-01 of the year
            join_date = join_dates.get(fee.member_id, '')
            if join_date and join_date > f"{year}-01-01":
                item_date = join_date
            else:
                item_date = f"{year}-01-01"
            all_items.append({
                'member_id': fee.member_id,
                'year': year,
                'kind': 'fee',
                'date': item_date,
                'amount_original': fee.fee,
                'amount_open': fee.fee,
                'event_id': '',
            })
    
    # 4. Add event fee items from participants (T06)
    for p in participants:
        if p.status in ('place', 'cancelled_late') and p.fee > 0 and p.member_id:
            all_items.append({
                'member_id': p.member_id,
                'year': year,
                'kind': 'event',
                'date': p.event_date[:10] if len(p.event_date) >= 10 else p.event_date,
                'amount_original': p.fee,
                'amount_open': p.fee,
                'event_id': p.event_id,
            })
    
    # 5. Sort items per R-30 within each member, then by member_id (R-02)
    # R-30: older year first; within year: fee, event, return_fee, reminder_fee;
    #        then by date; then event_id
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    
    def sort_key(item):
        return (
            item['member_id'],
            item['year'],
            kind_order.get(item['kind'], 99),
            item['date'],
            item.get('event_id', ''),
        )
    
    all_items.sort(key=sort_key)
    
    # 6. Apply R-47: use previous credits to reduce open items
    # Credits are applied in R-30 order to open items
    credit_by_member: dict[str, float] = defaultdict(float)
    for c in credits_prev:
        if hasattr(c, 'member_id'):
            credit_by_member[c.member_id] += c.amount
        elif isinstance(c, dict) and 'member_id' in c:
            credit_by_member[c['member_id']] += c.get('amount', 0)
    
    r47_allocations = []
    for item in all_items:
        member_id = item['member_id']
        if member_id in credit_by_member and credit_by_member[member_id] > 0 and item['amount_open'] > 0:
            credit_amount = min(credit_by_member[member_id], item['amount_open'])
            item['amount_open'] = round_amount(item['amount_open'] - credit_amount)
            credit_by_member[member_id] = round_amount(credit_by_member[member_id] - credit_amount)
            r47_allocations.append({
                'member_id': member_id,
                'item_year': item['year'],
                'item_kind': item['kind'],
                'amount': credit_amount,
            })
    
    # 7. Create OpenItem objects for all items (including those with amount_open = 0)
    open_items: list[OpenItem] = []
    for item in all_items:
        open_items.append(OpenItem(
            member_id=item['member_id'],
            year=item['year'],
            kind=item['kind'],
            date=item['date'],
            amount_original=item['amount_original'],
            amount_open=item['amount_open'],
        ))
    
    # 8. Remaining credits after R-47
    remaining_credits: list[Credit] = []
    for member_id, credit_amount in credit_by_member.items():
        if credit_amount > 0:
            remaining_credits.append(Credit(
                member_id=member_id,
                amount=round_amount(credit_amount),
            ))
    
    return open_items, remaining_credits, r47_allocations
