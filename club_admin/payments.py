"""T07: Payment allocation, credits, returns, and financial outputs.

Implements:
- R-46: Allocation
- R-47: Credits
- R-48: Returns
- F-20: allocations.csv
- F-21: unmatched.csv
- F-22: credits.csv
- F-23: owed.csv
- F-24: open_items.csv (updated with payment effects)
"""

from __future__ import annotations

import os
import csv
import re
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

import pandas as pd

from club_admin.datatypes import (
    Allocation, UnmatchedPayment, CreditRecord, OwedRecord, OpenItem,
)
from club_admin.io import write_csv_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _fmt(value: float) -> str:
    """Format a float to exactly 2 decimal places."""
    return f"{value:.2f}"


def allocate_payments(data: dict) -> None:
    """Allocate payments to open items per R-46.
    
    The matching module has already done the matching and allocation,
    modifying open_items in-place. We just need to collect the allocations
    and unmatched payments from the matching output.
    """
    matched = data.get("matched", {})
    open_items = data.get("open_items", [])

    if matched is None:
        return

    allocations = []
    unmatched = []
    credits = []

    # Collect allocations from matching
    matched_allocations = matched.get("allocations", [])
    for alloc in matched_allocations:
        if isinstance(alloc, dict):
            allocations.append({
                "booking_id": alloc.get("booking_id", ""),
                "date": alloc.get("date", ""),
                "member_id": alloc.get("member_id", ""),
                "rule": alloc.get("rule", ""),
                "item_year": alloc.get("item_year", 0),
                "item_kind": alloc.get("item_kind", ""),
                "amount": alloc.get("amount", 0.0),
            })

    # Collect unmatched
    matched_unmatched = matched.get("unmatched_payments", [])
    for u in matched_unmatched:
        if isinstance(u, dict):
            unmatched.append({
                "booking_id": u.get("booking_id", ""),
                "date": u.get("date", ""),
                "amount": u.get("amount", 0.0),
                "sender": u.get("sender", ""),
                "reference": u.get("reference", ""),
                "reason": u.get("reason", "no_match"),
            })

    # Collect credits from matching
    matched_credits = matched.get("credits", [])
    for c in matched_credits:
        if isinstance(c, dict):
            credits.append(c)

    # Append to existing allocations (e.g., from use_credits_before)
    existing_allocations = data.get("allocations", [])
    existing_allocations.extend(allocations)
    data["allocations"] = existing_allocations
    data["unmatched"] = unmatched
    data["credits"] = credits
    data["open_items"] = open_items


def use_credits(data: dict) -> None:
    """Use credits per R-47.
    
    Credits from credits_prev.csv are used:
    1. Before bank lines (date 01-01 of the year) to pay open items
    2. After all bank lines (date today) to pay open items
    
    Credits are never paid out. The total credit is used across both steps.
    """
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)
    today = config.get("today", f"{year:04d}-12-31")

    # Read credits from credits_prev.csv
    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    # Sort open items per member per R-30
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    # Use credits across both steps - total credit is used, not per step
    credit_date = f"{year:04d}-01-01"
    
    for member_id, credit_amount in credits_to_use:
        remaining_credit = credit_amount
        # Find open items for this member, sorted per R-30
        member_items = [(oi.year, kind_order.get(oi.kind, 99), oi.date, getattr(oi, 'event_id', ''), oi) 
                        for oi in open_items if oi.member_id == member_id]
        member_items.sort()
        
        for _, _, _, _, item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue

            pay_amount = _round2(min(remaining_credit, item.amount_open))

            allocations.append({
                "booking_id": "",
                "date": credit_date,
                "member_id": member_id,
                "rule": "R-47",
                "item_year": item.year,
                "item_kind": item.kind,
                "amount": pay_amount,
            })

            item.amount_open = _round2(item.amount_open - pay_amount)
            remaining_credit = _round2(remaining_credit - pay_amount)

    data["allocations"] = allocations
    data["open_items"] = open_items


def use_credits_before(data: dict) -> None:
    """Use credits before bank lines (R-47). Date 01-01 of year.
    
    This function uses credits from credits_prev.csv to pay open items.
    It tracks how much of each credit has been used in data["credit_usage"].
    """
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)

    # Read credits from credits_prev.csv
    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    # Track credit usage
    credit_usage = {}
    for member_id, amount in credits_to_use:
        credit_usage[member_id] = 0.0

    # Sort open items per member per R-30
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    credit_date = f"{year:04d}-01-01"
    
    for member_id, credit_amount in credits_to_use:
        already_used = credit_usage.get(member_id, 0.0)
        remaining_credit = _round2(credit_amount - already_used)
        if remaining_credit <= 0:
            continue
        
        # Find open items for this member, sorted per R-30
        member_items = [(oi.year, kind_order.get(oi.kind, 99), oi.date, getattr(oi, 'event_id', ''), oi) 
                        for oi in open_items if oi.member_id == member_id]
        member_items.sort()
        
        for _, _, _, _, item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue

            pay_amount = _round2(min(remaining_credit, item.amount_open))

            allocations.append({
                "booking_id": "",
                "date": credit_date,
                "member_id": member_id,
                "rule": "R-47",
                "item_year": item.year,
                "item_kind": item.kind,
                "amount": pay_amount,
            })

            item.amount_open = _round2(item.amount_open - pay_amount)
            remaining_credit = _round2(remaining_credit - pay_amount)
            credit_usage[member_id] = _round2(credit_usage.get(member_id, 0.0) + pay_amount)

    data["allocations"] = allocations
    data["open_items"] = open_items
    data["credit_usage"] = credit_usage


def use_credits_after(data: dict) -> None:
    """Use remaining credits after bank lines (R-47). Date today.
    
    This function only uses the remaining portion of credits that weren't
    used by use_credits_before.
    """
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)
    today = config.get("today", f"{year:04d}-12-31")

    # Read credits from credits_prev.csv
    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    # Get credit usage from before
    credit_usage = data.get("credit_usage", {})

    # Sort open items per member per R-30
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    credit_date = today
    
    for member_id, credit_amount in credits_to_use:
        already_used = credit_usage.get(member_id, 0.0)
        remaining_credit = _round2(credit_amount - already_used)
        if remaining_credit <= 0:
            continue
        
        # Find open items for this member, sorted per R-30
        member_items = [(oi.year, kind_order.get(oi.kind, 99), oi.date, getattr(oi, 'event_id', ''), oi) 
                        for oi in open_items if oi.member_id == member_id]
        member_items.sort()
        
        for _, _, _, _, item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue

            pay_amount = _round2(min(remaining_credit, item.amount_open))

            allocations.append({
                "booking_id": "",
                "date": credit_date,
                "member_id": member_id,
                "rule": "R-47",
                "item_year": item.year,
                "item_kind": item.kind,
                "amount": pay_amount,
            })

            item.amount_open = _round2(item.amount_open - pay_amount)
            remaining_credit = _round2(remaining_credit - pay_amount)
            credit_usage[member_id] = _round2(credit_usage.get(member_id, 0.0) + pay_amount)

    data["allocations"] = allocations
    data["open_items"] = open_items
    data["credit_usage"] = credit_usage


def process_returns(data: dict) -> None:
    """Process returns per R-48."""
    bank_lines = data.get("bank_lines", [])
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    unmatched = data.get("unmatched", [])
    config = data.get("config", {})

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    # Find return lines: negative bank lines or CAMT with RvslInd
    return_lines = []
    for line in bank_lines:
        if line.amount < 0 or getattr(line, 'is_return', False):
            return_lines.append(line)

    from club_admin.bank import _sort_key_booking_id
    return_lines.sort(key=lambda x: (x.date, _sort_key_booking_id(x.booking_id)))

    for return_line in return_lines:
        _handle_return_single(
            return_line, bank_lines, allocations, open_items,
            config, unmatched, kind_order
        )

    data["allocations"] = allocations
    data["unmatched"] = unmatched
    data["open_items"] = open_items


def _handle_return_single(return_line, bank_lines, allocations, open_items, config, unmatched, kind_order):
    """Handle a single return per R-48."""
    reference = return_line.reference or ""
    
    match = re.search(r"RETURN\s+(\S+)", reference)
    if not match:
        match = re.search(r"RETURN(\S+)", reference)
    
    if not match:
        return

    returned_booking_id = match.group(1).strip()

    # Check if this booking_id was already returned
    already_returned = False
    for a in allocations:
        if a.get("_returned") and a.get("_returned_booking_id") == returned_booking_id:
            already_returned = True
            break
    if already_returned:
        return

    # Find the returned payment's allocations
    returned_allocations = [a for a in allocations if a["booking_id"] == returned_booking_id]

    if not returned_allocations:
        # The returned payment was unmatched - only mark as returned, no fee
        for a in allocations:
            if a.get("_original_booking_id") == returned_booking_id:
                a["_returned"] = True
                a["_returned_booking_id"] = returned_booking_id
        return

    was_unmatched = all(a.get("_is_unmatched") for a in returned_allocations)

    if was_unmatched:
        for a in allocations:
            if a.get("_original_booking_id") == returned_booking_id:
                a["_returned"] = True
                a["_returned_booking_id"] = returned_booking_id
        return

    # Undo allocations: reverse amounts, add back to open items
    member_ids = set()
    for alloc in returned_allocations:
        member_ids.add(alloc["member_id"])
        # Find matching open item and add back the amount
        for item in open_items:
            if (item.member_id, item.year, item.kind) == (alloc["member_id"], alloc["item_year"], alloc["item_kind"]):
                item.amount_open = _round2(item.amount_open + alloc["amount"])
                break

        # Record the reversal allocation
        allocations.append({
            "booking_id": return_line.booking_id,
            "date": return_line.date,
            "member_id": alloc["member_id"],
            "rule": "R-48",
            "item_year": alloc["item_year"],
            "item_kind": alloc["item_kind"],
            "amount": -alloc["amount"],
            "_returned": True,
            "_returned_booking_id": returned_booking_id,
        })

        alloc["_returned"] = True
        alloc["_returned_booking_id"] = returned_booking_id

    # Remove credits created by the returned payment
    for alloc in returned_allocations:
        if alloc["item_kind"] == "credit":
            alloc["_returned"] = True
            alloc["_returned_booking_id"] = returned_booking_id

    # Add return_fee item for the member with lowest member_id
    if member_ids:
        lowest_member_id = min(member_ids)
        return_fee_amount = config.get("return_fee", 5)
        return_date = return_line.date
        return_year = int(return_date[:4]) if len(return_date) >= 4 else 2026

        # Create return_fee open item
        return_item = OpenItem(
            member_id=lowest_member_id,
            year=return_year,
            kind="return_fee",
            date=return_date,
            amount_original=return_fee_amount,
            amount_open=return_fee_amount,
        )
        open_items.append(return_item)

        allocations.append({
            "booking_id": return_line.booking_id,
            "date": return_line.date,
            "member_id": lowest_member_id,
            "rule": "R-48",
            "item_year": return_year,
            "item_kind": "return_fee",
            "amount": -return_fee_amount,
            "_returned": True,
            "_returned_booking_id": returned_booking_id,
        })


def write_allocations(data: dict) -> None:
    """Write allocations.csv (F-20)."""
    allocations = data.get("allocations", [])
    output_dir = data['output_dirs']['output_dir']

    if not allocations:
        df = pd.DataFrame(columns=['booking_id', 'date', 'member_id', 'rule',
                                   'item_year', 'item_kind', 'amount'])
    else:
        kind_order = {"fee": 0, "event": 1, "credit": 2, "return_fee": 3, "reminder_fee": 4}
        rows = []
        for a in allocations:
            # Skip allocations that have been returned
            if a.get("_returned"):
                continue
            rows.append({
                'booking_id': a.get("booking_id", ""),
                'date': a.get("date", ""),
                'member_id': a.get("member_id", ""),
                'rule': a.get("rule", ""),
                'item_year': a.get("item_year", 0),
                'item_kind': a.get("item_kind", ""),
                'amount': a.get("amount", 0.0),
                '_kind_order': kind_order.get(a.get("item_kind", ""), 99),
            })

        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values(
                by=['date', 'booking_id', 'member_id', 'item_year', '_kind_order', 'rule'],
                ascending=[True, True, True, True, True, True]
            )
            df = df.drop(columns=['_kind_order'])
            df['amount'] = df['amount'].apply(lambda x: _fmt(x))
            df['item_year'] = df['item_year'].astype(int)

    write_csv_file(output_dir, 'allocations.csv', df)


def write_unmatched(data: dict) -> None:
    """Write unmatched.csv (F-21)."""
    unmatched = data.get("unmatched", [])
    output_dir = data['output_dirs']['output_dir']

    if not unmatched:
        df = pd.DataFrame(columns=['booking_id', 'date', 'amount', 'sender',
                                   'reference', 'reason'])
    else:
        df = pd.DataFrame([
            {
                'booking_id': u.get("booking_id", ""),
                'date': u.get("date", ""),
                'amount': u.get("amount", 0.0),
                'sender': u.get("sender", ""),
                'reference': u.get("reference", ""),
                'reason': u.get("reason", "no_match"),
            }
            for u in unmatched
        ])
        df['amount'] = df['amount'].apply(lambda x: _fmt(x))

    write_csv_file(output_dir, 'unmatched.csv', df)


def write_credits(data: dict) -> None:
    """Write credits.csv (F-22)."""
    credits_list = data.get("credits", [])
    output_dir = data['output_dirs']['output_dir']

    credit_totals = defaultdict(float)
    for c in credits_list:
        if isinstance(c, dict):
            member_id = c.get("member_id", "")
            amount = c.get("amount", 0.0)
            if amount > 0:
                credit_totals[member_id] += amount

    credits = []
    for member_id, amount in sorted(credit_totals.items()):
        if amount > 0:
            credits.append({
                'member_id': member_id,
                'amount': _fmt(amount),
            })

    if not credits:
        df = pd.DataFrame(columns=['member_id', 'amount'])
    else:
        df = pd.DataFrame(credits)

    write_csv_file(output_dir, 'credits.csv', df)


def write_owed(data: dict) -> None:
    """Write owed.csv (F-23)."""
    open_items = data.get("open_items", [])
    output_dir = data['output_dirs']['output_dir']

    owed_totals = defaultdict(float)
    for item in open_items:
        if item.amount_open > 0:
            owed_totals[item.member_id] += item.amount_open

    owed = []
    for member_id, amount in sorted(owed_totals.items()):
        if amount > 0:
            owed.append({
                'member_id': member_id,
                'amount': _fmt(amount),
            })

    if not owed:
        df = pd.DataFrame(columns=['member_id', 'amount'])
    else:
        df = pd.DataFrame(owed)

    write_csv_file(output_dir, 'owed.csv', df)


def write_open_items(data: dict) -> None:
    """Write open_items.csv (F-24)."""
    open_items = data.get("open_items", [])
    output_dir = data['output_dirs']['output_dir']
    out_path = os.path.join(output_dir, 'open_items.csv')

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    active_items = [item for item in open_items if item.amount_open > 0]
    active_items.sort(key=lambda x: (
        x.member_id,
        x.year,
        kind_order.get(x.kind, 99),
        x.date,
        getattr(x, 'event_id', ''),
    ))

    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator=chr(10))
        writer.writerow(['member_id', 'year', 'kind', 'date',
                         'amount_original', 'amount_open'])
        for item in active_items:
            writer.writerow([
                item.member_id,
                item.year,
                item.kind,
                item.date,
                _fmt(item.amount_original),
                _fmt(item.amount_open),
            ])
