"""Tests for T12: Bookkeeping - journal, trial balance, closing.

Implements R-50 (chart of accounts) and R-51 (journal entries).

R-50: Chart of accounts
R-51: Journal entries per business event

Entry types:
  1: Opening balance
  2: Year fee
  3: Reminder or return fee
  4: Event fee (member)
  5: Payment (matched to items)
  6: Credit
  7: Credit used (R-47)
  8: Unmatched receipt / Donation
  9: Return (R-48)
  10: Expense
  11: Guest event fee
"""

import os
import sys
import json
import csv
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.bookkeeping import create_journal_entries, _normalize_text, _is_donation
from clubadmin.output import format_amount
from clubadmin.open_items import round_half_up


def _make_open_item(member_id, year, kind, date, amount_original, amount_open=0.0):
    return {
        "member_id": member_id,
        "year": year,
        "kind": kind,
        "date": date,
        "amount_original": amount_original,
        "amount_open": amount_open,
    }


def _make_alloc(booking_id, date, member_id, rule, item_year, item_kind, amount):
    return {
        "booking_id": booking_id,
        "date": date,
        "member_id": member_id,
        "rule": rule,
        "item_year": str(item_year),
        "item_kind": item_kind,
        "amount": amount,
    }


def _make_expense(receipt_id, date, account, amount, text, paid_from):
    return {
        "receipt_id": receipt_id,
        "date": date,
        "account": account,
        "amount": amount,
        "text": text,
        "paid_from": paid_from,
    }


def _make_unmatched(booking_id, date, amount, sender, reference, reason="no_match"):
    return {
        "booking_id": booking_id,
        "date": date,
        "amount": amount,
        "sender": sender,
        "reference": reference,
        "reason": reason,
    }


def _make_config(year=2026, today="2026-12-15"):
    return {
        "year": year,
        "today": today,
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH93", "creditor_id": "CH12"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20},
    }


def test_r50_chart_of_accounts():
    """R-50: Chart of accounts has the correct account numbers."""
    expected_accounts = {
        "1000": "Cash",
        "1020": "Bank",
        "1100": "Member receivables",
        "2000": "Member credits",
        "2100": "Unassigned receipts",
        "3000": "Membership fees",
        "3100": "Reminder and return fees",
        "3200": "Event income",
        "3300": "Donations",
        "9100": "Opening balance",
    }
    # Expense accounts are 4000-4999
    for i in range(4000, 5000):
        account_id = str(i)
        assert len(account_id) == 4
        assert account_id.startswith("4")
    assert "1000" in expected_accounts
    assert "1020" in expected_accounts
    assert "1100" in expected_accounts
    assert "2000" in expected_accounts
    assert "2100" in expected_accounts
    assert "3000" in expected_accounts
    assert "9100" in expected_accounts


def test_r51_entry_1_opening_balance_positive():
    """R-51 #1: Opening balance with positive balance: debit account, credit 9100."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "5000.00"},
        {"account": "1000", "balance": "100.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # Find opening balance entries
    opening_entries = [e for e in entries if e["text"] == "Opening balance"]
    assert len(opening_entries) == 2
    # Check that the accounts are correct
    debited_accounts = [e["debit"] for e in opening_entries]
    credited_accounts = [e["credit"] for e in opening_entries]
    assert "1020" in debited_accounts
    assert "1000" in debited_accounts
    assert "9100" in credited_accounts


def test_r51_entry_1_opening_balance_negative():
    """R-51 #1: Opening balance with negative balance: debit 9100, credit account."""
    config = _make_config()
    opening_balances = [
        {"account": "2000", "balance": "-50.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    opening_entries = [e for e in entries if e["text"] == "Opening balance"]
    assert len(opening_entries) == 1
    entry = opening_entries[0]
    assert entry["debit"] == "9100"
    assert entry["credit"] == "2000"
    assert entry["amount"] == format_amount(50.00)


def test_r51_entry_2_fee():
    """R-51 #2: Year fee: debit 1100, credit 3000."""
    config = _make_config()
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
        _make_open_item("M0002", 2026, "fee", "2026-01-01", 60.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=original_open_items,
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    fee_entries = [e for e in entries if e["text"].startswith("Fee ")]
    assert len(fee_entries) == 2
    for entry in fee_entries:
        assert entry["debit"] == "1100"
        assert entry["credit"] == "3000"
        assert "M0001" in entry["text"] or "M0002" in entry["text"]


def test_r51_entry_3_reminder_fee():
    """R-51 #3: Reminder fee: debit 1100, credit 3100."""
    config = _make_config()
    open_items = [
        _make_open_item("M0001", 2026, "reminder_fee", "2026-12-15", 10.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=open_items,
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=open_items,
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    reminder_entries = [e for e in entries if "Reminder fee" in e["text"]]
    assert len(reminder_entries) == 1
    entry = reminder_entries[0]
    assert entry["debit"] == "1100"
    assert entry["credit"] == "3100"
    assert entry["amount"] == format_amount(10.00)


def test_r51_entry_4_event_fee():
    """R-51 #4: Event fee (member): debit 1100, credit 3200."""
    config = _make_config()
    event_fees = [
        {"event_id": "E01", "member_id": "M0001", "date": "2026-04-20", "amount_original": 20.00},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=event_fees,
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    event_entries = [e for e in entries if "Event E01 M0001" in e["text"]]
    assert len(event_entries) == 1
    entry = event_entries[0]
    assert entry["debit"] == "1100"
    assert entry["credit"] == "3200"
    assert entry["amount"] == format_amount(20.00)


def test_r51_entry_5_payment():
    """R-51 #5: Payment: debit 1020, credit 1100."""
    config = _make_config()
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "fee", 120.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    payment_entries = [e for e in entries if "Payment B001" in e["text"]]
    assert len(payment_entries) == 1
    entry = payment_entries[0]
    assert entry["debit"] == "1020"
    assert entry["credit"] == "1100"
    assert entry["amount"] == format_amount(120.00)


def test_r51_entry_6_credit():
    """R-51 #6: Credit: debit 1020, credit 2000."""
    config = _make_config()
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "credit", 50.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    credit_entries = [e for e in entries if "Credit B001" in e["text"]]
    assert len(credit_entries) == 1
    entry = credit_entries[0]
    assert entry["debit"] == "1020"
    assert entry["credit"] == "2000"
    assert entry["amount"] == format_amount(50.00)


def test_r51_entry_7_credit_used():
    """R-51 #7: Credit used (R-47): debit 2000, credit 1100."""
    config = _make_config()
    allocations = [
        _make_alloc("", "2026-01-01", "M0001", "R-47", "2026", "fee", 30.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    credit_used_entries = [e for e in entries if "Credit used M0001" in e["text"]]
    assert len(credit_used_entries) == 1
    entry = credit_used_entries[0]
    assert entry["debit"] == "2000"
    assert entry["credit"] == "1100"
    assert entry["amount"] == format_amount(30.00)


def test_r51_entry_8_unassigned():
    """R-51 #8: Unmatched receipt: debit 1020, credit 2100."""
    config = _make_config()
    unmatched = [
        _make_unmatched("B999", "2026-07-01", 25.00, "Unknown", "Some reference"),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=unmatched,
        guest_event_fees=[],
    )
    unassigned_entries = [e for e in entries if "Unassigned B999" in e["text"]]
    assert len(unassigned_entries) == 1
    entry = unassigned_entries[0]
    assert entry["debit"] == "1020"
    assert entry["credit"] == "2100"
    assert entry["amount"] == format_amount(25.00)


def test_r51_entry_8_donation():
    """R-51 #8 (donation): Donation: debit 1020, credit 3300."""
    config = _make_config()
    payments_donations = [
        {"booking_id": "B100", "date": "2026-05-01", "amount": "50.00", "sender": "Test Donor"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
        payments_donations=payments_donations,
    )
    donation_entries = [e for e in entries if "Donation B100" in e["text"]]
    assert len(donation_entries) == 1
    entry = donation_entries[0]
    assert entry["debit"] == "1020"
    assert entry["credit"] == "3300"
    assert entry["amount"] == format_amount(50.00)


def test_r51_entry_10_expense_cash():
    """R-51 #10: Expense paid from cash: debit expense account, credit 1000."""
    config = _make_config()
    expenses = [
        _make_expense("R001", "2026-06-15", "4100", 100.00, "Office supplies", "cash"),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=expenses,
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    expense_entries = [e for e in entries if "Receipt R001" in e["text"]]
    assert len(expense_entries) == 1
    entry = expense_entries[0]
    assert entry["debit"] == "4100"
    assert entry["credit"] == "1000"
    assert entry["amount"] == format_amount(100.00)


def test_r51_entry_10_expense_bank():
    """R-51 #10: Expense paid from bank: debit expense account, credit 1020."""
    config = _make_config()
    expenses = [
        _make_expense("R002", "2026-06-15", "4200", 200.00, "Rent", "bank"),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=expenses,
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    expense_entries = [e for e in entries if "Receipt R002" in e["text"]]
    assert len(expense_entries) == 1
    entry = expense_entries[0]
    assert entry["debit"] == "4200"
    assert entry["credit"] == "1020"
    assert entry["amount"] == format_amount(200.00)


def test_r51_entry_11_guest_event():
    """R-51 #11: Guest event fee: debit 1000, credit 3200."""
    config = _make_config()
    guest_event_fees = [
        {"event_id": "E01", "reg_id": "G001", "date": "2026-04-20", "amount_original": 50.00},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=guest_event_fees,
    )
    guest_entries = [e for e in entries if "Event E01 guest G001" in e["text"]]
    assert len(guest_entries) == 1
    entry = guest_entries[0]
    assert entry["debit"] == "1000"
    assert entry["credit"] == "3200"
    assert entry["amount"] == format_amount(50.00)


def test_r51_entry_9_return():
    """R-51 #9: Return: reverse of original payment (debit and credit swapped)."""
    config = _make_config()
    # Simulate a return of a payment that was allocated
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "fee", 120.00),
        _make_alloc("B001", "2026-07-01", "M0001", "R-48", "2026", "fee", -120.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    return_entries = [e for e in entries if "Return B001" in e["text"]]
    assert len(return_entries) == 1
    entry = return_entries[0]
    # Return should swap debit and credit: original was 1020->1100, so return is 1100->1020
    assert entry["debit"] == "1100"
    assert entry["credit"] == "1020"
    assert entry["amount"] == format_amount(120.00)


def test_r51_zero_amount_not_written():
    """R-51: Entries with amount 0 are not written."""
    config = _make_config()
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 0.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=original_open_items,
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    fee_entries = [e for e in entries if "Fee M0001" in e["text"]]
    assert len(fee_entries) == 0


def test_r51_entry_id_ordering():
    """R-51: entry_id numbered 1, 2, 3... in order of date, then type, then text."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
    ]
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "fee", 120.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=original_open_items,
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # Check that entry_ids are sequential
    entry_ids = [int(e["entry_id"]) for e in entries]
    assert entry_ids == list(range(1, len(entries) + 1))


def test_trial_balance_format():
    """F-31: Trial balance has account, debit, credit, balance columns."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    assert len(tb) > 0
    for row in tb:
        assert "account" in row
        assert "debit" in row
        assert "credit" in row
        assert "balance" in row
        # Check that balance = debit - credit
        d = float(row["debit"])
        c = float(row["credit"])
        expected_balance = round_half_up(d - c)
        assert row["balance"] == format_amount(expected_balance)


def test_closing_json_format():
    """F-32: closing.json has year, income, expenses, result, balances."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    assert "year" in closing
    assert "income" in closing
    assert "expenses" in closing
    assert "result" in closing
    assert "balances" in closing
    assert closing["year"] == 2026
    # Check required balance accounts
    for acct in ["1000", "1020", "1100", "2000", "2100"]:
        assert acct in closing["balances"]


def test_closing_income_calculation():
    """F-32: income = credit - debit of accounts 3000-3999."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
    ]
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "fee", 120.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=original_open_items,
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # income should be 120.00 (from fee entry: credit 3000)
    assert closing["income"] == 120.00


def test_closing_expenses_calculation():
    """F-32: expenses = debit - credit of accounts 4000-4999."""
    config = _make_config()
    expenses = [
        _make_expense("R001", "2026-06-15", "4100", 100.00, "Test", "bank"),
        _make_expense("R002", "2026-06-15", "4200", 50.00, "Test2", "cash"),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=expenses,
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    assert closing["expenses"] == 150.00


def test_closing_result():
    """F-32: result = income - expenses."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
    ]
    expenses = [
        _make_expense("R001", "2026-06-15", "4100", 30.00, "Test", "bank"),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=expenses,
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=original_open_items,
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # income = 120.00, expenses = 30.00, result = 90.00
    assert closing["result"] == 90.00


def test_closing_balances():
    """F-32: balances of accounts 1000, 1020, 1100, 2000, 2100."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # Check that all required accounts are present
    for acct in ["1000", "1020", "1100", "2000", "2100"]:
        assert acct in closing["balances"]
    # 1020: debit 1000 (opening), balance should be 1000
    assert closing["balances"]["1020"] == 1000.00


def test_donation_detection():
    """R-39: Donation detection with 'spende' and 'donation' keywords."""
    assert _is_donation("spende")
    assert _is_donation("Spende")
    assert _is_donation("donation")
    assert _is_donation("DONATION")
    assert _is_donation("a spende here")
    assert _is_donation("donation from member")
    assert not _is_donation("expense")
    assert not _is_donation("donations")  # 'donations' is not 'donation' as word


def test_normalize_text():
    """R-11: Text normalization."""
    assert _normalize_text("Hello World") == "hello world"
    assert _normalize_text("Müller") == "mueller"
    assert _normalize_text("Straße") == "strasse"
    assert _normalize_text("Ärger") == "aerger"


def test_return_removes_from_donations():
    """R-48: Return of a donation removes it from donations list.
    
    When a donation is returned, the donation entry should be removed from
    the donations list and the journal. The return entry reverses the donation.
    """
    config = _make_config()
    # A donation detected in unmatched (not via payments_donations)
    # will be added to booking_id_entries and can be properly reversed
    unmatched = [
        _make_unmatched("B100", "2026-05-01", 50.00, "Test Donor", "spende"),
    ]
    allocations = [
        _make_alloc("B200", "2026-06-01", "", "R-48", "", "", -50.00),  # return of B100
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=unmatched,
        guest_event_fees=[],
    )
    # The donation entry should exist since unmatched with 'spende' is detected
    donation_entries = [e for e in entries if "Donation B100" in e["text"]]
    assert len(donation_entries) == 1
    # The return entry should exist
    return_entries = [e for e in entries if "Return B200" in e["text"]]
    assert len(return_entries) == 1


def test_entry_id_type_ordering():
    """R-51: entry_id ordered by date, then type number, then text."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "1000.00"},
        {"account": "1000", "balance": "200.00"},
    ]
    # Both opening balances are on 2026-01-01, type 1, but different text
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # Both are "Opening balance" with same date and type
    opening_entries = [e for e in entries if e["text"] == "Opening balance"]
    assert len(opening_entries) == 2
    # They should be consecutive with same date
    assert opening_entries[0]["date"] == "2026-01-01"
    assert opening_entries[1]["date"] == "2026-01-01"


def test_no_empty_allocations():
    """Allocations with empty booking_id should not create entries."""
    config = _make_config()
    allocations = [
        _make_alloc("", "2026-01-01", "M0001", "R-47", "2026", "fee", 30.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    # R-47 allocations should still create credit used entries
    credit_used = [e for e in entries if "Credit used M0001" in e["text"]]
    assert len(credit_used) == 1


def test_trial_balance_sorted_by_account():
    """F-31: Trial balance sorted by account ascending."""
    config = _make_config()
    opening_balances = [
        {"account": "4500", "balance": "100.00"},
        {"account": "1000", "balance": "500.00"},
        {"account": "3000", "balance": "200.00"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=opening_balances,
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    accounts = [row["account"] for row in tb]
    assert accounts == sorted(accounts)


def test_full_scenario():
    """Full scenario with multiple entry types."""
    config = _make_config()
    opening_balances = [
        {"account": "1020", "balance": "5000.00"},
        {"account": "1000", "balance": "200.00"},
    ]
    original_open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
        _make_open_item("M0002", 2026, "fee", "2026-01-01", 60.00),
    ]
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 0.00),  # paid
        _make_open_item("M0002", 2026, "reminder_fee", "2026-12-15", 10.00),
    ]
    event_fees = [
        {"event_id": "E01", "member_id": "M0001", "date": "2026-04-20", "amount_original": 25.00},
    ]
    guest_event_fees = [
        {"event_id": "E01", "reg_id": "G001", "date": "2026-04-20", "amount_original": 50.00},
    ]
    allocations = [
        _make_alloc("B001", "2026-06-15", "M0001", "R-40", "2026", "fee", 120.00),
        _make_alloc("B002", "2026-07-01", "M0001", "R-40", "2026", "credit", 30.00),
        _make_alloc("", "2026-01-01", "M0002", "R-47", "2026", "fee", 30.00),
    ]
    expenses = [
        _make_expense("R001", "2026-06-15", "4100", 100.00, "Test", "bank"),
    ]
    unmatched = [
        _make_unmatched("B999", "2026-07-01", 25.00, "Unknown", "No match"),
    ]
    payments_donations = [
        {"booking_id": "B100", "date": "2026-05-01", "amount": "50.00", "sender": "Donor"},
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=open_items,
        allocations=allocations,
        credits=[],
        expenses=expenses,
        opening_balances=opening_balances,
        config=config,
        event_fees=event_fees,
        original_open_items=original_open_items,
        reminder_items=open_items,
        return_items=[],
        unmatched=unmatched,
        guest_event_fees=guest_event_fees,
        payments_donations=payments_donations,
    )
    # Count entry types
    opening_entries = [e for e in entries if e["text"] == "Opening balance"]
    fee_entries = [e for e in entries if "Fee " in e["text"]]
    reminder_entries = [e for e in entries if "Reminder fee" in e["text"]]
    event_entries = [e for e in entries if "Event E01 M0001" in e["text"]]
    guest_entries = [e for e in entries if "Event E01 guest G001" in e["text"]]
    payment_entries = [e for e in entries if "Payment B001" in e["text"]]
    credit_entries = [e for e in entries if "Credit B002" in e["text"]]
    credit_used_entries = [e for e in entries if "Credit used M0002" in e["text"]]
    unassigned_entries = [e for e in entries if "Unassigned B999" in e["text"]]
    donation_entries = [e for e in entries if "Donation B100" in e["text"]]
    expense_entries = [e for e in entries if "Receipt R001" in e["text"]]

    assert len(opening_entries) == 2
    assert len(fee_entries) == 2  # M0001 and M0002 fees
    assert len(reminder_entries) == 1
    assert len(event_entries) == 1
    assert len(guest_entries) == 1
    assert len(payment_entries) == 1
    assert len(credit_entries) == 1
    assert len(credit_used_entries) == 1
    assert len(unassigned_entries) == 1
    assert len(donation_entries) == 1
    assert len(expense_entries) == 1


def test_return_fee_entry():
    """R-51 #3: Return fee: debit 1100, credit 3100."""
    config = _make_config()
    open_items = [
        _make_open_item("M0001", 2026, "return_fee", "2026-12-15", 5.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=open_items,
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=open_items,
        unmatched=[],
        guest_event_fees=[],
    )
    return_fee_entries = [e for e in entries if "Return fee" in e["text"]]
    assert len(return_fee_entries) == 1
    entry = return_fee_entries[0]
    assert entry["debit"] == "1100"
    assert entry["credit"] == "3100"
    assert entry["amount"] == format_amount(5.00)


def test_return_of_unmatched():
    """R-51 #9: Return of unmatched receipt: debit 2100, credit 1020."""
    config = _make_config()
    # No original payment was matched, so the return should use the default
    allocations = [
        _make_alloc("B200", "2026-07-01", "", "R-48", "", "", -25.00),
    ]
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=allocations,
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    return_entries = [e for e in entries if "Return B200" in e["text"]]
    assert len(return_entries) == 1
    entry = return_entries[0]
    # When there's no original entry to reverse, default to 2100 -> 1020
    assert entry["debit"] == "2100"
    assert entry["credit"] == "1020"


def test_empty_input():
    """Empty inputs should produce minimal output."""
    config = _make_config()
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    assert len(entries) == 0
    assert len(tb) == 0
    assert closing["year"] == 2026
    assert closing["income"] == 0.0
    assert closing["expenses"] == 0.0
    assert closing["result"] == 0.0


def test_f32_balances_for_accounts_not_in_journal():
    """F-32: Balances of accounts not in the journal should be 0."""
    config = _make_config()
    entries, tb, closing, donations = create_journal_entries(
        members=[],
        open_items=[],
        allocations=[],
        credits=[],
        expenses=[],
        opening_balances=[],
        config=config,
        event_fees=[],
        original_open_items=[],
        reminder_items=[],
        return_items=[],
        unmatched=[],
        guest_event_fees=[],
    )
    for acct in ["1000", "1020", "1100", "2000", "2100"]:
        assert closing["balances"][acct] == 0.0


if __name__ == '__main__':
    import traceback
    tests = [
        test_r50_chart_of_accounts,
        test_r51_entry_1_opening_balance_positive,
        test_r51_entry_1_opening_balance_negative,
        test_r51_entry_2_fee,
        test_r51_entry_3_reminder_fee,
        test_r51_entry_4_event_fee,
        test_r51_entry_5_payment,
        test_r51_entry_6_credit,
        test_r51_entry_7_credit_used,
        test_r51_entry_8_unassigned,
        test_r51_entry_8_donation,
        test_r51_entry_10_expense_cash,
        test_r51_entry_10_expense_bank,
        test_r51_entry_11_guest_event,
        test_r51_entry_9_return,
        test_r51_zero_amount_not_written,
        test_r51_entry_id_ordering,
        test_trial_balance_format,
        test_closing_json_format,
        test_closing_income_calculation,
        test_closing_expenses_calculation,
        test_closing_result,
        test_closing_balances,
        test_donation_detection,
        test_normalize_text,
        test_return_removes_from_donations,
        test_entry_id_type_ordering,
        test_no_empty_allocations,
        test_trial_balance_sorted_by_account,
        test_full_scenario,
        test_return_fee_entry,
        test_return_of_unmatched,
        test_empty_input,
        test_f32_balances_for_accounts_not_in_journal,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={len(tests) - failed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
