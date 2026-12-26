#!/usr/bin/env python3
"""Tests for C24: R-48 Return of a donation."""

import os
import sys
import tempfile
import csv
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.datatypes import Member, BankLine, OpenItem
import pandas as pd


def _make_member(member_id, first_name, last_name, iban="", family_id="", status="regular"):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date="1990-01-01",
        street="Street 1",
        zip="1234",
        city="City",
        email="",
        iban=iban,
        family_id=family_id,
        status=status,
        joined="2020-01-01",
        left="",
    )


def test_donation_return_removes_from_donations_csv():
    """A donation return removes the donation from F-25 donations.csv."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-02-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import process_returns, write_donations
    process_returns(data)
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    df = pd.read_csv(output_file)
    assert len(df) == 0, f"Expected 0 donations after return, got {len(df)}"


def test_donation_return_no_return_fee():
    """A donation return does not add a return_fee item."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-02-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import process_returns
    process_returns(data)

    return_fee_items = [oi for oi in data["open_items"] if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0, f"Expected no return_fee items, got {len(return_fee_items)}"


def test_donation_return_journal_entry():
    """A donation return creates a journal entry reversing the donation."""
    from club_admin.bookkeeping import create_journal

    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            {
                'booking_id': 'B001',
                'date': '2026-01-01',
                'amount': 50.0,
                'sender': 'Test',
            },
        ],
        'return_donations': [
            {
                'return_booking_id': 'B002',
                'returned_booking_id': 'B001',
                'amount': 50.0,
                'date': '2026-02-01',
            },
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }

    entries = create_journal(data)

    return_entries = [e for e in entries if e.text.startswith('Return')]
    assert len(return_entries) == 1, f"Expected 1 return entry, got {len(return_entries)}"

    entry = return_entries[0]
    assert entry.debit == '3300', f"Expected debit 3300, got {entry.debit}"
    assert entry.credit == '1020', f"Expected credit 1020, got {entry.credit}"
    assert entry.amount == 50.0, f"Expected amount 50.0, got {entry.amount}"
    assert entry.text == 'Return B002', f"Expected text 'Return B002', got {entry.text}"
    assert entry.date == '2026-02-01', f"Expected date 2026-02-01, got {entry.date}"


def test_unknown_donation_return():
    """A return referencing a non-existent donation is listed in unmatched.csv."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B002", date="2026-02-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B999", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import allocate_payments, process_returns, write_unmatched
    allocate_payments(data)
    process_returns(data)
    write_unmatched(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "unmatched.csv")
    df = pd.read_csv(output_file)

    unknown_returns = df[df["reason"] == "unknown_return"]
    assert len(unknown_returns) == 1, f"Expected 1 unknown_return, got {len(unknown_returns)}"
    assert unknown_returns.iloc[0]["booking_id"] == "B002"


def test_donation_return_already_returned():
    """A return of an already-returned donation is listed as unknown_return."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-02-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
        BankLine(booking_id="B003", date="2026-03-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import allocate_payments, process_returns, write_unmatched
    allocate_payments(data)
    process_returns(data)
    write_unmatched(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "unmatched.csv")
    df = pd.read_csv(output_file)

    unknown_returns = df[df["reason"] == "unknown_return"]
    assert len(unknown_returns) == 1, f"Expected 1 unknown_return, got {len(unknown_returns)}"
    assert unknown_returns.iloc[0]["booking_id"] == "B003"


def test_regular_payment_return_still_works():
    """Regular payment returns should still work correctly."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=100.0,
                 sender="Test", sender_iban="",
                 reference="M0042", is_return=False),
        BankLine(booking_id="B002", date="2026-02-01", amount=-100.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
    ]
    open_items = [
        OpenItem(member_id="M0042", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    config = {"year": 2026, "today": "2026-12-15", "return_fee": 5}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import process_returns
    process_returns(data)

    return_fee_items = [oi for oi in data["open_items"] if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1, f"Expected 1 return_fee item, got {len(return_fee_items)}"
    assert return_fee_items[0].amount_open == 5.0


def test_mixed_donation_and_regular_return():
    """Test both donation and regular payment returns in the same run."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-01-15", amount=100.0,
                 sender="Test", sender_iban="",
                 reference="M0042", is_return=False),
        BankLine(booking_id="B003", date="2026-02-01", amount=-50.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B001", is_return=False),
        BankLine(booking_id="B004", date="2026-02-15", amount=-100.0,
                 sender="Test", sender_iban="",
                 reference="RETURN B002", is_return=False),
    ]
    open_items = [
        OpenItem(member_id="M0042", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    config = {"year": 2026, "today": "2026-12-15", "return_fee": 5}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import process_returns, write_donations
    process_returns(data)
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    df = pd.read_csv(output_file)
    assert len(df) == 0, f"Expected 0 donations after return, got {len(df)}"

    return_fee_items = [oi for oi in data["open_items"] if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1, f"Expected 1 return_fee item, got {len(return_fee_items)}"
    assert return_fee_items[0].amount_open == 5.0


def test_donation_return_booking_id_format():
    """The return text should be Return <booking_id of the return line>."""
    from club_admin.bookkeeping import create_journal

    data = {
        'config': {'year': 2026, 'today': '2026-12-15'},
        'open_items': [],
        'allocations': [],
        'opening_balances': pd.DataFrame(),
        'expenses': pd.DataFrame(),
        'fees': [],
        'unmatched': [],
        'donations': [
            {
                'booking_id': 'B1054',
                'date': '2026-05-05',
                'amount': 33.0,
                'sender': 'Spende',
            },
        ],
        'return_donations': [
            {
                'return_booking_id': 'B2054',
                'returned_booking_id': 'B1054',
                'amount': 33.0,
                'date': '2026-06-01',
            },
        ],
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }

    entries = create_journal(data)

    return_entries = [e for e in entries if e.text.startswith('Return')]
    assert len(return_entries) == 1
    assert return_entries[0].text == 'Return B2054'


if __name__ == "__main__":
    import traceback

    tests = [
        test_donation_return_removes_from_donations_csv,
        test_donation_return_no_return_fee,
        test_donation_return_journal_entry,
        test_unknown_donation_return,
        test_donation_return_already_returned,
        test_regular_payment_return_still_works,
        test_mixed_donation_and_regular_return,
        test_donation_return_booking_id_format,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
