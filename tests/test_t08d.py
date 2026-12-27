#!/usr/bin/env python3
"""Tests for T08d: Bookkeeping - trial balance, closing.json, and entry_id assignment."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import csv
import tempfile
import pandas as pd
from club_admin.bookkeeping import create_journal, write_journal, write_trial_balance, write_closing, _round2
from club_admin.datatypes import OpenItem, EventParticipant, JournalEntry


def _make_open_item(member_id, year, kind, date, amount_original, amount_open=0.0, event_id=""):
    return OpenItem(
        member_id=member_id, year=year, kind=kind, date=date,
        amount_original=_round2(amount_original),
        amount_open=_round2(amount_open) if amount_open > 0 else _round2(amount_original),
        event_id=event_id,
    )


def _make_data(open_items=None, allocations=None, unmatched=None, donations=None,
               return_donations=None, opening_balances=None, expenses=None,
               event_participants=None, events_df=None):
    result = {
        "config": {"year": 2026},
        "open_items": open_items if open_items is not None else [],
        "allocations": allocations if allocations is not None else [],
        "opening_balances": opening_balances if opening_balances is not None else pd.DataFrame(columns=["account", "balance"]),
        "expenses": expenses if expenses is not None else pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": unmatched if unmatched is not None else [],
        "donations": donations if donations is not None else [],
        "event_participants": event_participants if event_participants is not None else [],
        "return_donations": return_donations if return_donations is not None else [],
        "events": events_df if events_df is not None else pd.DataFrame(columns=["event_id", "name", "date", "capacity", "fee_member", "fee_guest", "deadline"]),
    }
    return result


def test_entry_id_sequential_starting_from_1():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    data = _make_data(open_items=open_items)
    entries = create_journal(data)
    assert len(entries) > 0
    for i, e in enumerate(entries, 1):
        assert e.entry_id == i, f"Expected entry_id {i}, got {e.entry_id}"
    print("PASS test_entry_id_sequential_starting_from_1")


def test_entry_id_sorted_by_date_group_text():
    open_items = [
        _make_open_item("M0002", 2026, "fee", "2026-03-01", 50.0),
        _make_open_item("M0001", 2026, "fee", "2026-03-01", 100.0),
    ]
    expenses_df = pd.DataFrame([{
        "receipt_id": "R001", "date": "2026-03-01", "account": "4100",
        "amount": 25.0, "text": "Test", "paid_from": "cash"
    }])
    data = _make_data(open_items=open_items, expenses=expenses_df)
    entries = create_journal(data)
    dates = [e.date for e in entries]
    assert dates == sorted(dates), "Entries should be sorted by date"
    for i, e in enumerate(entries, 1):
        assert e.entry_id == i, f"Expected entry_id {i}, got {e.entry_id}"
    print("PASS test_entry_id_sorted_by_date_group_text")


def test_entry_id_group_ordering():
    opening_balances_df = pd.DataFrame([{"account": "1000", "balance": 100.0}])
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-03-01", 100.0)]
    expenses_df = pd.DataFrame([{
        "receipt_id": "R001", "date": "2026-03-01", "account": "4100",
        "amount": 25.0, "text": "Test", "paid_from": "cash"
    }])
    data = _make_data(open_items=open_items, opening_balances=opening_balances_df, expenses=expenses_df)
    entries = create_journal(data)
    opening_entries = [e for e in entries if "Opening balance" in e.text]
    fee_entries = [e for e in entries if "Fee 2026" in e.text]
    expense_entries = [e for e in entries if "Receipt" in e.text]
    assert len(opening_entries) == 1
    assert len(fee_entries) == 1
    assert len(expense_entries) == 1
    assert opening_entries[0].entry_id < fee_entries[0].entry_id
    assert fee_entries[0].entry_id < expense_entries[0].entry_id
    print("PASS test_entry_id_group_ordering")


def test_return_reverses_payment_entry():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -100.0,
         "_returned_booking_id": "B001"},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1, f"Expected 1 return entry, got {len(return_entries)}"
    e = return_entries[0]
    assert e.debit == "1100", f"Expected debit 1100, got {e.debit}"
    assert e.credit == "1020", f"Expected credit 1020, got {e.credit}"
    assert e.amount == 100.0, f"Expected amount 100.0, got {e.amount}"
    assert e.date == "2026-04-01", f"Expected date 2026-04-01, got {e.date}"
    assert e.text == "Return B002", f"Expected 'Return B002', got {e.text}"
    print("PASS test_return_reverses_payment_entry")


def test_return_reverses_credit_entry():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "credit", "amount": 20.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "credit", "amount": -20.0,
         "_returned_booking_id": "B001"},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "2000", f"Expected debit 2000, got {e.debit}"
    assert e.credit == "1020", f"Expected credit 1020, got {e.credit}"
    assert e.amount == 20.0
    print("PASS test_return_reverses_credit_entry")


def test_return_reverses_unmatched_entry():
    unmatched = [{"booking_id": "B001", "date": "2026-03-15", "amount": 50.0, "sender": "Unknown", "reference": "", "reason": "no_match"}]
    allocations = [{"booking_id": "B002", "date": "2026-04-01", "member_id": "",
                    "rule": "R-48", "item_year": 0, "item_kind": "unmatched", "amount": -50.0,
                    "_returned_booking_id": "B001"}]
    data = _make_data(unmatched=unmatched, allocations=allocations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "2100", f"Expected debit 2100, got {e.debit}"
    assert e.credit == "1020", f"Expected credit 1020, got {e.credit}"
    assert e.amount == 50.0
    print("PASS test_return_reverses_unmatched_entry")


def test_return_reverses_donation_entry():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    return_donations = [{"return_booking_id": "B002", "returned_booking_id": "B001",
                         "amount": 100.0, "date": "2026-04-01"}]
    data = _make_data(donations=donations, return_donations=return_donations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "3300", f"Expected debit 3300, got {e.debit}"
    assert e.credit == "1020", f"Expected credit 1020, got {e.credit}"
    assert e.amount == 100.0
    print("PASS test_return_reverses_donation_entry")


def test_return_mixed_reversal():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 80.0},
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "credit", "amount": 20.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -80.0,
         "_returned_booking_id": "B001"},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "credit", "amount": -20.0,
         "_returned_booking_id": "B001"},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 2, f"Expected 2 return entries, got {len(return_entries)}"
    regular_return = [e for e in return_entries if e.debit == "1100"][0]
    assert regular_return.credit == "1020" and regular_return.amount == 80.0
    credit_return = [e for e in return_entries if e.debit == "2000"][0]
    assert credit_return.credit == "1020" and credit_return.amount == 20.0
    print("PASS test_return_mixed_reversal")


def test_return_date_is_return_date():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-05-20", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -100.0,
         "_returned_booking_id": "B001"},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    entries = create_journal(data)
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.date == "2026-05-20", f"Expected return date 2026-05-20, got {e.date}"
    print("PASS test_return_date_is_return_date")


def test_trial_balance_columns():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["account", "debit", "credit", "balance"], f"Got {header}"
    print("PASS test_trial_balance_columns")


def test_trial_balance_sorted_by_account():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            rows = list(reader)[1:]
            accounts = [r[0] for r in rows]
            assert accounts == sorted(accounts), f"Accounts should be sorted: {accounts}"
    print("PASS test_trial_balance_sorted_by_account")


def test_trial_balance_balance_formula():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                account, debit, credit, balance = row
                d = float(debit)
                c = float(credit)
                b = float(balance)
                expected_balance = _round2(d - c)
                assert abs(b - expected_balance) < 0.01, f"Account {account}: balance {b} != {expected_balance}"
    print("PASS test_trial_balance_balance_formula")


def test_trial_balance_two_decimals():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                for val in row[1:]:
                    assert "." in val, f"Amount {val} should have decimal point"
                    parts = val.split(".")
                    assert len(parts[1]) == 2, f"Amount {val} should have 2 decimal places"
    print("PASS test_trial_balance_two_decimals")


def test_trial_balance_one_row_per_account():
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0),
        _make_open_item("M0002", 2026, "fee", "2026-02-01", 50.0),
    ]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0002",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 50.0},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            rows = list(reader)[1:]
            accounts = [r[0] for r in rows]
            assert len(accounts) == len(set(accounts)), f"Duplicate accounts: {accounts}"
    print("PASS test_trial_balance_one_row_per_account")


def test_closing_json_structure():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert "year" in closing
        assert "income" in closing
        assert "expenses" in closing
        assert "result" in closing
        assert "balances" in closing
        assert isinstance(closing["balances"], dict)
    print("PASS test_closing_json_structure")


def test_closing_json_year():
    data = _make_data()
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        data["config"] = {"year": 2027}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["year"] == 2027
    print("PASS test_closing_json_year")


def test_closing_json_income_calculation():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["income"] == 100.0, f"Expected income 100.0, got {closing['income']}"
    print("PASS test_closing_json_income_calculation")


def test_closing_json_expenses_calculation():
    expenses_df = pd.DataFrame([{
        "receipt_id": "R001", "date": "2026-02-15", "account": "4100",
        "amount": 200.0, "text": "Office", "paid_from": "bank"
    }])
    data = _make_data(expenses=expenses_df)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["expenses"] == 200.0, f"Expected expenses 200.0, got {closing['expenses']}"
    print("PASS test_closing_json_expenses_calculation")


def test_closing_json_result():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 500.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 500.0}]
    expenses_df = pd.DataFrame([{
        "receipt_id": "R001", "date": "2026-02-15", "account": "4100",
        "amount": 200.0, "text": "Office", "paid_from": "bank"
    }])
    data = _make_data(open_items=open_items, allocations=allocations, expenses=expenses_df)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["result"] == 300.0, f"Expected result 300.0, got {closing['result']}"
    print("PASS test_closing_json_result")


def test_closing_json_balances_required_accounts():
    """Test that closing.json includes balances for required accounts.
    Requires opening balances and payments so all required accounts appear."""
    open_items = []
    opening_balances_df = pd.DataFrame([
        {"account": "1000", "balance": 1000.0},
        {"account": "1020", "balance": 5000.0},
        {"account": "1100", "balance": 100.0},
        {"account": "2000", "balance": 50.0},
        {"account": "2100", "balance": 0.0},
    ])
    # Unmatched payment creates account 2100
    unmatched = [{"booking_id": "B001", "date": "2026-03-15", "amount": 75.0,
                  "sender": "Unknown", "reference": "", "reason": "no_match"}]
    data = _make_data(open_items=open_items, opening_balances=opening_balances_df,
                      unmatched=unmatched)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        for acct in ["1000", "1020", "1100", "2000", "2100"]:
            assert acct in closing["balances"], f"Missing account {acct} in balances"
            assert isinstance(closing["balances"][acct], (int, float)), f"Account {acct} should be a number"
    print("PASS test_closing_json_balances_required_accounts")


def test_closing_json_amounts_are_numbers():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            raw = f.read()
        assert '"income": 100' in raw, f"income should be a number, got: {raw[:200]}"
    print("PASS test_closing_json_amounts_are_numbers")


def test_closing_json_balance_zero_if_not_in_journal():
    data = _make_data()
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["balances"].get("1000", 0) == 0
    print("PASS test_closing_json_balance_zero_if_not_in_journal")


def test_journal_csv_columns():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_journal(data)
        with open(f"{tmpdir}/journal.csv") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["entry_id", "date", "debit", "credit", "amount", "text"], f"Got {header}"
    print("PASS test_journal_csv_columns")


def test_journal_csv_sorted_by_entry_id():
    open_items = [
        _make_open_item("M0002", 2026, "fee", "2026-03-01", 50.0),
        _make_open_item("M0001", 2026, "fee", "2026-03-01", 100.0),
    ]
    data = _make_data(open_items=open_items)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_journal(data)
        with open(f"{tmpdir}/journal.csv") as f:
            reader = csv.reader(f)
            next(reader)
            rows = list(reader)
            entry_ids = [int(r[0]) for r in rows]
            assert entry_ids == sorted(entry_ids), f"Entry IDs should be sorted: {entry_ids}"
    print("PASS test_journal_csv_sorted_by_entry_id")


def test_journal_csv_amount_two_decimals():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
                    "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    data = _make_data(open_items=open_items, allocations=allocations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_journal(data)
        with open(f"{tmpdir}/journal.csv") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                amount = row[4]
                assert "." in amount, f"Amount {amount} should have decimal point"
                parts = amount.split(".")
                assert len(parts[1]) == 2, f"Amount {amount} should have 2 decimal places"
    print("PASS test_journal_csv_amount_two_decimals")


def test_journal_no_zero_amount_entries():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 0.0)]
    data = _make_data(open_items=open_items)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_journal(data)
        with open(f"{tmpdir}/journal.csv") as f:
            reader = csv.reader(f)
            rows = list(reader)[1:]
            for row in rows:
                amount = float(row[4])
                assert amount != 0.0, f"Zero amount entry should not be in journal"
    print("PASS test_journal_no_zero_amount_entries")


def test_journal_text_format():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    data = _make_data(open_items=open_items)
    create_journal(data)
    entries = data["journal"]
    fee_entries = [e for e in entries if "Fee" in e.text]
    assert len(fee_entries) == 1
    assert fee_entries[0].text == "Fee 2026 M0001", f"Got {fee_entries[0].text}"
    print("PASS test_journal_text_format")


def test_donation_in_trial_balance():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    data = _make_data(donations=donations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            rows = list(reader)[1:]
            accounts = [r[0] for r in rows]
            assert "3300" in accounts, f"Account 3300 should be in trial balance, got {accounts}"
    print("PASS test_donation_in_trial_balance")


def test_donation_in_closing():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 150.0, "sender": "Donor"}]
    data = _make_data(donations=donations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["income"] == 150.0, f"Expected income 150.0, got {closing['income']}"
    print("PASS test_donation_in_closing")


def test_return_donation_in_closing():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    return_donations = [{"return_booking_id": "B002", "returned_booking_id": "B001",
                         "amount": 100.0, "date": "2026-04-01"}]
    data = _make_data(donations=donations, return_donations=return_donations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_closing(data)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["income"] == 0.0, f"Expected income 0.0, got {closing['income']}"
    print("PASS test_return_donation_in_closing")


def test_return_donation_in_trial_balance():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    return_donations = [{"return_booking_id": "B002", "returned_booking_id": "B001",
                         "amount": 100.0, "date": "2026-04-01"}]
    data = _make_data(donations=donations, return_donations=return_donations)
    create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_trial_balance(data)
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            rows = list(reader)[1:]
            acct_rows = {r[0]: r for r in rows}
            assert "3300" in acct_rows, "Account 3300 should be in trial balance"
            row = acct_rows["3300"]
            assert row[1] == "100.00", f"Expected debit 100.00, got {row[1]}"
            assert row[2] == "100.00", f"Expected credit 100.00, got {row[2]}"
            assert row[3] == "0.00", f"Expected balance 0.00, got {row[3]}"
    print("PASS test_return_donation_in_trial_balance")


def test_entry_id_with_returns():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -100.0,
         "_returned_booking_id": "B001"},
    ]
    data = _make_data(open_items=open_items, allocations=allocations)
    entries = create_journal(data)
    for i, e in enumerate(entries, 1):
        assert e.entry_id == i, f"Expected entry_id {i}, got {e.entry_id}"
    payment_entries = [e for e in entries if e.text.startswith("Payment")]
    return_entries = [e for e in entries if e.text.startswith("Return")]
    assert len(payment_entries) == 1
    assert len(return_entries) == 1
    assert payment_entries[0].entry_id < return_entries[0].entry_id
    print("PASS test_entry_id_with_returns")


def test_full_journal_trial_balance_closing_integration():
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0),
        _make_open_item("M0002", 2026, "fee", "2026-02-01", 50.0),
    ]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0002",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 50.0},
    ]
    opening_balances_df = pd.DataFrame([{"account": "1000", "balance": 1000.0}])
    expenses_df = pd.DataFrame([{
        "receipt_id": "R001", "date": "2026-05-01", "account": "4100",
        "amount": 200.0, "text": "Office", "paid_from": "bank"
    }])
    donations = [{"booking_id": "B003", "date": "2026-06-01", "amount": 75.0, "sender": "Donor"}]
    data = _make_data(
        open_items=open_items, allocations=allocations,
        opening_balances=opening_balances_df, expenses=expenses_df, donations=donations,
    )
    entries = create_journal(data)
    with tempfile.TemporaryDirectory() as tmpdir:
        data["output_dirs"] = {"output_dir": tmpdir}
        write_journal(data)
        write_trial_balance(data)
        write_closing(data)
        with open(f"{tmpdir}/journal.csv") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["entry_id", "date", "debit", "credit", "amount", "text"]
            journal_rows = list(reader)
            entry_ids = [int(r[0]) for r in journal_rows]
            assert entry_ids == sorted(entry_ids)
            for i, eid in enumerate(entry_ids, 1):
                assert eid == i
        with open(f"{tmpdir}/trial_balance.csv") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["account", "debit", "credit", "balance"]
            tb_rows = list(reader)
            accounts = [r[0] for r in tb_rows]
            assert accounts == sorted(accounts)
        with open(f"{tmpdir}/closing.json") as f:
            closing = json.load(f)
        assert closing["income"] == 225.0, f"Expected income 225.0, got {closing['income']}"
        assert closing["expenses"] == 200.0, f"Expected expenses 200.0, got {closing['expenses']}"
        assert closing["result"] == 25.0, f"Expected result 25.0, got {closing['result']}"
    print("PASS test_full_journal_trial_balance_closing_integration")


def main():
    passed = 0
    failed = 0
    tests = [
        test_entry_id_sequential_starting_from_1,
        test_entry_id_sorted_by_date_group_text,
        test_entry_id_group_ordering,
        test_return_reverses_payment_entry,
        test_return_reverses_credit_entry,
        test_return_reverses_unmatched_entry,
        test_return_reverses_donation_entry,
        test_return_mixed_reversal,
        test_return_date_is_return_date,
        test_trial_balance_columns,
        test_trial_balance_sorted_by_account,
        test_trial_balance_balance_formula,
        test_trial_balance_two_decimals,
        test_trial_balance_one_row_per_account,
        test_closing_json_structure,
        test_closing_json_year,
        test_closing_json_income_calculation,
        test_closing_json_expenses_calculation,
        test_closing_json_result,
        test_closing_json_balances_required_accounts,
        test_closing_json_amounts_are_numbers,
        test_closing_json_balance_zero_if_not_in_journal,
        test_journal_csv_columns,
        test_journal_csv_sorted_by_entry_id,
        test_journal_csv_amount_two_decimals,
        test_journal_no_zero_amount_entries,
        test_journal_text_format,
        test_donation_in_trial_balance,
        test_donation_in_closing,
        test_return_donation_in_closing,
        test_return_donation_in_trial_balance,
        test_entry_id_with_returns,
        test_full_journal_trial_balance_closing_integration,
    ]
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            import traceback
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
