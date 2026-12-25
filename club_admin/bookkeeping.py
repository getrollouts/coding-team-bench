"""Module T11: Bookkeeping.

Implements:
- create_bookkeeping: Section 7, R-50, R-51
"""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import (
    Allocation, BankLine, Collection, Config, Credit,
    Expense, EventParticipant, JournalEntry, OpenItem,
    OpeningBalance, Reminder, TrialBalance,
)


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def create_bookkeeping(
    config: Config,
    open_items: list[OpenItem],
    allocations: list[Allocation],
    reminders: list[Reminder],
    expenses: list[Expense],
    opening_balances: list[OpeningBalance],
    participants: list[EventParticipant],
    unmatched_lines: list[BankLine],
    credits_used: list[Credit],
    collections: list[Collection],
    returns: list[BankLine],
    donations: list = None,
) -> tuple[list[JournalEntry], list[TrialBalance], dict]:
    if donations is None:
        donations = []
    """Create bookkeeping journal, trial balance, and closing."""
    year = config.year
    today = config.today
    creditor = config.creditor

    journal_entries: list[JournalEntry] = []

    def add_entry(date, step, debit, credit, amount, text):
        entry = JournalEntry(
            entry_id=0,
            date=date,
            debit=debit,
            credit=credit,
            amount=round_amount(amount),
            text=text,
        )
        journal_entries.append((entry, (date, step, text)))

    # 1. Opening balance entries
    for ob in opening_balances:
        balance = ob.balance
        account = ob.account
        if balance > 0:
            add_entry(f"{year}-01-01", 1, account, "9100", balance, "Opening balance")
        elif balance < 0:
            add_entry(f"{year}-01-01", 1, "9100", account, abs(balance), "Opening balance")

    # 2. Year fee items -> 1100 / 3000
    for item in open_items:
        if item.kind == "fee" and item.year == year:
            if item.amount_original > 0:
                add_entry(item.date, 2, "1100", "3000", item.amount_original, f"Fee {item.year} {item.member_id}")

    # 3. Reminder or return fee -> 1100 / 3100
    for rem in reminders:
        if rem.fee > 0:
            add_entry(today[:10], 3, "1100", "3100", rem.fee, f"Reminder fee {rem.member_id}")

    # 4. Event fee (member) -> 1100 / 3200
    # Sort participants by event_id, then member_id for consistent ordering
    sorted_participants = sorted(participants, key=lambda p: (p.event_id, p.member_id or ""))
    for p in sorted_participants:
        if p.status in ("place", "cancelled_late") and p.fee > 0 and p.member_id:
            add_entry(p.event_date, 4, "1100", "3200", p.fee, f"Event {p.event_id} {p.member_id}")

    # 5. Part of a payment that paid items -> 1020 / 1100
    # Combine allocations with same booking_id into single entry, using first allocation date
    # Exclude credit allocations (item_kind == "credit") - those go to step 6
    # Payments first, then R-47 credit used
    payment_data: dict[str, tuple] = {}  # booking_id -> (date, total)
    credit_used_data: dict[str, tuple] = {}  # member_id -> (date, total)
    for alloc in allocations:
        if alloc.amount > 0 and alloc.rule != "R-47" and alloc.item_kind != "credit":
            if alloc.booking_id:
                if alloc.booking_id not in payment_data:
                    payment_data[alloc.booking_id] = (alloc.date, 0)
                payment_data[alloc.booking_id] = (payment_data[alloc.booking_id][0], payment_data[alloc.booking_id][1] + alloc.amount)
        if alloc.amount > 0 and alloc.rule == "R-47":
            mid = alloc.member_id
            if mid not in credit_used_data:
                credit_used_data[mid] = (alloc.date, 0)
            credit_used_data[mid] = (credit_used_data[mid][0], credit_used_data[mid][1] + alloc.amount)
    # Sort payments by date, then booking_id
    for booking_id, (date, total) in sorted(payment_data.items(), key=lambda x: (x[1][0], x[0])):
        add_entry(date, 5, "1020", "1100", total, f"Payment {booking_id}")
    # Sort credit used by date, then member_id - this is step 7 per R-51
    for member_id, (date, total) in sorted(credit_used_data.items(), key=lambda x: (x[1][0], x[0])):
        add_entry(date, 7, "2000", "1100", total, f"Credit used {member_id}")

    # 6. Part of a payment that became credit -> 1020 / 2000
    credit_data: dict[str, tuple] = {}  # booking_id -> (date, total)
    for alloc in allocations:
        if alloc.item_kind == "credit" and alloc.amount > 0:
            if alloc.booking_id:
                if alloc.booking_id not in credit_data:
                    credit_data[alloc.booking_id] = (alloc.date, 0)
                credit_data[alloc.booking_id] = (credit_data[alloc.booking_id][0], credit_data[alloc.booking_id][1] + alloc.amount)
    for booking_id, (date, total) in sorted(credit_data.items(), key=lambda x: (x[1][0], x[0])):
        add_entry(date, 6, "1020", "2000", total, f"Credit {booking_id}")

    # 7. Unmatched receipt -> 1020 / 2100
    for line in unmatched_lines:
        if line.amount > 0:
            add_entry(line.date, 7, "1020", "2100", line.amount, f"Unassigned {line.booking_id}")

    # 8. Donations -> 1020 / 3300
    for d in donations:
        if d.amount > 0:
            add_entry(d.date, 8, "1020", "3300", d.amount, f"Donation {d.booking_id}")

    # 9. Returns: reverse of entries 5, 6 or 8
    for ret in returns:
        if ret.is_return and ret.amount < 0:
            orig_amount = abs(ret.amount)
            add_entry(ret.date, 9, "1100", "1020", orig_amount, f"Return {ret.booking_id}")

    # 10. Expense -> expense account / 1000 or 1020
    for exp in expenses:
        paid_from = exp.paid_from
        credit_account = "1000" if paid_from == "cash" else "1020"
        add_entry(exp.date, 10, exp.account, credit_account, exp.amount, f"Receipt {exp.receipt_id} {exp.text}")

    # 11. Guest event fee (paid in cash) -> 1000 / 3200
    # Sort by event_id, then reg_id for consistent ordering
    guest_participants = [p for p in participants if p.status in ("place", "cancelled_late") and p.fee > 0 and not p.member_id]
    guest_participants.sort(key=lambda p: (p.event_id, p.reg_id or ""))
    for p in guest_participants:
        add_entry(p.event_date, 11, "1000", "3200", p.fee, f"Event {p.event_id} guest {p.reg_id}")

    # Sort journal entries by date, then by step number, then by text
    journal_entries.sort(key=lambda x: (x[1][0], x[1][1], x[1][2]))

    # Re-number entry_id after sorting
    for i, (entry, _) in enumerate(journal_entries, 1):
        entry.entry_id = i

    # Build trial balance
    account_debit: dict[str, float] = defaultdict(float)
    account_credit: dict[str, float] = defaultdict(float)

    for entry, _ in journal_entries:
        account_debit[entry.debit] += entry.amount
        account_credit[entry.credit] += entry.amount

    trial_balance: list[TrialBalance] = []
    for account in sorted(set(list(account_debit.keys()) + list(account_credit.keys()))):
        debit = round_amount(account_debit.get(account, 0))
        credit = round_amount(account_credit.get(account, 0))
        balance = round_amount(debit - credit)
        trial_balance.append(TrialBalance(
            account=account,
            debit=debit,
            credit=credit,
            balance=balance,
        ))

    # Build closing.json
    income = 0.0
    for account in account_credit:
        if account.startswith("3"):
            income += account_credit[account]
    for account in account_debit:
        if account.startswith("3"):
            income -= account_debit[account]

    expenses_total = 0.0
    for account in account_debit:
        if account.startswith("4"):
            expenses_total += account_debit[account]
    for account in account_credit:
        if account.startswith("4"):
            expenses_total -= account_credit[account]

    result = round_amount(income - expenses_total)

    balances = {}
    for tb in trial_balance:
        if tb.account in ("1000", "1020", "1100", "2000", "2100"):
            balances[tb.account] = round_amount(tb.balance)

    closing = {
        "year": year,
        "income": round_amount(income),
        "expenses": round_amount(expenses_total),
        "result": result,
        "balances": balances,
    }

    # Extract just the JournalEntry objects for return
    entries_only = [entry for entry, _ in journal_entries]
    return entries_only, trial_balance, closing
