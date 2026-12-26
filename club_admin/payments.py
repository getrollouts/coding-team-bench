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
    """Collect allocations, unmatched, and credits from matching.
    
    The matching module has already done the matching and allocation,
    modifying open_items in-place and appending to data["allocations"].
    We just need to make the data available under the expected keys.
    """
    matched = data.get("matched", {})
    open_items = data.get("open_items", [])

    if matched is None:
        if "allocations" not in data:
            data["allocations"] = []
        if "unmatched" not in data:
            data["unmatched"] = []
        if "credits" not in data:
            data["credits"] = []
        return

    # matching.match_payments already appends allocations to data["allocations"]
    # If data["allocations"] already exists (e.g., from use_credits_before), keep it
    if "allocations" not in data:
        data["allocations"] = matched.get("allocations", [])
    data["unmatched"] = matched.get("unmatched_payments", [])
    data["credits"] = matched.get("credits", [])
    data["open_items"] = open_items


def use_credits(data: dict) -> None:
    """Use credits per R-47.
    
    Credits from credits_prev.csv are used to pay open items.
    Credits are never paid out.
    """
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)

    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}
    credit_date = f"{year:04d}-01-01"
    
    for member_id, credit_amount in credits_to_use:
        remaining_credit = credit_amount
        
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
    """Use credits before bank lines (R-47). Date 01-01 of year."""
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)

    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    credit_usage = {}
    for member_id, amount in credits_to_use:
        credit_usage[member_id] = 0.0

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}
    credit_date = f"{year:04d}-01-01"
    
    for member_id, credit_amount in credits_to_use:
        already_used = credit_usage.get(member_id, 0.0)
        remaining_credit = _round2(credit_amount - already_used)
        if remaining_credit <= 0:
            continue
        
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
    """Use remaining credits after bank lines (R-47). Date today."""
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    config = data.get("config", {})
    year = config.get("year", 2026)
    today = config.get("today", f"{year:04d}-12-31")

    credits_to_use = []
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            amount = _round2(float(row.get('amount', 0)))
            if member_id and amount > 0:
                credits_to_use.append((member_id, amount))

    credits_to_use.sort(key=lambda x: x[0])

    credit_usage = data.get("credit_usage", {})

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}
    credit_date = today
    
    for member_id, credit_amount in credits_to_use:
        already_used = credit_usage.get(member_id, 0.0)
        remaining_credit = _round2(credit_amount - already_used)
        if remaining_credit <= 0:
            continue
        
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


def _item_key(item) -> tuple:
    """Create a unique key for an OpenItem to identify it precisely."""
    return (item.member_id, item.year, item.kind, item.date, getattr(item, 'event_id', ''))


def process_returns(data: dict) -> None:
    """Process returns per R-48.
    
    A return is a negative bank line, or a CAMT entry with RvslInd=true.
    Returns reverse the original payment allocations and add a return_fee.
    For donations, the donation is removed from F-25 and no return fee is charged.
    
    The matching module has already identified returns and marked allocations.
    This function uses that info to undo allocations and add return_fee.
    """
    allocations = data.get("allocations", [])
    open_items = data.get("open_items", [])
    config = data.get("config", {})
    unmatched = data.get("unmatched", [])
    donations = data.get("donations", [])

    # Track which booking_ids have already been PROCESSED (not just marked)
    # Use a sentinel value to detect processed returns
    processed_returns = set()
    for a in allocations:
        if a.get("_is_return_processed"):
            processed_returns.add(a.get("_returned_booking_id", ""))

    # Track donation returns for bookkeeping
    return_donations = data.get("return_donations", [])

    # Process returns from matching module's stored info
    returns_info = config.get("_returns", [])
    for ret_info in returns_info:
        returned_booking_id = ret_info["returned_booking_id"]
        return_line = ret_info["return_line"]
        returned_allocations = ret_info["returned_allocations"]
        member_ids = ret_info["member_ids"]

        # Check if already processed (not just marked)
        if returned_booking_id in processed_returns:
            # This return was already processed - if it was a donation return,
            # the donation has already been removed, so this is an unknown return
            if ret_info.get("is_donation"):
                unmatched.append({
                    "booking_id": return_line.booking_id,
                    "date": return_line.date,
                    "amount": return_line.amount,
                    "sender": return_line.sender or "",
                    "reference": return_line.reference or "",
                    "reason": "unknown_return",
                })
            continue

        # Check if it was a donation (no allocations to member items)
        is_donation = ret_info.get("is_donation", all(a.get("_is_unmatched") or a.get("_is_donation") for a in returned_allocations))

        if is_donation:
            # Donation return: remove from donations list, no return_fee
            for d in donations:
                if d["booking_id"] == returned_booking_id:
                    donations.remove(d)
                    return_donations.append({
                        "return_booking_id": return_line.booking_id,
                        "returned_booking_id": returned_booking_id,
                        "amount": d["amount"],
                        "date": return_line.date,
                    })
                    break
            for a in returned_allocations:
                a["_returned"] = True
                a["_returned_booking_id"] = returned_booking_id
                a["_is_return_processed"] = True
            processed_returns.add(returned_booking_id)
            continue

        # Regular payment return: undo allocations and add return_fee
        _handle_regular_return(returned_booking_id, return_line, returned_allocations, open_items, config, allocations, return_donations, processed_returns)

    data["allocations"] = allocations
    data["open_items"] = open_items
    data["unmatched"] = unmatched
    data["donations"] = donations
    data["return_donations"] = return_donations


def _handle_regular_return(returned_booking_id, return_line, returned_allocations, open_items, config, allocations, return_donations, processed_returns):
    """Handle a regular payment return (not a donation)."""
    from club_admin.datatypes import OpenItem

    # Undo the allocations: restore amounts to the SPECIFIC open items that were paid
    member_ids = set()
    for alloc in returned_allocations:
        member_ids.add(alloc["member_id"])

        # Find the specific open item that was paid by this allocation
        target_key = (alloc["member_id"], alloc["item_year"], alloc["item_kind"])
        restored = False

        for item in open_items:
            if (item.member_id, item.year, item.kind) == target_key:
                # Check if restoring makes sense: the item must have been paid
                # by this allocation. We check if amount_open + alloc_amount <= amount_original
                expected_open = _round2(item.amount_open + alloc["amount"])
                if expected_open <= item.amount_original:
                    item.amount_open = expected_open
                    restored = True
                    break

        if not restored:
            # Fallback: find the first matching item with amount_open == 0 (fully paid)
            for item in open_items:
                if (item.member_id, item.year, item.kind) == target_key:
                    if item.amount_open == 0.0:
                        item.amount_open = _round2(item.amount_open + alloc["amount"])
                        restored = True
                        break

        if not restored:
            # Last resort: find the first matching item
            for item in open_items:
                if (item.member_id, item.year, item.kind) == target_key:
                    item.amount_open = _round2(item.amount_open + alloc["amount"])
                    restored = True
                    break

        # Mark the original allocation as returned
        alloc["_returned"] = True
        alloc["_returned_booking_id"] = returned_booking_id

        # Add a negative allocation for the return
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

    # Handle credit allocations - remove credit if any
    for alloc in returned_allocations:
        if alloc.get("item_kind") == "credit":
            alloc["_returned"] = True
            alloc["_returned_booking_id"] = returned_booking_id

    # Add return_fee for the lowest member_id
    if member_ids:
        lowest_member_id = min(member_ids)
        return_fee_amount = config.get("return_fee", 5)
        return_date = return_line.date
        return_year = int(return_date[:4]) if len(return_date) >= 4 else 2026

        return_item = OpenItem(
            member_id=lowest_member_id,
            year=return_year,
            kind="return_fee",
            date=return_date,
            amount_original=return_fee_amount,
            amount_open=return_fee_amount,
        )
        open_items.append(return_item)

    # Mark all allocations as processed
    for a in returned_allocations:
        a["_is_return_processed"] = True
    processed_returns.add(returned_booking_id)



def _handle_return_single(return_line, allocations, open_items, config, returned_booking_ids, unmatched, donations=None, return_donations=None):
    """Handle a single return per R-48.
    
    Args:
        return_line: The BankLine representing the return
        allocations: List of allocation dicts (modified in-place)
        open_items: List of OpenItem objects (modified in-place)
        config: Configuration dict
        returned_booking_ids: Set of already-returned booking IDs
        unmatched: List of unmatched payment dicts
        donations: List of donation dicts (modified in-place for donation returns)
        return_donations: List to track donation returns for bookkeeping
    """
    reference = return_line.reference or ""
    
    match = re.search(r"RETURN\s+(\S+)", reference)
    if not match:
        match = re.search(r"RETURN(\S+)", reference)
    
    if not match:
        return

    returned_booking_id = match.group(1).strip()

    # Check if already returned
    if returned_booking_id in returned_booking_ids:
        return

    # Check if it's a donation return first
    if donations is not None:
        donation_found = None
        for d in donations:
            if d["booking_id"] == returned_booking_id:
                donation_found = d
                break
        if donation_found is not None:
            # Remove donation from the list
            donations.remove(donation_found)
            # Track for bookkeeping
            if return_donations is not None:
                return_donations.append({
                    "return_booking_id": return_line.booking_id,
                    "returned_booking_id": returned_booking_id,
                    "amount": donation_found["amount"],
                    "date": return_line.date,
                })
            returned_booking_ids.add(returned_booking_id)
            return

    # Find the returned payment's allocations
    returned_allocations = [a for a in allocations if a["booking_id"] == returned_booking_id]

    if not returned_allocations:
        # Check if it was an unmatched payment (has _is_unmatched flag)
        unmatched_found = False
        for a in list(allocations):
            if a.get("_original_booking_id") == returned_booking_id:
                a["_returned"] = True
                a["_returned_booking_id"] = returned_booking_id
                unmatched_found = True
        
        if not unmatched_found:
            # Unknown return - mark as unmatched
            unmatched.append({
                "booking_id": return_line.booking_id,
                "date": return_line.date,
                "amount": return_line.amount,
                "sender": return_line.sender or "",
                "reference": reference,
                "reason": "unknown_return",
            })
        returned_booking_ids.add(returned_booking_id)
        return

    # Check if all allocations were for unmatched payments
    was_unmatched = all(a.get("_is_unmatched") for a in returned_allocations)

    if was_unmatched:
        # Only reverse booking, no fee
        for a in returned_allocations:
            a["_returned"] = True
            a["_returned_booking_id"] = returned_booking_id
        returned_booking_ids.add(returned_booking_id)
        return

    # Undo the allocations: restore amounts to the SPECIFIC open items that were paid
    member_ids = set()
    for alloc in returned_allocations:
        member_ids.add(alloc["member_id"])
        
        # Find the specific open item that was paid by this allocation
        # Use the unique item key to find the exact item
        target_key = (alloc["member_id"], alloc["item_year"], alloc["item_kind"])
        
        # Find the first item matching the key that has amount_open that would have been reduced
        # by this allocation. We need to find the specific item.
        # Strategy: find items matching (member_id, year, kind), then try each one
        # The correct item is the one where amount_open was reduced by the allocation amount.
        # Since we've been tracking with amount_open, we find the item where
        # amount_open + alloc_amount would make sense.
        
        # Better approach: find items matching the key, and restore to the one
        # that was actually paid. We do this by finding items where the restore
        # makes sense (amount_open + alloc_amount <= amount_original).
        
        restored = False
        for item in open_items:
            if (item.member_id, item.year, item.kind) == target_key:
                # Check if restoring makes sense: the item must have been paid
                # by this allocation. We check if amount_open + alloc_amount <= amount_original
                expected_open = _round2(item.amount_open + alloc["amount"])
                if expected_open <= item.amount_original:
                    item.amount_open = expected_open
                    restored = True
                    break
        
        if not restored:
            # Fallback: find the first matching item with amount_open == 0 (fully paid)
            for item in open_items:
                if (item.member_id, item.year, item.kind) == target_key:
                    if item.amount_open == 0.0:
                        item.amount_open = _round2(item.amount_open + alloc["amount"])
                        restored = True
                        break
        
        if not restored:
            # Last resort: find the first matching item
            for item in open_items:
                if (item.member_id, item.year, item.kind) == target_key:
                    item.amount_open = _round2(item.amount_open + alloc["amount"])
                    restored = True
                    break

        # Mark the original allocation as returned
        alloc["_returned"] = True
        alloc["_returned_booking_id"] = returned_booking_id

        # Add a negative allocation for the return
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

    # Handle credit allocations - remove credit if any
    for alloc in returned_allocations:
        if alloc.get("item_kind") == "credit":
            alloc["_returned"] = True
            alloc["_returned_booking_id"] = returned_booking_id

    # Add return_fee for the lowest member_id
    if member_ids:
        lowest_member_id = min(member_ids)
        return_fee_amount = config.get("return_fee", 5)
        return_date = return_line.date
        return_year = int(return_date[:4]) if len(return_date) >= 4 else 2026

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

    returned_booking_ids.add(returned_booking_id)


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
            # Combine allocations with same key (booking_id, date, member_id, rule, item_year, item_kind)
            df['amount'] = df['amount'].astype(float)
            combined = df.groupby(
                ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind'],
                as_index=False
            )['amount'].sum()
            combined['_kind_order'] = combined['item_kind'].map(kind_order)
            combined['item_year'] = combined['item_year'].astype(int)
            combined = combined.sort_values(
                by=['date', 'booking_id', 'member_id', 'item_year', '_kind_order', 'rule'],
                ascending=[True, True, True, True, True, True]
            )
            combined = combined.drop(columns=['_kind_order'])
            combined['amount'] = combined['amount'].apply(lambda x: _fmt(x))
            df = combined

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
    credits_prev_df = data.get("credits_prev", pd.DataFrame())
    credit_usage = data.get("credit_usage", {})

    credit_totals = defaultdict(float)
    
    # Add credits from bank payments (item_kind=credit in allocations)
    for c in credits_list:
        if isinstance(c, dict):
            member_id = c.get("member_id", "")
            amount = c.get("amount", 0.0)
            if amount > 0:
                credit_totals[member_id] += amount

    # Add remaining credits from credits_prev.csv
    if isinstance(credits_prev_df, pd.DataFrame) and not credits_prev_df.empty:
        for _, row in credits_prev_df.iterrows():
            member_id = str(row.get('member_id', ''))
            original_amount = float(row.get('amount', 0))
            if member_id and original_amount > 0:
                used = credit_usage.get(member_id, 0.0)
                remaining = _round2(original_amount - used)
                if remaining > 0:
                    credit_totals[member_id] += remaining

    credits = []
    for member_id, amount in sorted(credit_totals.items()):
        if amount > 0:
            credits.append({
                'member_id': member_id,
                'amount': _fmt(_round2(amount)),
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


def write_donations(data: dict) -> None:
    """Write donations.csv (F-25).
    
    Donations are tracked separately and do not appear in unmatched.csv.
    """
    donations = data.get("donations", [])
    output_dir = data['output_dirs']['output_dir']

    if not donations:
        df = pd.DataFrame(columns=['booking_id', 'date', 'amount', 'sender'])
    else:
        df = pd.DataFrame([
            {
                'booking_id': d.get("booking_id", ""),
                'date': d.get("date", ""),
                'amount': d.get("amount", 0.0),
                'sender': d.get("sender", ""),
            }
            for d in donations
        ])
        df['amount'] = df['amount'].apply(lambda x: _fmt(x))

    write_csv_file(output_dir, 'donations.csv', df)
