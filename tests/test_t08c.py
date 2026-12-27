#!/usr/bin/env python3
"""Tests for T08c: Bookkeeping - payment entries, credit entries, credit used, unmatched, donations, and returns."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from club_admin.bookkeeping import create_journal, _round2
from club_admin.datatypes import OpenItem


def _make_open_item(member_id, year, kind, date, amount_original, amount_open=0.0, event_id=""):
    return OpenItem(
        member_id=member_id, year=year, kind=kind, date=date,
        amount_original=_round2(amount_original),
        amount_open=_round2(amount_open) if amount_open > 0 else _round2(amount_original),
        event_id=event_id,
    )


def _make_data(open_items=None, allocations=None, unmatched=None, donations=None, return_donations=None, events_df=None):
    return {
        "config": {"year": 2026},
        "open_items": open_items or [],
        "allocations": allocations or [],
        "opening_balances": pd.DataFrame(columns=["account", "balance"]),
        "expenses": pd.DataFrame(columns=["receipt_id", "date", "account", "amount", "text", "paid_from"]),
        "unmatched": unmatched or [],
        "donations": donations or [],
        "event_participants": [],
        "return_donations": return_donations or [],
        "events": events_df or pd.DataFrame(columns=["event_id", "name", "date", "capacity", "fee_member", "fee_guest", "deadline"]),
    }


def test_r51_journal_entry_payment():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    payment_entries = [e for e in entries if e.text.startswith("Payment ")]
    assert len(payment_entries) == 1
    e = payment_entries[0]
    assert e.debit == "1020" and e.credit == "1100" and e.amount == 100.0 and e.date == "2026-03-15" and e.text == "Payment B001"
    print("PASS test_r51_journal_entry_payment")


def test_r51_journal_entry_credit():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 80.0},
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "credit", "amount": 20.0},
    ]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    credit_entries = [e for e in entries if e.text.startswith("Credit ") and "Credit used" not in e.text]
    assert len(credit_entries) == 1
    e = credit_entries[0]
    assert e.debit == "1020" and e.credit == "2000" and e.amount == 20.0 and e.date == "2026-03-15" and e.text == "Credit B001"
    print("PASS test_r51_journal_entry_credit")


def test_r51_journal_entry_credit_used():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [{"booking_id": "", "date": "2026-01-01", "member_id": "M0001", "rule": "R-47", "item_year": 2026, "item_kind": "fee", "amount": 50.0}]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    credit_used_entries = [e for e in entries if e.text.startswith("Credit used ")]
    assert len(credit_used_entries) == 1
    e = credit_used_entries[0]
    assert e.debit == "2000" and e.credit == "1100" and e.amount == 50.0 and e.date == "2026-01-01" and e.text == "Credit used M0001"
    print("PASS test_r51_journal_entry_credit_used")


def test_r51_journal_entry_unmatched():
    unmatched = [{"booking_id": "B001", "date": "2026-03-15", "amount": 50.0, "sender": "Unknown", "reference": "", "reason": "no_match"}]
    entries = create_journal(_make_data(unmatched=unmatched))
    unmatched_entries = [e for e in entries if e.text.startswith("Unassigned ")]
    assert len(unmatched_entries) == 1
    e = unmatched_entries[0]
    assert e.debit == "1020" and e.credit == "2100" and e.amount == 50.0 and e.date == "2026-03-15" and e.text == "Unassigned B001"
    print("PASS test_r51_journal_entry_unmatched")


def test_r51_journal_entry_donation():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    entries = create_journal(_make_data(donations=donations))
    donation_entries = [e for e in entries if e.text.startswith("Donation ")]
    assert len(donation_entries) == 1
    e = donation_entries[0]
    assert e.debit == "1020" and e.credit == "3300" and e.amount == 100.0 and e.date == "2026-03-15" and e.text == "Donation B001"
    print("PASS test_r51_journal_entry_donation")


def test_r51_journal_entry_return_payment():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001", "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -100.0, "_returned_booking_id": "B001"},
    ]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "1100" and e.credit == "1020" and e.amount == 100.0 and e.date == "2026-04-01" and e.text == "Return B002"
    print("PASS test_r51_journal_entry_return_payment")


def test_r51_journal_entry_return_credit():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "credit", "amount": 20.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001", "rule": "R-48", "item_year": 2026, "item_kind": "credit", "amount": -20.0, "_returned_booking_id": "B001"},
    ]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "2000" and e.credit == "1020" and e.amount == 20.0 and e.text == "Return B002"
    print("PASS test_r51_journal_entry_return_credit")


def test_r51_journal_entry_return_unmatched():
    unmatched = [{"booking_id": "B001", "date": "2026-03-15", "amount": 50.0, "sender": "Unknown", "reference": "", "reason": "no_match"}]
    allocations = [{"booking_id": "B002", "date": "2026-04-01", "member_id": "", "rule": "R-48", "item_year": 0, "item_kind": "unmatched", "amount": -50.0, "_returned_booking_id": "B001"}]
    entries = create_journal(_make_data(unmatched=unmatched, allocations=allocations))
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "2100" and e.credit == "1020" and e.amount == 50.0 and e.text == "Return B002"
    print("PASS test_r51_journal_entry_return_unmatched")


def test_r51_journal_entry_return_donation():
    donations = [{"booking_id": "B001", "date": "2026-03-15", "amount": 100.0, "sender": "Donor"}]
    return_donations = [{"return_booking_id": "B002", "returned_booking_id": "B001", "amount": 100.0, "date": "2026-04-01"}]
    entries = create_journal(_make_data(donations=donations, return_donations=return_donations))
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 1
    e = return_entries[0]
    assert e.debit == "3300" and e.credit == "1020" and e.amount == 100.0 and e.text == "Return B002"
    print("PASS test_r51_journal_entry_return_donation")


def test_r51_journal_entry_return_mixed():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-01-01", 100.0)]
    allocations = [
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 80.0},
        {"booking_id": "B001", "date": "2026-03-15", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "credit", "amount": 20.0},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001", "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -80.0, "_returned_booking_id": "B001"},
        {"booking_id": "B002", "date": "2026-04-01", "member_id": "M0001", "rule": "R-48", "item_year": 2026, "item_kind": "credit", "amount": -20.0, "_returned_booking_id": "B001"},
    ]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    return_entries = [e for e in entries if e.text.startswith("Return ")]
    assert len(return_entries) == 2
    regular_return = [e for e in return_entries if e.debit == "1100"][0]
    assert regular_return.credit == "1020" and regular_return.amount == 80.0
    credit_return = [e for e in return_entries if e.debit == "2000"][0]
    assert credit_return.credit == "1020" and credit_return.amount == 20.0
    print("PASS test_r51_journal_entry_return_mixed")


def test_sorting_by_date_group_text():
    open_items = [_make_open_item("M0001", 2026, "fee", "2026-03-01", 100.0)]
    allocations = [{"booking_id": "B001", "date": "2026-03-01", "member_id": "M0001", "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 100.0}]
    entries = create_journal(_make_data(open_items=open_items, allocations=allocations))
    for i, e in enumerate(entries, 1):
        assert e.entry_id == i, f"Expected entry_id {i}, got {e.entry_id}"
    dates = [e.date for e in entries]
    assert dates == sorted(dates), "Entries should be sorted by date"
    print("PASS test_sorting_by_date_group_text")


def main():
    passed = 0
    failed = 0
    tests = [
        test_r51_journal_entry_payment,
        test_r51_journal_entry_credit,
        test_r51_journal_entry_credit_used,
        test_r51_journal_entry_unmatched,
        test_r51_journal_entry_donation,
        test_r51_journal_entry_return_payment,
        test_r51_journal_entry_return_credit,
        test_r51_journal_entry_return_unmatched,
        test_r51_journal_entry_return_donation,
        test_r51_journal_entry_return_mixed,
        test_sorting_by_date_group_text,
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
