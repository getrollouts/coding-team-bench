"""Bookkeeping (journal, trial balance, closing) for the club administration system.

Implements T12:
- T12: Create journal entries, produce journal.csv, trial_balance.csv, closing.json
- C22: Donation journal entries
"""

from typing import List, Dict, Any, Optional
from collections import defaultdict
import re
import unicodedata

from clubadmin.output import format_amount
from clubadmin.open_items import round_half_up


def _normalize_text(text: str) -> str:
    """Normalize text for comparison (R-11)."""
    text = text.lower()
    replacements = [('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')]
    for old, new in replacements:
        text = text.replace(old, new)
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    text = re.sub(r'[^a-z]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _is_donation(text: str) -> bool:
    """Check if text contains 'spende' or 'donation' as a word (R-39)."""
    if re.search(r'\bspende\b', text, re.IGNORECASE):
        return True
    if re.search(r'\bdonation\b', text, re.IGNORECASE):
        return True
    return False


def create_journal_entries(members: List[Dict[str, str]], open_items: List[Dict[str, str]],
                           allocations: List[Dict[str, str]], credits: Any,
                           expenses: List[Dict[str, str]], opening_balances: List[Dict[str, str]],
                           config: Dict[str, Any], event_fees: List[Dict[str, str]],
                           original_open_items: List[Dict[str, str]],
                           reminder_items: List[Dict[str, str]], return_items: List[Dict[str, str]],
                           unmatched: List[Dict[str, str]],
                           guest_event_fees: List[Dict[str, str]] = None,
                           payments_donations: List[Dict[str, str]] = None) -> tuple:
    """Create journal entries for all business events.

    R-50: Chart of accounts.
    R-51: Journal entries per event type.

    Args:
        original_open_items: Open items before payment allocation (used for fee entries).
        guest_event_fees: Guest event fee items for R-51 entry #11.

    Returns:
        A tuple of (journal_entries, trial_balance, closing).
    """
    if guest_event_fees is None:
        guest_event_fees = []

    year = config["year"]
    today = config["today"]

    # Use original_open_items for fee entries (before payment allocation)
    items_for_fees = original_open_items if original_open_items else open_items

    all_entries = []  # (date, type_number, text, debit, credit, amount)

    # Track booking_ids and their entry types for R-48 returns
    booking_id_entries = {}

    # Track donations for F-25 and R-39
    donations = []  # list of (booking_id, date, amount, sender)

    # === Type #1: Opening balance ===
    for ob in opening_balances:
        account = ob["account"]
        balance = float(ob["balance"])
        if balance == 0:
            continue
        if balance > 0:
            debit = account
            credit = "9100"
        else:
            debit = "9100"
            credit = account
        amount = format_amount(abs(balance))
        all_entries.append((f"{year}-01-01", 1, "Opening balance",
                           debit, credit, amount))

    # === Type #2: Year fees (from original open_items) ===
    for item in items_for_fees:
        if item["year"] == year and item["kind"] == "fee" and float(item["amount_original"]) > 0:
            text = f"Fee {item['year']} {item['member_id']}"
            amount = format_amount(float(item["amount_original"]))
            all_entries.append((item["date"], 2, text, "1100", "3000", amount))

    # === Type #3: Reminder or return fees (from current open_items) ===
    for item in open_items:
        if item["kind"] in ("reminder_fee", "return_fee") and float(item["amount_original"]) > 0 and item["year"] == year:
            if item["kind"] == "reminder_fee":
                text = f"Reminder fee {item['member_id']}"
            else:
                text = f"Return fee {item['member_id']}"
            amount = format_amount(float(item["amount_original"]))
            all_entries.append((item["date"], 3, text, "1100", "3100", amount))

    # === Type #4: Event fees (member) ===
    for item in event_fees:
        text = f"Event {item['event_id']} {item['member_id']}"
        amount_val = float(item["amount_original"])
        if amount_val > 0:
            amount = format_amount(amount_val)
            all_entries.append((item["date"], 4, text, "1100", "3200", amount))

    # === Type #11: Guest event fee (R-51, #11) ===
    for item in guest_event_fees:
        text = f"Event {item['event_id']} guest {item['reg_id']}"
        amount_val = float(item["amount_original"])
        if amount_val > 0:
            amount = format_amount(amount_val)
            all_entries.append((item["date"], 11, text, "1000", "3200", amount))

    # === Type #5: Payments (matched to items) ===
    # === Type #6: Credits ===
    payment_amounts = defaultdict(float)
    credit_amounts = defaultdict(float)
    payment_dates = {}

    for alloc in allocations:
        bid = alloc.get("booking_id", "")
        if not bid:
            continue
        rule = alloc.get("rule", "")
        if rule == "R-48":
            continue
        amount = float(alloc.get("amount", 0))
        if amount <= 0:
            continue
        item_kind = alloc.get("item_kind", "")
        date = alloc.get("date", "")
        if item_kind == "credit":
            credit_amounts[bid] += amount
        else:
            payment_amounts[bid] += amount
        if bid not in payment_dates:
            payment_dates[bid] = date

    for bid, amount in payment_amounts.items():
        if amount <= 0:
            continue
        date = payment_dates.get(bid, "")
        if date:
            all_entries.append((date, 5, f"Payment {bid}", "1020", "1100", format_amount(amount)))
            booking_id_entries[bid] = (5, "1020", "1100", amount, date, f"Payment {bid}")

    for bid, amount in credit_amounts.items():
        if amount <= 0:
            continue
        date = payment_dates.get(bid, "")
        if date:
            all_entries.append((date, 6, f"Credit {bid}", "1020", "2000", format_amount(amount)))
            booking_id_entries[bid] = (6, "1020", "2000", amount, date, f"Credit {bid}")

    # === Type #7: Credit used (R-47) ===
    for alloc in allocations:
        if alloc.get("rule") == "R-47":
            mid = alloc.get("member_id", "")
            amount = float(alloc.get("amount", 0))
            if amount > 0:
                date = alloc.get("date", today)
                all_entries.append((date, 7, f"Credit used {mid}", "2000", "1100", format_amount(amount)))

    # === Type #8: Unmatched receipt ===
    for unmatched_item in unmatched:
        bid = unmatched_item.get("booking_id", "")
        amount = float(unmatched_item.get("amount", 0))
        date = unmatched_item.get("date", "")
        if bid and amount > 0 and date:
            all_entries.append((date, 8, f"Unassigned {bid}", "1020", "2100", format_amount(amount)))
            booking_id_entries[bid] = (8, "1020", "2100", amount, date, f"Unassigned {bid}")

    # === Type #8 (donations): Donation journal entries (R-39, C22) ===
    # Process donations from payments module (already detected)
    if payments_donations:
        for d in payments_donations:
            bid = d.get("booking_id", "")
            amount = float(d.get("amount", 0))
            date = d.get("date", "")
            sender = d.get("sender", "")
            if bid and amount > 0 and date:
                all_entries.append((date, 8, f"Donation {bid}", "1020", "3300", format_amount(amount)))
                donations.append((bid, date, amount, sender))
                booking_id_entries[bid] = (8, "1020", "3300", amount, date, f"Donation {bid}")

    # Also check unmatched for donations not detected by payments
    for unmatched_item in unmatched:
        bid = unmatched_item.get("booking_id", "")
        amount = float(unmatched_item.get("amount", 0))
        date = unmatched_item.get("date", "")
        reference = unmatched_item.get("reference", "")
        sender = unmatched_item.get("sender", "")
        reason = unmatched_item.get("reason", "")

        if bid and amount > 0 and date and reason == "no_match":
            norm_ref = _normalize_text(reference)
            norm_sender = _normalize_text(sender)

            if _is_donation(norm_ref) or _is_donation(norm_sender):
                all_entries.append((date, 8, f"Donation {bid}", "1020", "3300", format_amount(amount)))
                donations.append((bid, date, amount, sender))
                booking_id_entries[bid] = (8, "1020", "3300", amount, date, f"Donation {bid}")

    # === Type #9: Returns (R-48) ===
    return_entries = []
    for alloc in allocations:
        if alloc.get("rule") == "R-48":
            bid = alloc.get("booking_id", "")
            amount = float(alloc.get("amount", 0))
            date = alloc.get("date", "")
            if bid and date and amount < 0:
                return_entries.append((bid, amount, date))

    for orig_bid, amount, date in return_entries:
        if orig_bid in booking_id_entries:
            entry_type, debit, credit, orig_amount, orig_date, orig_text = booking_id_entries[orig_bid]
            reversed_amount = format_amount(abs(amount))
            all_entries.append((date, 9, f"Return {orig_bid}", credit, debit, reversed_amount))
            donations = [(d_bid, d_date, d_amount, d_sender) for d_bid, d_date, d_amount, d_sender in donations if d_bid != orig_bid]
        else:
            reversed_amount = format_amount(abs(amount))
            all_entries.append((date, 9, f"Return {orig_bid}", "2100", "1020", reversed_amount))

    # === Type #10: Expenses ===
    for exp in expenses:
        account = exp.get("account", "")
        amount = float(exp.get("amount", 0))
        paid_from = exp.get("paid_from", "")
        receipt_id = exp.get("receipt_id", "")
        text = exp.get("text", "")
        date = exp.get("date", "")
        if paid_from == "cash":
            credit_acct = "1000"
        else:
            credit_acct = "1020"
        if amount > 0:
            all_entries.append((date, 10, f"Receipt {receipt_id} {text}", account, credit_acct, format_amount(amount)))

    # Sort all entries by date, type_number, text
    all_entries.sort(key=lambda x: (x[0], x[1], x[2]))

    # Build journal entries with sequential IDs
    journal_entries = []
    for i, (date, type_num, text, debit, credit, amount) in enumerate(all_entries, 1):
        journal_entries.append({
            "entry_id": str(i),
            "date": date,
            "debit": debit,
            "credit": credit,
            "amount": amount,
            "text": text,
        })

    # Build trial balance
    account_debits = defaultdict(float)
    account_credits = defaultdict(float)
    for entry in journal_entries:
        account_debits[entry["debit"]] += float(entry["amount"])
        account_credits[entry["credit"]] += float(entry["amount"])

    all_accounts = set(account_debits.keys()) | set(account_credits.keys())
    trial_balance = []
    for account in sorted(all_accounts):
        debit = round_half_up(account_debits[account])
        credit = round_half_up(account_credits[account])
        balance = round_half_up(debit - credit)
        trial_balance.append({
            "account": account,
            "debit": format_amount(debit),
            "credit": format_amount(credit),
            "balance": format_amount(balance),
        })

    # Build closing.json
    # income = sum of amounts where credit account is 3000-3999
    income = round_half_up(sum(float(entry["amount"])
                               for entry in journal_entries
                               if entry["credit"].startswith("3")))
    # expenses = sum of amounts where debit account is 4000-4999
    expense_total = round_half_up(sum(float(entry["amount"])
                                 for entry in journal_entries
                                 if entry["debit"].startswith("4")))
    result = round_half_up(income - expense_total)

    balances = {}
    for acct in ["1000", "1020", "1100", "2000", "2100"]:
        d = round_half_up(account_debits.get(acct, 0))
        c = round_half_up(account_credits.get(acct, 0))
        balances[acct] = round_half_up(d - c)

    closing_data = {
        "year": year,
        "income": float(format_amount(income)),
        "expenses": float(format_amount(expense_total)),
        "result": float(format_amount(result)),
        "balances": {k: float(format_amount(v)) for k, v in balances.items()},
    }

    return journal_entries, trial_balance, closing_data, donations
