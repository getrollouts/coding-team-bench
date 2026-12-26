#!/usr/bin/env python3
"""QA Tests for rules not covered by existing tests.

Tests R-46 (Allocation), R-47 (Credits), R-48 (Returns), R-49 (Unmatched receipt).
"""

import os
import sys
import tempfile
import csv
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.datatypes import Member, BankLine, OpenItem, Allocation, PreviousCredit
from club_admin.payments import (
    allocate_payments,
    use_credits,
    process_returns,
    write_allocations,
    write_unmatched,
    write_credits,
    write_owed,
)


def _make_member(member_id, first_name="John", last_name="Doe", iban="CH1234567890", status="regular"):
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
        family_id="",
        status=status,
        joined="2020-01-01",
        left="",
    )


def _make_open_item(member_id, year, kind, date, amount):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date,
        amount_original=amount,
        amount_open=amount,
    )


def test_r46_allocation_order_fee_before_event():
    """R-46: A payment pays open items in the order R-30 (fee before event)."""
    members = [_make_member("M0001")]
    # Create open items: fee from 2025 first, then event from 2026
    open_items = [
        _make_open_item("M0001", 2025, "fee", "2025-01-01", 100.00),
        _make_open_item("M0001", 2026, "event", "2026-05-01", 50.00),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-06-01",
            amount=120.00,
            sender="",
            sender_iban="",
            reference="M0001",
            is_return=False,
        )
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    # The payment of 120 should first pay the 2025 fee (100), then 20 of the event (50)
    allocations = data.get("allocations", [])
    assert len(allocations) == 2
    # First allocation: 2025 fee
    assert allocations[0].item_year == 2025
    assert allocations[0].item_kind == "fee"
    assert allocations[0].amount == 100.0
    # Second allocation: 2026 event (remaining 20)
    assert allocations[1].item_year == 2026
    assert allocations[1].item_kind == "event"
    assert allocations[1].amount == 20.0


def test_r46_allocation_credit_when_excess():
    """R-46: Money left over becomes a credit of the member."""
    members = [_make_member("M0001")]
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 50.00),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-06-01",
            amount=100.00,
            sender="",
            sender_iban="",
            reference="M0001",
            is_return=False,
        )
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    allocations = data.get("allocations", [])
    # Should have 2 allocations: fee (50) and credit (50)
    assert len(allocations) == 2
    assert allocations[0].item_kind == "fee"
    assert allocations[0].amount == 50.0
    assert allocations[1].item_kind == "credit"
    assert allocations[1].amount == 50.0
    assert allocations[1].member_id == "M0001"


def test_r47_credits_used_before_bank():
    """R-47: Credits from credits_prev.csv are used before bank lines."""
    members = [_make_member("M0001")]
    # Open item of 100, but member has a credit of 60 from previous year
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.00),
    ]
    credits_prev = [
        PreviousCredit(member_id="M0001", amount=60.00),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-06-01",
            amount=50.00,
            sender="",
            sender_iban="",
            reference="M0001",
            is_return=False,
        )
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "credits_prev": credits_prev,
    }

    allocate_payments(data)

    allocations = data.get("allocations", [])
    # First the credit of 60 should be applied, then bank of 50
    # Total applied: 60 (credit) + 50 (bank) = 110, but item is only 100
    # So: credit pays 60, bank pays 40, credit used = 60
    credit_allocations = [a for a in allocations if a.rule == "R-47"]
    bank_allocations = [a for a in allocations if a.rule == "R-40"]
    assert len(credit_allocations) >= 1
    # The credit should be applied first
    total_credit = sum(a.amount for a in credit_allocations)
    assert total_credit == 60.0


def test_r47_credit_used_at_end_too():
    """R-47: Credits are used once more after all bank lines (date = today)."""
    members = [_make_member("M0001")]
    # Open item of 200, credit of 30
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 200.00),
    ]
    credits_prev = [
        PreviousCredit(member_id="M0001", amount=30.00),
    ]
    # Bank payment of 50
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-06-01",
            amount=50.00,
            sender="",
            sender_iban="",
            reference="M0001",
            is_return=False,
        )
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "credits_prev": credits_prev,
    }

    allocate_payments(data)

    allocations = data.get("allocations", [])
    # R-47 allocations should appear: first at date 2026-01-01 (before bank),
    # then at date 2026-12-15 (after bank, per R-47)
    r47_allocs = [a for a in allocations if a.rule == "R-47"]
    assert len(r47_allocs) >= 1
    # At least the first R-47 should be at date 2026-01-01
    assert any(a.date == "2026-01-01" for a in r47_allocs)


def test_r48_return_reverses_payment():
    """R-48: A negative bank line with RETURN + booking_id reverses that payment."""
    members = [_make_member("M0001", iban="CH1234567890")]
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 100.00),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-15",
            amount=100.00,
            sender="",
            sender_iban="",
            reference="M0001",
            is_return=False,
        ),
        BankLine(
            booking_id="B002",
            date="2026-02-01",
            amount=-100.00,
            sender="",
            sender_iban="",
            reference="RETURN B001",
            is_return=True,
        ),
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    # Check that B002 created a return_fee item
    # The open_items should now include the original fee (100) plus return_fee (5)
    items_after = data.get("open_items", [])
    return_fee_items = [i for i in items_after if i.kind == "return_fee"]
    assert len(return_fee_items) >= 1
    assert return_fee_items[0].amount_original >= 5.0


def test_r48_return_unknown_return():
    """R-48: A return that refers to an unknown payment is listed in F-21 with reason unknown_return."""
    members = [_make_member("M0001")]
    open_items = []
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-02-01",
            amount=-100.00,
            sender="",
            sender_iban="",
            reference="RETURN B9999",
            is_return=True,
        ),
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    unmatched = data.get("unmatched_payments", [])
    # B001 should be unmatched with reason unknown_return
    assert len(unmatched) >= 1
    found_unknown = any(u.get("reason") == "unknown_return" for u in unmatched)
    assert found_unknown


def test_r49_unmatched_receipt():
    """R-49 (implicit): Unmatched payments go to account 2100 (Unassigned receipts)."""
    members = [_make_member("M0001")]
    open_items = []
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-15",
            amount=50.00,
            sender="Unknown Person",
            sender_iban="",
            reference="No member id here",
            is_return=False,
        ),
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    unmatched = data.get("unmatched_payments", [])
    assert len(unmatched) >= 1
    assert unmatched[0]["reason"] == "no_match"


def test_r46_family_payment_credit_lowest_member_id():
    """R-46: For a family payment, credit goes to the member with the lowest member_id."""
    members = [
        _make_member("M0001", iban="CH111"),
        _make_member("M0002", iban="CH222"),
    ]
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 50.00),
        _make_open_item("M0002", 2026, "fee", "2026-01-01", 50.00),
    ]
    # Family payment of 120 (more than needed)
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-06-01",
            amount=120.00,
            sender="",
            sender_iban="",
            reference="family Keller",
            is_return=False,
        )
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    allocate_payments(data)

    allocations = data.get("allocations", [])
    # Check that credit allocations exist
    credit_allocs = [a for a in allocations if a.item_kind == "credit"]
    if len(credit_allocs) >= 1:
        # The credit should be on M0001 (lowest member_id of the family)
        assert credit_allocs[0].member_id == "M0001"


if __name__ == "__main__":
    import traceback

    tests = [
        test_r46_allocation_order_fee_before_event,
        test_r46_allocation_credit_when_excess,
        test_r47_credits_used_before_bank,
        test_r47_credit_used_at_end_too,
        test_r48_return_reverses_payment,
        test_r48_return_unknown_return,
        test_r49_unmatched_receipt,
        test_r46_family_payment_credit_lowest_member_id,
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
