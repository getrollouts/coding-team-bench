"""Returns handling (T08)."""
from __future__ import annotations

import math
import re
from collections import defaultdict

from clubadmin.data_types import BankLine, OpenItem, Allocation, Credit


def _round2(val):
    """Round to 2 decimals, half up (R-01)."""
    return math.floor(val * 100 + 0.5) / 100


def _r30_sort_key_alloc(a):
    """Sort key for allocation R-30 ordering."""
    kind_order = {
        'fee': 0,
        'event': 1,
        'return_fee': 2,
        'reminder_fee': 3,
        'credit': 4,
    }
    kind_val = kind_order.get(a.kind, 5)
    return (a.year, kind_val, a.date, '')


def process_returns(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    allocations: list[Allocation],
    credits: list[Credit],
    config: dict,
) -> tuple[list[OpenItem], list[Allocation], list[Credit]]:
    """Process returns (R-48).

    Returns (updated_open_items, updated_allocations, updated_credits).
    
    R-48: Returns are negative bank lines or CAMT with RvslInd=true that reference
    RETURN + booking_id of an earlier processed payment. They reverse allocations,
    remove credits, and add return_fee.
    """
    return_fee = config.get('return_fee', 5.0)
    
    # Build a set of booking_ids that have been processed (matched)
    processed_booking_ids = set()
    for bl in bank_lines:
        if bl.amount > 0 and not bl.is_return:
            processed_booking_ids.add(bl.booking_id)
    
    # Identify returns: negative bank lines or is_return that reference RETURN + booking_id
    return_lines = []
    for bl in bank_lines:
        if bl.is_return or bl.amount < 0:
            reference = bl.reference or ''
            match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
            if match:
                original_booking_id = match.group(1)
                if original_booking_id in processed_booking_ids:
                    return_lines.append((bl, original_booking_id))
    
    # Sort return lines by date, then booking_id
    return_lines.sort(key=lambda x: (x[0].date, x[0].booking_id))
    
    # Build a lookup for allocations by booking_id
    allocs_by_booking = defaultdict(list)
    for alloc in allocations:
        allocs_by_booking[alloc.booking_id].append(alloc)
    
    # Track which members were returned
    returned_members = set()
    
    # Collect allocations to remove (to avoid modifying list during iteration)
    allocations_to_remove = []
    
    # Track credits to remove: member_ids whose credits were created by returned payments
    credits_to_remove = set()
    
    for return_bl, original_booking_id in return_lines:
        original_allocs = allocs_by_booking.get(original_booking_id, [])
        
        for alloc in original_allocs:
            # Add back the amount to the open item
            for oi in open_items:
                if (oi.member_id == alloc.member_id and
                    oi.year == alloc.year and
                    oi.kind == alloc.kind):
                    if oi.amount_open < oi.amount_original:
                        oi.amount_open = _round2(oi.amount_open + alloc.amount)
                        if oi.amount_open > oi.amount_original:
                            oi.amount_open = oi.amount_original
                        break
            
            # If the allocation was a credit created by the returned payment,
            # mark the credit for removal (R-48: "any credit it created is removed")
            # Credit allocations from bank payments have booking_id != '' and kind == 'credit'
            if alloc.booking_id != '' and alloc.kind == 'credit':
                credits_to_remove.add(alloc.member_id)
            
            returned_members.add(alloc.member_id)
            allocations_to_remove.append(alloc)
        
        # Add return_fee as a new open item
        member_id = None
        if original_allocs:
            member_id = original_allocs[0].member_id
        
        if member_id is None:
            match = re.search(r'RETURN\s+\S+\s+(M\d+)', return_bl.reference or '')
            if match:
                member_id = match.group(1)
        
        if member_id is not None:
            existing = None
            for oi in open_items:
                if (oi.member_id == member_id and
                    oi.kind == 'return_fee' and
                    oi.year == int(return_bl.date[:4])):
                    existing = oi
                    break
            
            if existing is not None:
                existing.amount_original = _round2(existing.amount_original + return_fee)
                existing.amount_open = _round2(existing.amount_open + return_fee)
            else:
                open_items.append(OpenItem(
                    member_id=member_id,
                    year=int(return_bl.date[:4]),
                    kind='return_fee',
                    date=return_bl.date,
                    amount_original=return_fee,
                    amount_open=return_fee,
                ))
    
    # Remove credits that were created by returned payments
    if credits_to_remove:
        credits[:] = [c for c in credits if c.member_id not in credits_to_remove]
    
    # Remove the original allocations from the allocations list
    if allocations_to_remove:
        allocations[:] = [a for a in allocations if a not in allocations_to_remove]
    
    # Sort open items by R-30
    from clubadmin.open_items import _r30_sort_key
    open_items.sort(key=_r30_sort_key)
    
    # Sort allocations by date, booking_id, then R-30 order
    allocations.sort(key=lambda a: (a.date, a.booking_id, a.member_id, _r30_sort_key_alloc(a)))
    
    return allocations, open_items, credits
