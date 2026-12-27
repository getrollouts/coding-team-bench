#!/usr/bin/env python3
"""T08: Bookkeeping: journal, trial balance, and year-end closing.

Implements:
- R-50: Chart of accounts
- R-51: Journal entries
- F-30: journal.csv
- F-31: trial_balance.csv
- F-32: closing.json
"""

from __future__ import annotations

import pandas as pd
import json
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import JournalEntry, TrialBalanceRow, ClosingReport
from club_admin.io import write_csv_file, write_json_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _get_member_joined(data: dict) -> dict:
    """Build a lookup for member join dates from members data."""
    members_data = data.get("members_current", [])
    member_joined = {}
    if isinstance(members_data, pd.DataFrame) and not members_data.empty:
        for _, row in members_data.iterrows():
            mid = str(row.get("member_id", ""))
            joined = str(row.get("joined", ""))
            if mid and joined:
                member_joined[mid] = joined
    elif isinstance(members_data, list):
        for m in members_data:
            if hasattr(m, "member_id") and hasattr(m, "joined"):
                mid = m.member_id
                joined = m.joined
                if mid and joined:
                    member_joined[mid] = joined
    return member_joined


def create_journal(data: dict) -> list[JournalEntry]:
    """Create journal entries per R-51.

    Entries are numbered 1, 2, 3... in order of date, group number, text.
    """
    config = data.get("config", {})
    year = config.get("year", 2026)

    open_items = data.get("open_items", [])
    allocations = data.get("allocations", [])
    opening_balances_df = data.get("opening_balances", pd.DataFrame())
    expenses_df = data.get("expenses", pd.DataFrame())
    unmatched = data.get("unmatched", [])
    donations = data.get("donations", [])
    event_participants = data.get("event_participants", [])

    member_joined = _get_member_joined(data)

    # Get event dates from events.csv
    events_df = data.get("events", pd.DataFrame())
    event_dates = {}
    if isinstance(events_df, pd.DataFrame) and not events_df.empty:
        for _, row in events_df.iterrows():
            event_dates[row["event_id"]] = row["date"]

    # Collect all entries as (date, group, text, JournalEntry) tuples
    raw_entries = []

    # Group 1: Opening balances (R-51 #1)
    if isinstance(opening_balances_df, pd.DataFrame) and not opening_balances_df.empty:
        rows = []
        for _, row in opening_balances_df.iterrows():
            account = str(row.get("account", "")).strip()
            balance = _round2(float(row.get("balance", 0)))
            if account == "9100" and balance == 0.0:
                continue
            if balance == 0.0:
                continue
            rows.append((account, balance))
        rows.sort(key=lambda x: x[0])
        for account, balance in rows:
            if balance >= 0:
                raw_entries.append((f"{year}-01-01", 1, "Opening balance", JournalEntry(
                    entry_id=0, date=f"{year}-01-01",
                    debit=account, credit="9100",
                    amount=balance, text="Opening balance")))
            else:
                raw_entries.append((f"{year}-01-01", 1, "Opening balance", JournalEntry(
                    entry_id=0, date=f"{year}-01-01",
                    debit="9100", credit=account,
                    amount=_round2(abs(balance)), text="Opening balance")))

    # Group 2: Year fee (R-51 #2): debit 1100, credit 3000
    # Read from open_items with kind="fee" and amount_original > 0 for current year only
    # Date is the item date from open_items
    if isinstance(open_items, list):
        fee_items = []
        for item in open_items:
            if hasattr(item, "kind") and item.kind == "fee" and hasattr(item, "amount_original") and item.amount_original > 0:
                # Only include items from the current year
                item_year = item.year
                if item_year != year:
                    continue
                member_id = item.member_id
                item_date = item.date
                amount = _round2(item.amount_original)
                fee_items.append((member_id, item_year, item_date, amount))
        fee_items.sort(key=lambda x: (x[0], x[2]))
        for member_id, item_year, item_date, amount in fee_items:
            raw_entries.append((item_date, 2, f"Fee {item_year} {member_id}", JournalEntry(
                entry_id=0, date=item_date,
                debit="1100", credit="3000",
                amount=amount, text=f"Fee {item_year} {member_id}")))

    # Group 3: Reminder/return fee (R-51 #3): debit 1100, credit 3100
    # Date is the item date from open_items
    # Text: "Reminder fee <member_id>" or "Return fee <member_id>"
    if isinstance(open_items, list):
        for item in open_items:
            if hasattr(item, "kind") and item.kind in ("reminder_fee", "return_fee") and hasattr(item, "amount_open") and item.amount_open > 0:
                item_year = int(item.date[:4]) if len(item.date) >= 4 else year
                if item_year == year:
                    kind_text = "Reminder" if item.kind == "reminder_fee" else "Return"
                    text = f"{kind_text} fee {item.member_id}"
                    raw_entries.append((item.date, 3, text, JournalEntry(
                        entry_id=0, date=item.date,
                        debit="1100", credit="3100",
                        amount=_round2(item.amount_original), text=text)))

    # Group 4: Event fee member (R-51 #4): debit 1100, credit 3200
    # Date from events.csv, text: "Event <event_id> <member_id>"
    if event_participants:
        member_events = []
        for p in event_participants:
            member_id = p.member_id if hasattr(p, "member_id") else ""
            # Only process member events (not guests)
            if member_id and str(member_id).strip() != "" and str(member_id) != "nan":
                status = p.status if hasattr(p, "status") else ""
                if status in ("place", "cancelled_late"):
                    fee = p.fee if hasattr(p, "fee") else 0.0
                    if fee > 0:
                        event_id = p.event_id if hasattr(p, "event_id") else ""
                        # Use event date from events.csv
                        event_date = event_dates.get(event_id, "")
                        if event_date:
                            member_events.append((event_date, event_id, member_id, fee))
        member_events.sort(key=lambda x: (x[0], x[2]))
        for event_date, event_id, member_id, fee in member_events:
            raw_entries.append((event_date, 4, f"Event {event_id} {member_id}", JournalEntry(
                entry_id=0, date=event_date,
                debit="1100", credit="3200",
                amount=_round2(fee), text=f"Event {event_id} {member_id}")))

    # Group 5: Payment that paid items (R-51 #5): debit 1020, credit 1100
    # Aggregate all non-credit allocations per (date, booking_id) for rules R-40 to R-45
    if allocations:
        payment_allocs = []
        for alloc in allocations:
            rule = alloc.get("rule", "")
            if rule in ("R-40", "R-41", "R-42", "R-43", "R-45"):
                item_kind = alloc.get("item_kind", "")
                if item_kind == "credit":
                    continue
                amount = _round2(alloc.get("amount", 0))
                if amount <= 0:
                    continue
                payment_allocs.append(alloc)
        payment_groups = {}
        for alloc in payment_allocs:
            key = (alloc.get("date", ""), alloc.get("booking_id", ""))
            if key not in payment_groups:
                payment_groups[key] = 0.0
            payment_groups[key] += alloc.get("amount", 0)
        payment_keys = sorted(payment_groups.keys())
        for date, booking_id in payment_keys:
            amount = _round2(payment_groups[(date, booking_id)])
            if amount > 0:
                raw_entries.append((date, 5, f"Payment {booking_id}", JournalEntry(
                    entry_id=0, date=date,
                    debit="1020", credit="1100",
                    amount=amount, text=f"Payment {booking_id}")))

    # Group 6: Credit created (R-51 #6): debit 1020, credit 2000
    if allocations:
        credit_allocs = []
        for alloc in allocations:
            if alloc.get("item_kind") == "credit":
                amount = _round2(alloc.get("amount", 0))
                if amount <= 0:
                    continue
                credit_allocs.append(alloc)
        credit_groups = {}
        for alloc in credit_allocs:
            key = (alloc.get("date", ""), alloc.get("booking_id", ""))
            if key not in credit_groups:
                credit_groups[key] = 0.0
            credit_groups[key] += alloc.get("amount", 0)
        credit_keys = sorted(credit_groups.keys())
        for date, booking_id in credit_keys:
            amount = _round2(credit_groups[(date, booking_id)])
            if amount > 0:
                raw_entries.append((date, 6, f"Credit {booking_id}", JournalEntry(
                    entry_id=0, date=date,
                    debit="1020", credit="2000",
                    amount=amount, text=f"Credit {booking_id}")))

    # Group 7: Credit used R-47 (R-51 #7): debit 2000, credit 1100
    if allocations:
        credit_used = [a for a in allocations if a.get("rule") == "R-47"]
        credit_used.sort(key=lambda a: (a.get("date", ""), a.get("member_id", "")))
        for alloc in credit_used:
            amount = _round2(alloc.get("amount", 0))
            if amount <= 0:
                continue
            raw_entries.append((alloc.get("date", f"{year}-01-01"), 7, f"Credit used {alloc.get('member_id', '')}", JournalEntry(
                entry_id=0, date=alloc.get("date", f"{year}-01-01"),
                debit="2000", credit="1100",
                amount=amount, text=f"Credit used {alloc.get('member_id', '')}")))

    # Group 8: Unmatched receipt (R-51 #8 position): debit 1020, credit 2100
    #          Donation (R-51 #8 position): debit 1020, credit 3300
    group8_entries = []
    if unmatched:
        unmatched_sorted = sorted(unmatched, key=lambda u: (u.get("date", f"{year}-01-01"), u.get("booking_id", "")))
        for u in unmatched_sorted:
            group8_entries.append((u.get("date", f"{year}-01-01"), f"Unassigned {u.get('booking_id', '')}", JournalEntry(
                entry_id=0, date=u.get("date", f"{year}-01-01"),
                debit="1020", credit="2100",
                amount=_round2(u.get("amount", 0)), text=f"Unassigned {u.get('booking_id', '')}")))

    if donations:
        donations_sorted = sorted(donations, key=lambda d: (d.get("date", f"{year}-01-01"), d.get("booking_id", "")))
        for d in donations_sorted:
            group8_entries.append((d.get("date", f"{year}-01-01"), f"Donation {d.get('booking_id', '')}", JournalEntry(
                entry_id=0, date=d.get("date", f"{year}-01-01"),
                debit="1020", credit="3300",
                amount=_round2(d.get("amount", 0)), text=f"Donation {d.get('booking_id', '')}")))

    group8_entries.sort(key=lambda x: (x[0], x[1]))
    for date, text, entry in group8_entries:
        raw_entries.append((date, 8, text, entry))

    # Group 9: Return (R-51 #9): reverses entries #5, #6, or #8 of the returned payment
    # Look up the original allocations of the returned payment and create reversed entries
    # (debit and credit swapped) with the return date, text 'Return <booking_id of the return line>'
    if allocations:
        # Build a lookup: for each returned booking_id, collect original allocation info
        return_allocs = [a for a in allocations if a.get("rule") == "R-48"]
        
        # Group return allocations by return line booking_id
        return_groups = {}
        for alloc in return_allocs:
            return_bid = alloc.get("booking_id", "")  # This is the return line booking_id
            if return_bid not in return_groups:
                return_groups[return_bid] = []
            return_groups[return_bid].append(alloc)
        
        # For each return line, look up the original allocations and create reversed entries
        # The original allocation's item_kind tells us what type of entry to reverse:
        # - item_kind in ("fee", "event", "reminder_fee", "return_fee") -> was entry #5 (Payment): reverse 1020->1100 to 1100->1020
        # - item_kind == "credit" -> was entry #6 (Credit): reverse 1020->2000 to 2000->1020
        # - item_kind == "unmatched" -> was entry #8 (Unassigned): reverse 1020->2100 to 2100->1020
        # - item_kind == "donation" -> was entry #8 (Donation): reverse 1020->3300 to 3300->1020
        
        # Build a lookup of original allocations by booking_id
        original_allocs = {}
        for alloc in allocations:
            rule = alloc.get("rule", "")
            if rule in ("R-40", "R-41", "R-42", "R-43", "R-45"):
                bid = alloc.get("booking_id", "")
                if bid not in original_allocs:
                    original_allocs[bid] = []
                original_allocs[bid].append(alloc)
        
        # Also track donation returns from return_donations
        return_donations = data.get("return_donations", [])
        return_donation_map = {}
        for rd in return_donations:
            return_bid = rd.get("return_booking_id", "")
            return_donation_map[return_bid] = rd
        
        # Process regular returns (R-48 allocations)
        for return_bid, alloc_list in return_groups.items():
            return_date = alloc_list[0].get("date", "")
            # Check if any of these were donation returns (handled separately)
            if return_bid in return_donation_map:
                continue
            
            # Determine the original booking_id that was returned
            # Look at the item_kind to determine the original entry type
            # We need to look at the original allocations to find the booking_id
            original_booking_id = ""
            for alloc in alloc_list:
                orig_bid = alloc.get("_returned_booking_id", "")
                if orig_bid and orig_bid != "":
                    original_booking_id = orig_bid
                    break
            
            if not original_booking_id:
                # Try to find from original_allocs lookup
                for alloc in alloc_list:
                    orig_bid = alloc.get("_returned_booking_id", "")
                    if orig_bid:
                        original_booking_id = orig_bid
                        break
            
            # Aggregate amounts by original entry type
            # Group by item_kind: regular items -> entry #5 reversal, credit -> entry #6 reversal
            regular_amount = 0.0
            credit_amount = 0.0
            unmatched_amount = 0.0
            donation_amount = 0.0
            
            for alloc in alloc_list:
                amount = _round2(abs(alloc.get("amount", 0)))
                item_kind = alloc.get("item_kind", "")
                if item_kind == "credit":
                    credit_amount += amount
                elif item_kind == "unmatched":
                    unmatched_amount += amount
                elif item_kind == "donation":
                    donation_amount += amount
                else:
                    regular_amount += amount
            
            # Create reversed entries
            text = f"Return {return_bid}"
            
            # Reverse entry #5 (Payment): debit 1100, credit 1020
            if regular_amount > 0:
                raw_entries.append((return_date, 9, text, JournalEntry(
                    entry_id=0, date=return_date,
                    debit="1100", credit="1020",
                    amount=regular_amount, text=text)))
            
            # Reverse entry #6 (Credit): debit 2000, credit 1020
            if credit_amount > 0:
                raw_entries.append((return_date, 9, text, JournalEntry(
                    entry_id=0, date=return_date,
                    debit="2000", credit="1020",
                    amount=credit_amount, text=text)))
            
            # Reverse entry #8 (Unassigned): debit 2100, credit 1020
            if unmatched_amount > 0:
                raw_entries.append((return_date, 9, text, JournalEntry(
                    entry_id=0, date=return_date,
                    debit="2100", credit="1020",
                    amount=unmatched_amount, text=text)))
            
            # Reverse entry #8 (Donation): debit 3300, credit 1020
            if donation_amount > 0:
                raw_entries.append((return_date, 9, text, JournalEntry(
                    entry_id=0, date=return_date,
                    debit="3300", credit="1020",
                    amount=donation_amount, text=text)))
        
        # Process donation returns from return_donations list
        for return_bid, rd in return_donation_map.items():
            amount = _round2(rd.get("amount", 0))
            if amount <= 0:
                continue
            return_date = rd.get("date", "")
            text = f"Return {return_bid}"
            # Reverse the donation entry: debit 3300, credit 1020
            raw_entries.append((return_date, 9, text, JournalEntry(
                entry_id=0, date=return_date,
                debit="3300", credit="1020",
                amount=amount, text=text)))

    # Group 9b: Return of donation (R-51 #9) - separate handling when no allocations exist
    return_donations = data.get("return_donations", [])
    if return_donations:
        return_donations_sorted = sorted(return_donations, key=lambda d: (d.get("date", ""), d.get("return_booking_id", "")))
        for rd in return_donations_sorted:
            amount = _round2(rd.get("amount", 0))
            if amount <= 0:
                continue
            return_date = rd.get("date", "")
            return_bid = rd.get("return_booking_id", "")
            text = f"Return {return_bid}"
            # Reverse the donation entry: debit 3300, credit 1020
            raw_entries.append((return_date, 9, text, JournalEntry(
                entry_id=0, date=return_date,
                debit="3300", credit="1020",
                amount=amount, text=text)))

    # Group 10: Expense (R-51 #10): debit expense account, credit 1000 (cash) or 1020 (bank)
    if isinstance(expenses_df, pd.DataFrame) and not expenses_df.empty:
        for _, row in expenses_df.iterrows():
            amount = _round2(float(row.get("amount", 0)))
            if amount > 0:
                account = str(row.get("account", "")).strip()
                paid_from = str(row.get("paid_from", "")).strip()
                credit_acct = "1000" if paid_from == "cash" else "1020"
                text = f"Receipt {row.get('receipt_id', '')} {row.get('text', '')}".strip()
                raw_entries.append((str(row.get("date", f"{year}-01-01")), 10, text, JournalEntry(
                    entry_id=0, date=str(row.get("date", f"{year}-01-01")),
                    debit=account, credit=credit_acct,
                    amount=amount, text=text)))

    # Group 11: Guest event fee (R-51 #11): debit 1000, credit 3200
    # Text: "Event <event_id> guest <reg_id>"
    # Date from events.csv
    if event_participants:
        guest_events = []
        for p in event_participants:
            member_id = p.member_id if hasattr(p, "member_id") else ""
            # Only process guests (member_id is empty, NaN, or "nan")
            if not member_id or str(member_id).strip() == "" or str(member_id) == "nan":
                status = p.status if hasattr(p, "status") else ""
                if status in ("place", "cancelled_late"):
                    fee = p.fee if hasattr(p, "fee") else 0.0
                    if fee > 0:
                        event_id = p.event_id if hasattr(p, "event_id") else ""
                        reg_id = p.reg_id if hasattr(p, "reg_id") else ""
                        # Use event date from events.csv
                        event_date = event_dates.get(event_id, "")
                        if event_date:
                            guest_events.append((event_date, event_id, reg_id, fee))
        guest_events.sort(key=lambda x: (x[0], x[2]))
        for event_date, event_id, reg_id, fee in guest_events:
            raw_entries.append((event_date, 11, f"Event {event_id} guest {reg_id}", JournalEntry(
                entry_id=0, date=event_date,
                debit="1000", credit="3200",
                amount=_round2(fee), text=f"Event {event_id} guest {reg_id}")))

    # Sort all entries by (date, group, text) and assign entry_ids
    raw_entries.sort(key=lambda x: (x[0], x[1], x[2]))
    entries = []
    for i, (date, group, text, entry) in enumerate(raw_entries, 1):
        entry.entry_id = i
        entries.append(entry)

    data["journal"] = entries
    return entries


def write_journal(data: dict) -> None:
    """Write journal.csv (F-30)."""
    entries = data.get("journal", [])
    output_dir = data["output_dirs"]["output_dir"]

    if not entries:
        df = pd.DataFrame(columns=["entry_id", "date", "debit", "credit", "amount", "text"])
    else:
        df = pd.DataFrame([
            {
                "entry_id": e.entry_id,
                "date": e.date,
                "debit": e.debit,
                "credit": e.credit,
                "amount": f"{e.amount:.2f}",
                "text": e.text,
            }
            for e in entries
        ])

    write_csv_file(output_dir, "journal.csv", df)


def write_trial_balance(data: dict) -> None:
    """Write trial_balance.csv (F-31)."""
    entries = data.get("journal", [])
    output_dir = data["output_dirs"]["output_dir"]

    accounts = {}
    for e in entries:
        for ac in [e.debit, e.credit]:
            if ac not in accounts:
                accounts[ac] = {"debit": 0.0, "credit": 0.0}
            if ac == e.debit:
                accounts[ac]["debit"] = _round2(accounts[ac]["debit"] + e.amount)
            if ac == e.credit:
                accounts[ac]["credit"] = _round2(accounts[ac]["credit"] + e.amount)

    rows = []
    for ac in sorted(accounts.keys()):
        d = accounts[ac]["debit"]
        c = accounts[ac]["credit"]
        b = _round2(d - c)
        rows.append({
            "account": ac,
            "debit": f"{d:.2f}",
            "credit": f"{c:.2f}",
            "balance": f"{b:.2f}",
        })

    df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["account", "debit", "credit", "balance"])
    write_csv_file(output_dir, "trial_balance.csv", df)


def write_closing(data: dict) -> None:
    """Write closing.json (F-32)."""
    entries = data.get("journal", [])
    config = data.get("config", {})
    year = config.get("year", 2026)

    income = 0.0
    expenses = 0.0
    account_balances = {}

    for e in entries:
        # Income: credit - debit of accounts 3000-3999
        if 3000 <= int(e.credit) <= 3999:
            income += e.amount
        if 3000 <= int(e.debit) <= 3999:
            income -= e.amount

        # Expenses: debit - credit of 4000-4999
        if 4000 <= int(e.debit) <= 4999:
            expenses += e.amount
        if 4000 <= int(e.credit) <= 4999:
            expenses -= e.amount

        for ac in [e.debit, e.credit]:
            if ac not in account_balances:
                account_balances[ac] = 0.0
            if ac == e.debit:
                account_balances[ac] += e.amount
            else:
                account_balances[ac] -= e.amount

    income = _round2(income)
    expenses = _round2(expenses)
    result = _round2(income - expenses)

    balances = {}
    for ac, bal in sorted(account_balances.items()):
        if ac in ("1000", "1020", "1100", "2000", "2100"):
            balances[ac] = _round2(bal)

    closing_data = {
        "year": year,
        "income": income,
        "expenses": expenses,
        "result": result,
        "balances": balances,
    }

    write_json_file(data["output_dirs"]["output_dir"], "closing.json", closing_data)
