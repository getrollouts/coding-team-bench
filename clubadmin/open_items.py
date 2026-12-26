"""Open items management for the club administration system.

Implements T06:
- T06: Create open items from previous years and fees
"""

from typing import List, Dict, Any, Optional
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP


def round_half_up(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    return float(Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def format_amount(value: float) -> str:
    """Format a float as a string with exactly two decimal places."""
    return "{:.2f}".format(value)


def create_open_items(members: List[Dict[str, str]], fees: List[Dict[str, str]],
                      open_items_prev: List[Dict[str, str]],
                      config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Create open items from previous years and current fees.

    R-30: Order items by older year first, within year by kind.

    Args:
        members: List of current member dictionaries.
        fees: List of fee dictionaries.
        open_items_prev: List of previous open items.
        config: Configuration dictionary.

    Returns:
        List of open item dictionaries with float amounts.
    """
    # Build a lookup for members by member_id
    members_by_id = {m['member_id']: m for m in members}

    items = []

    # 1. Create items from open_items_prev.csv
    # "Items from earlier years come from open_items_prev.csv and are dated 01-01 of their year"
    for item in open_items_prev:
        member_id = item['member_id']
        year = int(item['year'])
        kind = item['kind']
        amount = round_half_up(float(item['amount']))
        date = f"{year}-01-01"

        if amount > 0:
            items.append({
                'member_id': member_id,
                'year': year,
                'kind': kind,
                'date': date,
                'amount_original': amount,
                'amount_open': amount,
            })

    # 2. Create fee items from fees.csv
    # "The year fee (F-10, if > 0) is an item of kind fee for year, dated 01-01 of the year
    #  or the join date if later"
    for fee in fees:
        member_id = fee['member_id']
        year = int(fee['year'])
        fee_amount = round_half_up(float(fee['fee']))

        if fee_amount > 0:
            # Determine the date: 01-01 of year or join date if later
            joined = members_by_id.get(member_id, {}).get('joined', '')
            year_start = f"{year}-01-01"

            if joined and joined > year_start:
                date = joined
            else:
                date = year_start

            items.append({
                'member_id': member_id,
                'year': year,
                'kind': 'fee',
                'date': date,
                'amount_original': fee_amount,
                'amount_open': fee_amount,
            })

    # 3. Sort per R-30
    # "Items of a member are ordered: older year first; within a year fee, event, return_fee, reminder_fee;
    #  then by date; then event_id"
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}

    def sort_key(item):
        member_id = item['member_id']
        year = item['year']
        kind_idx = kind_order.get(item['kind'], 99)
        date = item['date']
        # For event_id sorting, we need to extract it for event items
        # The items from create_open_items don't have event_id, but payments module may add it
        event_id = item.get('event_id', '')
        return (member_id, year, kind_idx, date, event_id)

    items.sort(key=sort_key)

    # 4. Filter items with amount_open > 0
    items = [item for item in items if item['amount_open'] > 0]

    return items


def compute_owed(open_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Compute total owed amount per member.

    Args:
        open_items: List of open item dictionaries.

    Returns:
        List of owed dictionaries with member_id and amount (as float).
    """
    # Sum amount_open per member_id
    owed_by_member = defaultdict(float)
    for item in open_items:
        owed_by_member[item['member_id']] += item['amount_open']

    # Round each total
    result = []
    for member_id, total in owed_by_member.items():
        total = round_half_up(total)
        if total > 0:
            result.append({
                'member_id': member_id,
                'amount': total,
            })

    # Sort by member_id
    result.sort(key=lambda x: x['member_id'])

    return result


def add_event_items(open_items: List[Dict[str, Any]], event_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Add event fee items to the open items list.

    Args:
        open_items: Existing open items list.
        event_items: New event fee items to add.

    Returns:
        Updated open items list.
    """
    for item in event_items:
        open_items.append(item)

    # Re-sort per R-30
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}

    def sort_key(item):
        member_id = item['member_id']
        year = item['year']
        kind_idx = kind_order.get(item['kind'], 99)
        date = item['date']
        event_id = item.get('event_id', '')
        return (member_id, year, kind_idx, date, event_id)

    open_items.sort(key=sort_key)

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def add_reminder_items(open_items: List[Dict[str, Any]], reminder_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Add reminder fee items to the open items list.

    Args:
        open_items: Existing open items list.
        reminder_items: New reminder fee items to add.

    Returns:
        Updated open items list.
    """
    for item in reminder_items:
        open_items.append(item)

    # Re-sort per R-30
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}

    def sort_key(item):
        member_id = item['member_id']
        year = item['year']
        kind_idx = kind_order.get(item['kind'], 99)
        date = item['date']
        event_id = item.get('event_id', '')
        return (member_id, year, kind_idx, date, event_id)

    open_items.sort(key=sort_key)

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def add_return_items(open_items: List[Dict[str, Any]], return_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Add return fee items to the open items list.

    Args:
        open_items: Existing open items list.
        return_items: New return fee items to add.

    Returns:
        Updated open items list.
    """
    for item in return_items:
        open_items.append(item)

    # Re-sort per R-30
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}

    def sort_key(item):
        member_id = item['member_id']
        year = item['year']
        kind_idx = kind_order.get(item['kind'], 99)
        date = item['date']
        event_id = item.get('event_id', '')
        return (member_id, year, kind_idx, date, event_id)

    open_items.sort(key=sort_key)

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def apply_allocations(open_items: List[Dict[str, Any]], allocations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Apply payment allocations to reduce open items.

    Each allocation reduces the amount_open of the corresponding open item.
    Allocations are applied in R-30 order (same order as open items).

    Args:
        open_items: List of open item dictionaries.
        allocations: List of allocation dictionaries.

    Returns:
        Updated open items list.
    """
    # Apply each allocation
    for alloc in allocations:
        member_id = alloc['member_id']
        item_year = alloc['item_year']
        item_kind = alloc['item_kind']
        alloc_amount = float(alloc['amount'])

        # Find matching open items and reduce amount_open
        for item in open_items:
            if (item['member_id'] == member_id and
                item['year'] == item_year and
                item['kind'] == item_kind):
                # Reduce amount_open by allocation amount
                item['amount_open'] = round_half_up(item['amount_open'] - alloc_amount)
                if item['amount_open'] <= 0:
                    item['amount_open'] = 0.0

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def apply_credits(open_items: List[Dict[str, Any]], credits_prev: List[Dict[str, str]],
                  year: int) -> List[Dict[str, Any]]:
    """Apply previous credits to open items (R-47).

    Credits are used before bank lines (date 01-01 of the year) to pay
    the member's open items (R-30 order).

    Args:
        open_items: List of open item dictionaries.
        credits_prev: List of previous credits from credits_prev.csv.
        year: The billed year.

    Returns:
        Updated open items list.
    """
    # Build a lookup of credits by member_id
    credits_by_member = defaultdict(float)
    for credit in credits_prev:
        member_id = credit['member_id']
        amount = round_half_up(float(credit['amount']))
        credits_by_member[member_id] += amount

    # Apply credits to open items
    for item in open_items:
        member_id = item['member_id']
        if member_id in credits_by_member and credits_by_member[member_id] > 0:
            credit_amount = credits_by_member[member_id]
            item['amount_open'] = round_half_up(item['amount_open'] - credit_amount)
            if item['amount_open'] <= 0:
                item['amount_open'] = 0.0
            credits_by_member[member_id] = 0.0  # Credit used up

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def apply_returns(open_items: List[Dict[str, Any]], return_allocations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Apply return allocations to restore open items (R-48).

    Args:
        open_items: List of open item dictionaries.
        return_allocations: List of return allocation dictionaries (negative amounts).

    Returns:
        Updated open items list.
    """
    # Apply each return allocation (negative amount means restore)
    for alloc in return_allocations:
        member_id = alloc['member_id']
        item_year = alloc['item_year']
        item_kind = alloc['item_kind']
        alloc_amount = float(alloc['amount'])  # This is negative for returns

        # Find matching open items and restore amount_open
        for item in open_items:
            if (item['member_id'] == member_id and
                item['year'] == item_year and
                item['kind'] == item_kind):
                # Restore amount_open by adding back the returned amount
                item['amount_open'] = round_half_up(item['amount_open'] - alloc_amount)

    # Filter items with amount_open > 0
    open_items = [item for item in open_items if item['amount_open'] > 0]

    return open_items


def format_open_items_for_output(open_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Format open items for CSV output, converting float amounts to formatted strings."""
    formatted = []
    for item in open_items:
        formatted.append({
            'member_id': item['member_id'],
            'year': item['year'],
            'kind': item['kind'],
            'date': item['date'],
            'amount_original': format_amount(item['amount_original']),
            'amount_open': format_amount(item['amount_open']),
        })
    return formatted


def format_owed_for_output(owed: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Format owed for CSV output, converting float amounts to formatted strings."""
    formatted = []
    for item in owed:
        formatted.append({
            'member_id': item['member_id'],
            'amount': format_amount(item['amount']),
        })
    return formatted
