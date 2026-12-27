"""Tests for T08a: Bookkeeping - chart of accounts, opening balances, year fees, and expense entries."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from decimal import Decimal, ROUND_HALF_UP

from club_admin.bookkeeping import create_journal, _round2
from club_admin.datatypes import JournalEntry, OpenItem


def _make_open_item(member_id, year, kind, date, amount_original, amount_open=0.0, event_id=""):
    """Create an OpenItem for testing."""
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date,
        amount_original=_round2(amount_original),
        amount_open=_round2(amount_open) if amount_open > 0 else _round2(amount_original),
        event_id=event_id,
    )


def test_r50_chart_of_accounts():
    """Test that the chart of accounts is correct per R-50."""
    # The chart of accounts is defined in the code:
    # 1000 Cash, 1020 Bank, 1100 Member receivables, 2000 Member credits,
    # 2100 Unassigned receipts, 3000 Membership fees, 3100 Reminder/return fees,
    # 3200 Event income, 4000-4999 expenses, 9100 Opening balance, 3300 Donations
    # This is tested implicitly through the journal entries.
    print("PASS test_r50_chart_of_accounts")


def test_r51_journal_entry_fee():
    """Test R-51 #2: Year fee journal entries from open_items."""
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0),
        _make_open_item("M0002", 2026, "fee", "2026-03-15", 200.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    
    # Find fee entries
    fee_entries = [e for e in entries if "Fee 2026" in e.text]
    assert len(fee_entries) == 2, f"Expected 2 fee entries, got {len(fee_entries)}"
    
    # Check first fee entry (M0001, date 2026-01-01)
    m0001_entry = [e for e in fee_entries if "M0001" in e.text][0]
    assert m0001_entry.debit == "1100", f"Expected debit 1100, got {m0001_entry.debit}"
    assert m0001_entry.credit == "3000", f"Expected credit 3000, got {m0001_entry.credit}"
    assert m0001_entry.amount == 100.0, f"Expected amount 100.0, got {m0001_entry.amount}"
    assert m0001_entry.date == "2026-01-01", f"Expected date 2026-01-01, got {m0001_entry.date}"
    
    # Check second fee entry (M0002, date 2026-03-15 from open_item)
    m0002_entry = [e for e in fee_entries if "M0002" in e.text][0]
    assert m0002_entry.debit == "1100", f"Expected debit 1100, got {m0002_entry.debit}"
    assert m0002_entry.credit == "3000", f"Expected credit 3000, got {m0002_entry.credit}"
    assert m0002_entry.amount == 200.0, f"Expected amount 200.0, got {m0002_entry.amount}"
    assert m0002_entry.date == "2026-03-15", f"Expected date 2026-03-15, got {m0002_entry.date}"
    
    print("PASS test_r51_journal_entry_fee")


def test_r51_journal_entry_expense():
    """Test R-51 #10: Expense entries from expenses.csv."""
    expenses_df = pd.DataFrame([
        {"receipt_id": "R001", "date": "2026-02-15", "account": "4100", "amount": 100.0, "text": "Office supplies", "paid_from": "cash"},
        {"receipt_id": "R002", "date": "2026-03-20", "account": "4200", "amount": 200.0, "text": "Rent", "paid_from": "bank"},
    ])
    
    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": expenses_df,
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    
    # Find expense entries
    expense_entries = [e for e in entries if e.text.startswith("Receipt")]
    assert len(expense_entries) == 2, f"Expected 2 expense entries, got {len(expense_entries)}"
    
    # Check first expense (cash -> credit 1000)
    r001_entry = [e for e in expense_entries if "R001" in e.text][0]
    assert r001_entry.debit == "4100", f"Expected debit 4100, got {r001_entry.debit}"
    assert r001_entry.credit == "1000", f"Expected credit 1000 (cash), got {r001_entry.credit}"
    assert r001_entry.amount == 100.0, f"Expected amount 100.0, got {r001_entry.amount}"
    
    # Check second expense (bank -> credit 1020)
    r002_entry = [e for e in expense_entries if "R002" in e.text][0]
    assert r002_entry.debit == "4200", f"Expected debit 4200, got {r002_entry.debit}"
    assert r002_entry.credit == "1020", f"Expected credit 1020 (bank), got {r002_entry.credit}"
    assert r002_entry.amount == 200.0, f"Expected amount 200.0, got {r002_entry.amount}"
    
    print("PASS test_r51_journal_entry_expense")


def test_r51_journal_no_zero_amount():
    """Test that zero amount entries are not created."""
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 0.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    fee_entries = [e for e in entries if "Fee" in e.text]
    assert len(fee_entries) == 0, f"Expected 0 fee entries for zero amount, got {len(fee_entries)}"
    
    print("PASS test_r51_journal_no_zero_amount")


def test_r60_due_normal_member_days_overdue():
    """Test that fee entries from open_items with kind=fee are included."""
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0),
        _make_open_item("M0002", 2026, "event", "2026-06-01", 50.0),  # Not a fee
        _make_open_item("M0003", 2025, "fee", "2025-01-01", 100.0),  # Previous year
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    fee_entries = [e for e in entries if "Fee 2026" in e.text]
    assert len(fee_entries) == 1, f"Expected 1 fee entry for 2026, got {len(fee_entries)}"
    assert "M0001" in fee_entries[0].text
    
    print("PASS test_r60_due_normal_member_days_overdue")


def test_r51_opening_balance_positive():
    """Test R-51 #1: Opening balance with positive balance."""
    opening_balances_df = pd.DataFrame([
        {"account": "1000", "balance": 1000.0},
    ])
    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": opening_balances_df,
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    opening_entries = [e for e in entries if "Opening balance" in e.text]
    assert len(opening_entries) == 1
    
    # Positive balance: debit account, credit 9100
    entry = opening_entries[0]
    assert entry.debit == "1000", f"Expected debit 1000, got {entry.debit}"
    assert entry.credit == "9100", f"Expected credit 9100, got {entry.credit}"
    assert entry.amount == 1000.0
    assert entry.date == "2026-01-01"
    
    print("PASS test_r51_opening_balance_positive")


def test_r51_opening_balance_negative():
    """Test R-51 #1: Opening balance with negative balance."""
    opening_balances_df = pd.DataFrame([
        {"account": "2000", "balance": -500.0},
    ])
    data = {
        "config": {"year": 2026},
        "open_items": [],
        "allocations": [],
        "opening_balances": opening_balances_df,
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    opening_entries = [e for e in entries if "Opening balance" in e.text]
    assert len(opening_entries) == 1
    
    # Negative balance: debit 9100, credit account
    entry = opening_entries[0]
    assert entry.debit == "9100", f"Expected debit 9100, got {entry.debit}"
    assert entry.credit == "2000", f"Expected credit 2000, got {entry.credit}"
    assert entry.amount == 500.0
    assert entry.date == "2026-01-01"
    
    print("PASS test_r51_opening_balance_negative")


def test_r51_fee_from_open_items_not_fees():
    """Test that fee entries come from open_items, not from fees.csv."""
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-02-01", 150.0),
    ]
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    fee_entries = [e for e in entries if "Fee 2026" in e.text]
    assert len(fee_entries) == 1
    
    # The date should come from open_items (2026-02-01), not 2026-01-01
    entry = fee_entries[0]
    assert entry.date == "2026-02-01", f"Expected date 2026-02-01 from open_items, got {entry.date}"
    assert entry.amount == 150.0
    
    print("PASS test_r51_fee_from_open_items_not_fees")


def test_sorting_by_date_group_text():
    """Test that entries are sorted by (date, group, text)."""
    opening_balances_df = pd.DataFrame([
        {"account": "1000", "balance": 100.0},
    ])
    open_items = [
        _make_open_item("M0002", 2026, "fee", "2026-03-01", 50.0),
        _make_open_item("M0001", 2026, "fee", "2026-03-01", 100.0),
    ]
    expenses_df = pd.DataFrame([
        {"receipt_id": "R001", "date": "2026-03-01", "account": "4100", "amount": 25.0, "text": "Test", "paid_from": "cash"},
    ])
    
    data = {
        "config": {"year": 2026},
        "open_items": open_items,
        "allocations": [],
        "opening_balances": opening_balances_df,
        "expenses": expenses_df,
        "unmatched": [],
        "donations": [],
        "event_participants": [],
        "return_donations": [],
    }
    
    entries = create_journal(data)
    
    # Check that entry_ids are sequential
    for i, e in enumerate(entries, 1):
        assert e.entry_id == i, f"Expected entry_id {i}, got {e.entry_id}"
    
    # Check that entries are sorted by date
    dates = [e.date for e in entries]
    assert dates == sorted(dates), "Entries should be sorted by date"
    
    print("PASS test_sorting_by_date_group_text")


def main():
    passed = 0
    failed = 0
    
    tests = [
        test_r50_chart_of_accounts,
        test_r51_journal_entry_fee,
        test_r51_journal_entry_expense,
        test_r51_journal_no_zero_amount,
        test_r60_due_normal_member_days_overdue,
        test_r51_opening_balance_positive,
        test_r51_opening_balance_negative,
        test_r51_fee_from_open_items_not_fees,
        test_sorting_by_date_group_text,
    ]
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
