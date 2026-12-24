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
    bank_lines,
    open_items,
    allocations,
    credits,
    config,
    returned_booking_ids=None,
):
    """Process returns (R-48).

    R-48: Returns are negative bank lines or CAMT with RvslInd=true that reference
    RETURN + booking_id of an earlier processed payment. They reverse allocations,
    remove credits, and add return_fee.

    Returns:
        (open_items, allocations, credits, reversed_booking_ids)
        reversed_booking_ids is a set of original booking_ids that were reversed,
        including those that were unmatched (R-44).
    """
    return_fee = config.get('return_fee', 5.0)

    if returned_booking_ids is None:
        returned_booking_ids = set()

    # Build a lookup for allocations by booking_id
    allocs_by_booking = defaultdict(list)
    for alloc in allocations:
        allocs_by_booking[alloc.booking_id].append(alloc)

    # Build set of positive non-return booking_ids
    positive_booking_ids = set()
    for bl in bank_lines:
        if bl.amount > 0 and not bl.is_return:
            positive_booking_ids.add(bl.booking_id)

    # Identify returns: negative bank lines or is_return that reference RETURN + booking_id
    return_lines = []
    unknown_returns = []

    for bl in bank_lines:
        if bl.is_return or (bl.amount < 0 and bl.booking_id not in positive_booking_ids):
            reference = bl.reference or ''
            match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
            if match:
                original_booking_id = match.group(1)
                return_lines.append((bl, original_booking_id))
            else:
                unknown_returns.append(bl)

    # Sort return lines by date, then booking_id
    return_lines.sort(key=lambda x: (x[0].date, x[0].booking_id))

    # Track which original booking_ids were reversed (including unmatched)
    reversed_booking_ids = set()

    # Collect allocations to remove
    allocations_to_remove = []

    # Track credits to remove: member_id -> total credit amount to remove
    # This tracks the specific amounts, not just member_ids
    credits_to_remove = defaultdict(float)

    for return_bl, original_booking_id in return_lines:
        original_allocs = allocs_by_booking.get(original_booking_id, [])

        if not original_allocs:
            # The returned payment was unmatched
            # R-48: "only its booking is reversed, without fee"
            # Still mark it as reversed so it's excluded from unmatched.csv
            reversed_booking_ids.add(original_booking_id)
            continue

        # Track the members from the original allocations
        original_members = set()
        for alloc in original_allocs:
            original_members.add(alloc.member_id)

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
            # track the specific amount to remove for this member
            if alloc.kind == 'credit':
                credits_to_remove[alloc.member_id] = _round2(
                    credits_to_remove[alloc.member_id] + alloc.amount
                )

            allocations_to_remove.append(alloc)

        # Add return_fee as a new open item for the member with lowest member_id
        if original_members:
            member_id = min(original_members)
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

        # Mark the original booking as reversed
        reversed_booking_ids.add(original_booking_id)

    # Remove credits that were created by returned payments
    # R-48: "any credit it created is removed" - subtract the amount from the member's total
    if credits_to_remove:
        # First, aggregate all credits by member_id
        credits_by_member = defaultdict(float)
        for c in credits:
            credits_by_member[c.member_id] = _round2(
                credits_by_member[c.member_id] + c.amount
            )
        
        # Now subtract the amounts to remove
        new_credits = []
        for mid in sorted(credits_by_member.keys()):
            if mid in credits_to_remove:
                remaining = _round2(credits_by_member[mid] - credits_to_remove[mid])
                if remaining > 0:
                    new_credits.append(Credit(member_id=mid, amount=remaining))
            else:
                new_credits.append(Credit(member_id=mid, amount=credits_by_member[mid]))
        
        credits[:] = new_credits

    # Remove the original allocations from the allocations list
    if allocations_to_remove:
        allocations[:] = [a for a in allocations if a not in allocations_to_remove]

    # Sort open items by R-30
    from clubadmin.open_items import _r30_sort_key
    open_items.sort(key=_r30_sort_key)

    # Sort allocations by date, booking_id, then R-30 order
    allocations.sort(key=lambda a: (a.date, a.booking_id, a.member_id, _r30_sort_key_alloc(a)))

    return open_items, allocations, credits, reversed_booking_ids


def get_return_booking_ids(bank_lines):
    """Identify return bank lines and return_booking_ids.

    Returns:
        (return_booking_ids, unknown_return_lines)
    """
    processed_booking_ids = set()
    for bl in bank_lines:
        if bl.amount > 0 and not bl.is_return:
            processed_booking_ids.add(bl.booking_id)

    return_booking_ids = set()
    unknown_return_lines = []

    for bl in bank_lines:
        if bl.is_return or (bl.amount < 0 and bl.booking_id not in processed_booking_ids):
            reference = bl.reference or ''
            match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
            if match:
                original_booking_id = match.group(1)
                if original_booking_id in processed_booking_ids:
                    return_booking_ids.add(bl.booking_id)
                else:
                    unknown_return_lines.append(bl)
            else:
                unknown_return_lines.append(bl)

    return return_booking_ids, unknown_return_lines
