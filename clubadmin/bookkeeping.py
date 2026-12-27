"""Bookkeeping module (T13)."""
import csv
import json
from typing import List, Dict, Any, Tuple
from collections import defaultdict

from clubadmin.data_types import JournalEntry, TrialBalance, Closing


def create_journal(
    open_items: List[Dict[str, Any]],
    allocations: List[Dict[str, Any]],
    credits: List[Dict[str, Any]],
    expenses: List[Dict[str, Any]],
    opening_balances: List[Dict[str, Any]],
    open_items_prev: List[Dict[str, Any]],
    credits_prev: List[Dict[str, Any]],
    members: List[Dict[str, Any]],
    config: Dict[str, Any],
    returns: List[Dict[str, Any]],
    unmatched_list: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
    reminders: List[Dict[str, Any]],
    output_dir: str,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Create journal entries, trial balance, and closing data."""
    
    journal_entries = []
    entry_id = 0
    
    # Track account balances for trial balance
    account_debits = defaultdict(float)
    account_credits = defaultdict(float)
    
    def add_entry(debit, credit, amount, text, date_str, entry_type_order):
        nonlocal entry_id
        entry_id += 1
        journal_entries.append({
            "entry_id": entry_id,
            "date": date_str,
            "debit": debit,
            "credit": credit,
            "amount": f"{amount:.2f}",
            "text": text,
            "_order": entry_type_order,
        })
        account_debits[debit] += amount
        account_credits[credit] += amount
    
    # 1. Opening balance entries (from opening_balances.csv)
    for ob in opening_balances:
        account = ob["account"]
        balance = float(ob["balance"])
        if balance > 0:
            add_entry(account, "9100", balance, "Opening balance", f"{config["year"]}-01-01", 1)
        elif balance < 0:
            add_entry("9100", account, abs(balance), "Opening balance", f"{config["year"]}-01-01", 1)
    
    # 2. Fee entries (from open_items, year == config["year"], kind == "fee")
    year = config["year"]
    for oi in open_items:
        if oi.get("year") == year and oi.get("kind") == "fee":
            add_entry("1100", "3000", float(oi["amount_original"]),
                     f"Fee {year} {oi["member_id"]}", oi["date"], 2)
    
    # 3. Reminder fee entries (from open_items or reminders)
    for oi in open_items:
        if oi.get("kind") == "reminder_fee":
            add_entry("1100", "3100", float(oi["amount_original"]),
                     f"Reminder fee {oi["member_id"]}", oi["date"], 3)
    
    # 3b. Return fee entries (from returns)
    for ret in returns:
        if ret.get("item_kind") == "fee" and ret.get("amount") < 0:
            add_entry("1100", "3100", abs(float(ret["amount"])),
                     f"Return fee {ret.get("member_id", "")}", ret.get("date", f"{year}-01-01"), 3)
    
    # 4. Event fee entries (from open_items, kind == "event")
    for oi in open_items:
        if oi.get("kind") == "event":
            # Find event_id from events
            event_id = ""
            for e in events:
                if e.get("member_id") == oi.get("member_id") and e.get("year") == year:
                    event_id = e.get("event_id", "")
                    break
            if event_id:
                add_entry("1100", "3200", float(oi["amount_original"]),
                         f"Event {event_id} {oi["member_id"]}", oi["date"], 4)
    
    # 5-6. Payment entries (from allocations with rule R-40, R-41, R-42)
    for alloc in allocations:
        if alloc.get("rule") in ("R-40", "R-41", "R-42"):
            amount = float(alloc["amount"])
            if amount <= 0:
                continue
            if alloc.get("item_kind") in ("fee", "event", "reminder_fee"):
                # Payment for items
                add_entry("1020", "1100", amount, f"Payment {alloc["booking_id"]}", alloc["date"], 5)
            elif alloc.get("item_kind") == "credit":
                # Payment became credit
                add_entry("1020", "2000", amount, f"Credit {alloc["booking_id"]}", alloc["date"], 6)
    
    # 7. Credit used entries (R-47)
    for cr in credits:
        if float(cr.get("amount", 0)) > 0:
            add_entry("2000", "1100", float(cr["amount"]),
                     f"Credit used {cr["member_id"]}", config["today"], 7)
    
    # 8. Unmatched receipt entries
    for unmatched in unmatched_list:
        amount = float(unmatched["amount"])
        if amount > 0:
            add_entry("1020", "2100", amount, f"Unassigned {unmatched["booking_id"]}", unmatched["date"], 8)
    
    # 9. Return entries (reverse of payment/credit/unmatched)
    for ret in returns:
        if ret.get("rule") == "R-48" and ret.get("amount") < 0:
            # Find the original payment entry
            orig_booking = ret.get("booking_id", "")
            # Reverse: debit 1100/2000/2100, credit 1020
            # Determine original type from the return data
            if ret.get("item_kind") in ("fee", "event", "reminder_fee"):
                # Original was a payment for items: debit 1100, credit 1020
                add_entry("1100", "1020", abs(float(ret["amount"])),
                         f"Return {ret.get("return_booking_id", orig_booking)}",
                         ret.get("date", config["today"]), 9)
            else:
                # Original was credit or unassigned
                add_entry("2000", "1020", abs(float(ret["amount"])),
                         f"Return {ret.get("return_booking_id", orig_booking)}",
                         ret.get("date", config["today"]), 9)
    
    # 10. Expense entries
    for exp in expenses:
        amount = float(exp.get("amount", 0))
        if amount > 0:
            paid_from = exp.get("paid_from", "bank")
            credit_account = "1000" if paid_from == "cash" else "1020"
            add_entry(exp.get("account", "4000"), credit_account, amount,
                     f"Receipt {exp.get("receipt_id", "")} {exp.get("text", "")}",
                     exp.get("date", config["today"]), 10)
    
    # 11. Guest event fee entries
    for e in events:
        if e.get("guest_name") and e.get("status") == "place":
            # Guest paid in cash
            amount = float(e.get("amount", 0))
            if amount > 0:
                add_entry("1000", "3200", amount,
                         f"Event {e.get("event_id", "")} guest {e.get("reg_id", "")}",
                         e.get("date", f"{year}-01-01"), 11)
    
    # Sort entries: by date, then by entry_type_order, then by text
    journal_entries.sort(key=lambda e: (e["date"], e["_order"], e["text"]))
    
    # Re-number entry_ids
    for i, entry in enumerate(journal_entries):
        entry["entry_id"] = i + 1
        del entry["_order"]
    
    # Create trial balance
    all_accounts = set(account_debits.keys()) | set(account_credits.keys())
    trial_balance = []
    for account in sorted(all_accounts):
        debit = account_debits.get(account, 0.0)
        credit = account_credits.get(account, 0.0)
        balance = round(debit - credit, 2)
        trial_balance.append({
            "account": account,
            "debit": f"{debit:.2f}",
            "credit": f"{credit:.2f}",
            "balance": f"{balance:.2f}",
        })
    
    # Create closing data
    # income = credit - debit of accounts 3000-3999
    income = 0.0
    for account in range(3000, 4000):
        acct_str = str(account)
        if acct_str in account_debits or acct_str in account_credits:
            income += account_credits.get(acct_str, 0.0) - account_debits.get(acct_str, 0.0)
    income = round(income, 2)
    
    # expenses = debit - credit of accounts 4000-4999
    expenses_total = 0.0
    for account in range(4000, 5000):
        acct_str = str(account)
        if acct_str in account_debits or acct_str in account_credits:
            expenses_total += account_debits.get(acct_str, 0.0) - account_credits.get(acct_str, 0.0)
    expenses_total = round(expenses_total, 2)
    
    result = round(income - expenses_total, 2)
    
    # Balances of specific accounts
    balances = {}
    for acct in ["1000", "1020", "1100", "2000", "2100"]:
        debit = account_debits.get(acct, 0.0)
        credit = account_credits.get(acct, 0.0)
        balances[acct] = round(debit - credit, 2)
    
    closing_data = {
        "year": year,
        "income": income,
        "expenses": expenses_total,
        "result": result,
        "balances": balances,
    }
    
    return journal_entries, trial_balance, closing_data


def generate_journal(
    open_items: List[Dict[str, Any]],
    allocations: List[Dict[str, Any]],
    credits: List[Dict[str, Any]],
    expenses: List[Dict[str, Any]],
    opening_balances: List[Dict[str, Any]],
    open_items_prev: List[Dict[str, Any]],
    credits_prev: List[Dict[str, Any]],
    members: List[Dict[str, Any]],
    config: Dict[str, Any],
    returns: List[Dict[str, Any]],
    unmatched_list: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
    reminders: List[Dict[str, Any]],
    output_dir: str,
) -> Tuple[List[JournalEntry], List[TrialBalance], Closing]:
    """Generate journal, trial balance, and closing."""
    journal_entries, trial_balance, closing_data = create_journal(
        open_items, allocations, credits, expenses, opening_balances,
        open_items_prev, credits_prev, members, config, returns,
        unmatched_list, events, reminders, output_dir
    )
    
    journal = [JournalEntry(**e) for e in journal_entries]
    tb = [TrialBalance(**e) for e in trial_balance]
    closing = Closing(**closing_data)
    
    return journal, tb, closing
