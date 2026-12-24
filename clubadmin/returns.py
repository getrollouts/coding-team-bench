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
    """Process returns (R-48)."""
    return_fee = config.get('return_fee', 5.0)

    if returned_booking_ids is None:
        returned_booking_ids = set()

    allocs_by_booking = defaultdict(list)
    for alloc in allocations:
        allocs_by_booking[alloc.booking_id].append(alloc)

    positive_booking_ids = set()
    for bl in bank_lines:
        if bl.amount > 0 and not bl.is_return:
            positive_booking_ids.add(bl.booking_id)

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

    return_lines.sort(key=lambda x: (x[0].date, x[0].booking_id))

    reversed_booking_ids = set()
    already_reversed_booking_ids = set()

    allocations_to_remove = []
    credits_to_remove = defaultdict(float)

    for return_bl, original_booking_id in return_lines:
        if original_booking_id in already_reversed_booking_ids:
            unknown_returns.append(return_bl)
            continue

        original_allocs = allocs_by_booking.get(original_booking_id, [])

        if not original_allocs:
            reversed_booking_ids.add(original_booking_id)
            already_reversed_booking_ids.add(original_booking_id)
            continue

        original_members = set()
        for alloc in original_allocs:
            original_members.add(alloc.member_id)

            for oi in open_items:
                if (oi.member_id == alloc.member_id and
                    oi.year == alloc.year and
                    oi.kind == alloc.kind):
                    if oi.amount_open < oi.amount_original:
                        oi.amount_open = _round2(oi.amount_open + alloc.amount)
                        if oi.amount_open > oi.amount_original:
                            oi.amount_open = oi.amount_original
                        break

            if alloc.kind == 'credit':
                credits_to_remove[alloc.member_id] = _round2(
                    credits_to_remove[alloc.member_id] + alloc.amount
                )

            allocations_to_remove.append(alloc)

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

        reversed_booking_ids.add(original_booking_id)
        already_reversed_booking_ids.add(original_booking_id)

    if credits_to_remove:
        credits_by_member = defaultdict(float)
        for c in credits:
            credits_by_member[c.member_id] = _round2(
                credits_by_member[c.member_id] + c.amount
            )

        new_credits = []
        for mid in sorted(credits_by_member.keys()):
            if mid in credits_to_remove:
                remaining = _round2(credits_by_member[mid] - credits_to_remove[mid])
                if remaining > 0:
                    new_credits.append(Credit(member_id=mid, amount=remaining))
            else:
                new_credits.append(Credit(member_id=mid, amount=credits_by_member[mid]))

        credits[:] = new_credits

    if allocations_to_remove:
        allocations[:] = [a for a in allocations if a not in allocations_to_remove]

    from clubadmin.open_items import _r30_sort_key
    open_items.sort(key=_r30_sort_key)

    allocations.sort(key=lambda a: (a.date, a.booking_id, a.member_id, _r30_sort_key_alloc(a)))

    return open_items, allocations, credits, reversed_booking_ids, unknown_returns


def get_return_booking_ids(bank_lines):
    """Identify return bank lines and return_booking_ids."""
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
