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


def create_open_items(members: List[Dict[str, str]], fees: List[Dict[str, str]],
                      open_items_prev: List[Dict[str, str]],
                      config: Dict[str, Any]) -> List[Dict[str, str]]:
    """Create open items from previous years and current fees.

    R-30: Order items by older year first, within year by kind.

    Args:
        members: List of current member dictionaries.
        fees: List of fee dictionaries.
        open_items_prev: List of previous open items.
        config: Configuration dictionary.

    Returns:
        List of open item dictionaries.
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


def compute_owed(open_items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Compute total owed amount per member.

    Args:
        open_items: List of open item dictionaries.

    Returns:
        List of owed dictionaries with member_id and amount.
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
