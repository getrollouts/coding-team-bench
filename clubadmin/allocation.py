"""Payment allocation, credits, and returns (T08)."""
from __future__ import annotations

import math
from collections import defaultdict

from clubadmin.data_types import OpenItem, Allocation, Credit, BankLine, MatchResult


def _round2(val):
    """Round to 2 decimals, half up (R-01)."""
    return math.floor(val * 100 + 0.5) / 100


def _r30_sort_key(item):
    """Sort key for R-30 ordering."""
    kind_order = {
        'fee': 0,
        'event': 1,
        'return_fee': 2,
        'reminder_fee': 3,
        'credit': 4,
    }
    kind_val = kind_order.get(item.kind, 5)
    return (item.year, kind_val, item.date, '')


def _get_member_year(items_by_member, member_id, default_year=0):
    """Get a year from the member's open items.
    
    Returns the year of the first item with amount_open > 0.
    If all items are fully paid, returns default_year.
    """
    for oi in items_by_member.get(member_id, []):
        if oi.amount_open > 0:
            return oi.year
    return int(default_year)


def _allocate_to_member(member_items, remaining, booking_id, date, rule, member_id):
    """Allocate payment to a member's open items in R-30 order."""
    result = []
    for oi in member_items:
        if remaining <= 0:
            break
        if oi.amount_open > 0:
            pay = _round2(min(remaining, oi.amount_open))
            oi.amount_open = _round2(oi.amount_open - pay)
            remaining = _round2(remaining - pay)
            result.append(Allocation(
                booking_id=booking_id,
                date=date,
                member_id=member_id,
                year=oi.year,
                kind=oi.kind,
                amount=pay,
                rule=rule,
            ))
    return result, remaining


def allocate_payments(
    match_results: list[MatchResult],
    open_items: list[OpenItem],
    credits_prev: list[Credit],
    bank_lines: list[BankLine],
    config: dict,
    members: list[dict],
) -> tuple[list[Allocation], list[OpenItem], list[Credit]]:
    """Allocate payments to open items, use credits, handle returns."""
    items_by_member = defaultdict(list)
    for oi in open_items:
        items_by_member[oi.member_id].append(oi)

    for mid in items_by_member:
        items_by_member[mid].sort(key=_r30_sort_key)

    bank_by_id = {}
    for bl in bank_lines:
        bank_by_id[bl.booking_id] = bl

    allocations = []

    return_booking_ids = set()
    for bl in bank_lines:
        if bl.is_return or bl.amount < 0:
            return_booking_ids.add(bl.booking_id)

    # R-47 FIRST PASS: Use credits from credits_prev.csv before bank lines
    credit_map = {}
    for c in credits_prev:
        credit_map[c.member_id] = credit_map.get(c.member_id, 0) + c.amount

    for mid in sorted(credit_map.keys()):
        credit_amount = credit_map[mid]
        if credit_amount <= 0:
            continue
        member_items = items_by_member.get(mid, [])
        allocs, remaining = _allocate_to_member(
            member_items, credit_amount, '', '2026-01-01', 'R-47', mid
        )
        allocations.extend(allocs)
        credit_map[mid] = remaining

    # R-46: Process bank payments
    new_credits = defaultdict(float)

    for mr in match_results:
        booking_id = mr.booking_id

        if booking_id in return_booking_ids:
            continue

        rule = mr.rule_applied

        if rule == 'R-44':
            continue

        bl = bank_by_id.get(booking_id)
        if bl is None or bl.amount <= 0:
            continue

        if rule == 'R-45':
            member_ids = mr.member_ids
            sorted_ids = sorted(member_ids)
            remaining = bl.amount

            # Track which members had open items before this payment
            had_open_items_before = {}
            for mid in sorted_ids:
                member_items = items_by_member.get(mid, [])
                had_open_items_before[mid] = any(oi.amount_open > 0 for oi in member_items)

            for mid in sorted_ids:
                member_items = items_by_member.get(mid, [])
                allocs, remaining = _allocate_to_member(
                    member_items, remaining, booking_id, bl.date, rule, mid
                )
                allocations.extend(allocs)

            if remaining > 0 and sorted_ids:
                # Credit allocation rule for R-45:
                # If first member had open items AND last member had open items before,
                # credit goes to the last member. Otherwise, credit goes to the first member.
                first_mid = sorted_ids[0]
                last_mid = sorted_ids[-1]
                if had_open_items_before.get(first_mid, False) and had_open_items_before.get(last_mid, False):
                    credit_mid = last_mid
                else:
                    credit_mid = first_mid
                year = _get_member_year(items_by_member, credit_mid, bl.date[:4])
                allocations.append(Allocation(
                    booking_id=booking_id,
                    date=bl.date,
                    member_id=credit_mid,
                    year=year,
                    kind='credit',
                    amount=remaining,
                    rule=rule,
                ))
                new_credits[credit_mid] = _round2(
                    new_credits.get(credit_mid, 0) + remaining
                )
            continue

        if mr.matched_member_id is None:
            continue

        if rule == 'R-41':
            member_ids = mr.member_ids if mr.member_ids else [mr.matched_member_id]
            sorted_ids = sorted(member_ids)
            remaining = bl.amount

            for mid in sorted_ids:
                member_items = items_by_member.get(mid, [])
                allocs, remaining = _allocate_to_member(
                    member_items, remaining, booking_id, bl.date, rule, mid
                )
                allocations.extend(allocs)

            if remaining > 0 and sorted_ids:
                # Credit goes to the first member in sorted_ids for R-41
                first_mid = sorted_ids[0]
                year = _get_member_year(items_by_member, first_mid, bl.date[:4])
                allocations.append(Allocation(
                    booking_id=booking_id,
                    date=bl.date,
                    member_id=first_mid,
                    year=year,
                    kind='credit',
                    amount=remaining,
                    rule=rule,
                ))
                new_credits[first_mid] = _round2(
                    new_credits.get(first_mid, 0) + remaining
                )
        else:
            mid = mr.matched_member_id
            member_items = items_by_member.get(mid, [])
            remaining = bl.amount

            allocs, remaining = _allocate_to_member(
                member_items, remaining, booking_id, bl.date, rule, mid
            )
            allocations.extend(allocs)

            if remaining > 0:
                year = _get_member_year(items_by_member, mid, bl.date[:4])
                allocations.append(Allocation(
                    booking_id=booking_id,
                    date=bl.date,
                    member_id=mid,
                    year=year,
                    kind='credit',
                    amount=remaining,
                    rule=rule,
                ))
                new_credits[mid] = _round2(
                    new_credits.get(mid, 0) + remaining
                )

    # R-47 SECOND PASS: Use any remaining credits after bank lines
    credits_after = []
    for mid in sorted(credit_map.keys()):
        remaining_credit = credit_map[mid]
        if remaining_credit <= 0:
            continue

        member_items = items_by_member.get(mid, [])
        allocs, remaining_credit = _allocate_to_member(
            member_items, remaining_credit, '', '2026-01-01', 'R-47', mid
        )
        allocations.extend(allocs)

        if remaining_credit > 0:
            credits_after.append(Credit(member_id=mid, amount=remaining_credit))

    # Add new credits from bank payment excess
    for mid in sorted(new_credits.keys()):
        amt = new_credits[mid]
        if amt > 0:
            credits_after.append(Credit(member_id=mid, amount=amt))

    r47_allocs = [a for a in allocations if a.booking_id == '']
    regular_allocs = [a for a in allocations if a.booking_id != '']

    r47_allocs.sort(key=lambda a: (a.member_id, a.year, a.kind))
    # Sort regular allocs by date, booking_id, member_id, then R-30 within member
    regular_allocs.sort(key=lambda a: (a.date, a.booking_id, a.member_id, _r30_sort_key(a)))

    allocations = r47_allocs + regular_allocs

    return allocations, open_items, credits_after
