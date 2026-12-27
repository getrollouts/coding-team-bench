"""Open items management module (T06)."""
from typing import List, Dict, Any
from decimal import Decimal, ROUND_HALF_UP

from clubadmin.data_types import OpenItem


def round_half_up(value: float) -> float:
    """Round a float to 2 decimals using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _get_year(config) -> int:
    """Get the year from config (handles both dict and dataclass)."""
    if isinstance(config, dict):
        return config.get('year', 2026)
    return getattr(config, 'year', 2026)


def _get_today(config) -> str:
    """Get the today date from config (handles both dict and dataclass)."""
    if isinstance(config, dict):
        return config.get('today', '')
    return getattr(config, 'today', '')


def _get_members_dict(members) -> Dict[str, Any]:
    """Build a member lookup dict from members list."""
    members_dict = {}
    for m in members:
        if isinstance(m, dict):
            members_dict[m.get('member_id', '')] = m
        else:
            members_dict[m.member_id] = m
    return members_dict


def _get_member_field(m, field: str, default=''):
    """Get a field from a member (dict or dataclass)."""
    if isinstance(m, dict):
        return m.get(field, default)
    return getattr(m, field, default)


def create_open_items(
    members: List[Dict[str, Any]],
    fees: List[Dict[str, Any]],
    open_items_prev: List[OpenItem],
    config: Dict[str, Any],
    events: List[Dict[str, Any]] = None,
    registrations: List[Dict[str, Any]] = None,
) -> List[OpenItem]:
    """Create open items from fees and previous open items."""
    year = _get_year(config)
    members_dict = _get_members_dict(members)

    items: List[OpenItem] = []

    # 1. Add previous year items from open_items_prev
    # These are dated 01-01 of their year
    for prev_item in open_items_prev:
        if prev_item.amount_open > 0:
            prev_date = f"{prev_item.year:04d}-01-01"
            items.append(OpenItem(
                member_id=prev_item.member_id,
                year=prev_item.year,
                kind=prev_item.kind,
                date=prev_date,
                amount_original=prev_item.amount_original,
                amount_open=prev_item.amount_open,
            ))

    # 2. Add current year fee items from fees
    for fee in fees:
        if isinstance(fee, dict):
            member_id = fee.get('member_id', '')
            fee_val = float(fee.get('fee', 0))
            fee_year = int(fee.get('year', year))
        else:
            member_id = fee.member_id
            fee_val = fee.fee
            fee_year = fee.year

        if fee_val > 0 and fee_year == year:
            member = members_dict.get(member_id, {})
            joined = _get_member_field(member, 'joined', '')

            year_start = f"{year:04d}-01-01"
            if joined and joined > year_start:
                fee_date = joined
            else:
                fee_date = year_start

            items.append(OpenItem(
                member_id=member_id,
                year=fee_year,
                kind='fee',
                date=fee_date,
                amount_original=round_half_up(fee_val),
                amount_open=round_half_up(fee_val),
            ))

    # 3. Add event fees if events data is provided
    if events and registrations:
        from clubadmin.events import process_events
        try:
            participants, summaries, event_items_list = process_events(
                events, registrations, members, config, _get_today(config)
            )
            for ei in event_items_list:
                if ei.get('amount', 0) > 0:
                    item_date = ei.get('event_date', '')
                    event_id = ei.get('event_id', '')
                    amount = round_half_up(ei.get('amount', 0))
                    item_year = int(item_date[:4]) if len(item_date) >= 4 else year
                    items.append(OpenItem(
                        member_id=ei['member_id'],
                        year=item_year,
                        kind='event',
                        date=item_date,
                        amount_original=amount,
                        amount_open=amount,
                        event_id=event_id,
                    ))
        except Exception:
            pass

    # 4. Sort by R-30
    def r30_sort_key(item: OpenItem) -> tuple:
        kind_order = {
            'fee': 0,
            'event': 1,
            'return_fee': 2,
            'reminder_fee': 3,
        }
        kind_rank = kind_order.get(item.kind, 99)
        event_id = getattr(item, 'event_id', '') or ''
        return (item.year, item.member_id, kind_rank, item.date, event_id)

    items.sort(key=r30_sort_key)

    return items
