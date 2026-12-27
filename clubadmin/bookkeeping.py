"""Bookkeeping module (T13)."""
from typing import List, Dict, Any, Tuple
from collections import defaultdict

from clubadmin.data_types import JournalEntry, TrialBalance, Closing


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def create_journal(
    open_items: List[Any],
    allocations: List[Any],
    credits: List[Any],
    expenses: List[Any],
    opening_balances: List[Dict[str, Any]],
    open_items_prev: List[Any],
    credits_prev: List[Any],
    members: List[Any],
    config: Dict[str, Any],
    returns: List[Any],
    unmatched_list: List[Any],
    events: List[Any],
    reminders: List[Any],
    output_dir: str,
) -> Tuple[List[JournalEntry], List[TrialBalance], Closing]:
    journal_entries = []
    entry_id = 0
    account_debits = defaultdict(float)
    account_credits = defaultdict(float)

    def add_entry(debit, credit, amount, text, date_str, entry_type_order):
        nonlocal entry_id
        entry_id += 1
        if amount == 0:
            return
        journal_entries.append({
            "entry_id": entry_id,
            "date": date_str,
            "debit": debit,
            "credit": credit,
            "amount": round(amount, 2),
            "text": text,
            "_order": entry_type_order,
        })
        account_debits[debit] += amount
        account_credits[credit] += amount

    year = _get(config, "year")
    today = _get(config, "today")

    # 1. Opening balance entries
    for ob in opening_balances:
        account = ob["account"]
        balance = float(ob["balance"])
        if balance > 0:
            add_entry(account, "9100", balance, "Opening balance", f"{year}-01-01", 1)
        elif balance < 0:
            add_entry("9100", account, abs(balance), "Opening balance", f"{year}-01-01", 1)

    # 2. Fee entries
    for oi in open_items:
        oi_year = _get(oi, "year")
        oi_kind = _get(oi, "kind")
        oi_date = _get(oi, "date")
        oi_member = _get(oi, "member_id")
        oi_amount = float(_get(oi, "amount_original", 0))
        if oi_year == year and oi_kind == "fee":
            add_entry("1100", "3000", oi_amount, f"Fee {year} {oi_member}", oi_date, 2)

    # 3. Reminder fee entries
    for oi in open_items:
        oi_kind = _get(oi, "kind")
        oi_date = _get(oi, "date")
        oi_member = _get(oi, "member_id")
        oi_amount = float(_get(oi, "amount_original", 0))
        if oi_kind == "reminder_fee":
            add_entry("1100", "3100", oi_amount, f"Reminder fee {oi_member}", oi_date, 3)

    # 3b. Return fee entries
    for oi in open_items:
        oi_kind = _get(oi, "kind")
        oi_date = _get(oi, "date")
        oi_member = _get(oi, "member_id")
        oi_amount = float(_get(oi, "amount_original", 0))
        if oi_kind == "return_fee":
            add_entry("1100", "3100", oi_amount, f"Return fee {oi_member}", oi_date, 3)

    # 4. Event fee entries
    for oi in open_items:
        oi_kind = _get(oi, "kind")
        oi_date = _get(oi, "date")
        oi_member = _get(oi, "member_id")
        oi_amount = float(_get(oi, "amount_original", 0))
        if oi_kind == "event":
            add_entry("1100", "3200", oi_amount, f"Event {oi_date} {oi_member}", oi_date, 4)

    # 5-6. Payment entries (R-40, R-41, R-42, R-43, R-45)
    for alloc in allocations:
        rule = _get(alloc, "rule")
        if rule in ("R-40", "R-41", "R-42", "R-43", "R-45"):
            amount = float(_get(alloc, "amount", 0))
            if amount <= 0:
                continue
            item_kind = _get(alloc, "item_kind")
            booking_id = _get(alloc, "booking_id", "")
            alloc_date = _get(alloc, "date")
            if item_kind in ("fee", "event", "reminder_fee"):
                add_entry("1020", "1100", amount, f"Payment {booking_id}", alloc_date, 5)
            elif item_kind == "credit":
                add_entry("1020", "2000", amount, f"Credit {booking_id}", alloc_date, 6)

    # 7. Credit used entries (R-47)
    for alloc in allocations:
        if _get(alloc, "rule") == "R-47":
            amount = float(_get(alloc, "amount", 0))
            if amount > 0:
                mid = _get(alloc, "member_id", "")
                alloc_date = _get(alloc, "date", today)
                add_entry("2000", "1100", amount, f"Credit used {mid}", alloc_date, 7)

    # 8. Unmatched receipt entries
    for unmatched in unmatched_list:
        amount = float(_get(unmatched, "amount", 0))
        if amount > 0:
            booking_id = _get(unmatched, "booking_id", "")
            unmatched_date = _get(unmatched, "date", today)
            add_entry("1020", "2100", amount, f"Unassigned {booking_id}", unmatched_date, 8)

    # 9. Return entries (reverse of entries 5, 6 or 8)
    for alloc in allocations:
        if _get(alloc, "rule") == "R-48":
            amount = float(_get(alloc, "amount", 0))
            if amount < 0:
                abs_amount = abs(amount)
                booking_id = _get(alloc, "booking_id", "")
                alloc_date = _get(alloc, "date", today)
                item_kind = _get(alloc, "item_kind")
                if item_kind in ("fee", "event", "reminder_fee"):
                    add_entry("1100", "1020", abs_amount, f"Return {booking_id}", alloc_date, 9)
                elif item_kind == "credit":
                    add_entry("2000", "1020", abs_amount, f"Return {booking_id}", alloc_date, 9)

    # 10. Expense entries
    for exp in expenses:
        amount = float(_get(exp, "amount", 0))
        if amount > 0:
            paid_from = _get(exp, "paid_from", "bank")
            credit_account = "1000" if paid_from == "cash" else "1020"
            account = _get(exp, "account", "4000")
            receipt_id = _get(exp, "receipt_id", "")
            text = _get(exp, "text", "")
            exp_date = _get(exp, "date", today)
            add_entry(account, credit_account, amount, f"Receipt {receipt_id} {text}", exp_date, 10)

    # 11. Guest event fee entries
    for e in events:
        guest_name = _get(e, "guest_name", "")
        status = _get(e, "status", "")
        if guest_name and status == "place":
            amount = float(_get(e, "fee", 0))
            if amount > 0:
                event_id = _get(e, "event_id", "")
                reg_id = _get(e, "reg_id", "")
                event_date = _get(e, "date", f"{year}-01-01")
                add_entry("1000", "3200", amount, f"Event {event_id} guest {reg_id}", event_date, 11)

    # Sort entries
    journal_entries.sort(key=lambda e: (e["date"], e["_order"], e["text"]))
    for i, entry in enumerate(journal_entries):
        entry["entry_id"] = i + 1
        del entry["_order"]

    # Trial balance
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

    # Closing data
    income = 0.0
    for account in range(3000, 4000):
        acct_str = str(account)
        if acct_str in account_debits or acct_str in account_credits:
            income += account_credits.get(acct_str, 0.0) - account_debits.get(acct_str, 0.0)
    income = round(income, 2)

    expenses_total = 0.0
    for account in range(4000, 5000):
        acct_str = str(account)
        if acct_str in account_debits or acct_str in account_credits:
            expenses_total += account_debits.get(acct_str, 0.0) - account_credits.get(acct_str, 0.0)
    expenses_total = round(expenses_total, 2)

    result = round(income - expenses_total, 2)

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

    # Convert to dataclass objects
    journal = [JournalEntry(**e) for e in journal_entries]
    tb = [TrialBalance(**e) for e in trial_balance]
    closing = Closing(**closing_data)

    return journal, tb, closing
