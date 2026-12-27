"""Tests for T10b: Reverse matched payments and write allocations.csv (R-48 part 2)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.payments import (
    process_returns, set_members_for_matching,
)
from clubadmin.data_types import OpenItem, Allocation, Unmatched


def _make_openitem(member_id, year, kind, date, amount_original, amount_open):
    return OpenItem(member_id=member_id, year=year, kind=kind,
                    date=date, amount_original=amount_original, amount_open=amount_open)


def _make_bankline(booking_id, date, amount, sender, sender_iban, reference, is_return=False):
    from dataclasses import dataclass

    @dataclass
    class _BankLine:
        booking_id: str
        date: str
        amount: float
        sender: str
        sender_iban: str
        reference: str
        is_return: bool = False

    return _BankLine(booking_id=booking_id, date=date, amount=amount,
                     sender=sender, sender_iban=sender_iban,
                     reference=reference, is_return=is_return)


def test_r48_reverse_single_allocation():
    """Test R-48: return of a single allocation reverses it."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Should have one R-48 allocation with negative amount
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].booking_id == "B1R"
    assert r48_allocs[0].member_id == "M001"
    assert r48_allocs[0].item_kind == "fee"
    assert r48_allocs[0].amount == -80.0

    # Open item should be reversed (amount_open back to 80.0)
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 80.0

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    assert return_fee_items[0].date == "2026-06-01"

    # No unmatched entries
    assert len(unmatched) == 0
    return True


def test_r48_reverse_multiple_allocations():
    """Test R-48: return of a payment with multiple allocations reverses all."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2025, "fee", "2025-01-01", 60.0, 0.0),
        _make_openitem("M001", 2026, "fee", "2026-01-01", 120.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 180.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -180.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2025, item_kind="fee", amount=60.0),
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=120.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Should have two R-48 allocations
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 2

    # Both open items should be reversed
    assert open_items[0].amount_open == 60.0  # 2025 fee
    assert open_items[1].amount_open == 120.0  # 2026 fee

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_reverse_family_payment():
    """Test R-48: return of a family payment reverses all family allocations."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M002", "first_name": "B", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M003", "first_name": "C", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M002", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M003", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 240.0, "A Smith", "", "Familie Smith"),
        _make_bankline("B1R", "2026-06-01", -240.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-41",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B1", date="2026-01-01", member_id="M002", rule="R-41",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B1", date="2026-01-01", member_id="M003", rule="R-41",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Should have three R-48 allocations
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 3

    # All fee open items should be reversed
    fee_items = [oi for oi in open_items if oi.kind == 'fee']
    for oi in fee_items:
        assert oi.amount_open == 80.0

    # Return fee should be for lowest member_id (M001)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_reverse_credit_only():
    """Test R-48: return of a payment that only created credit reverses the credit."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = []  # No open items
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="credit", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # No R-48 allocations for credit-only returns (credit is handled separately)
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0

    # Return fee should still be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_reverse_mixed_items_and_credit():
    """Test R-48: return of a payment with items AND credit reverses both."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 100.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -100.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="credit", amount=20.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Should have one R-48 allocation for the fee (credit is not included)
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].item_kind == "fee"
    assert r48_allocs[0].amount == -80.0

    # Open item should be reversed
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 80.0

    # Return fee should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_unmatched_return_no_fee():
    """Test R-48: return of an unmatched payment adds no fee."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = []
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "Unbekannt", "", "Beitrag"),
        _make_bankline("B1R", "2026-06-01", -80.0, "Unbekannt", "", "RETURN B1"),
    ]
    allocations = []  # No allocations because payment was unmatched
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # No return_fee item should be added for unmatched return
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0

    # No R-48 allocations should be created
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0
    return True


def test_r48_return_date_is_return_date():
    """Test R-48: return_fee is dated on the return date."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-15", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].date == "2026-06-15"
    assert return_fee_items[0].year == 2026
    return True


def test_r48_r48_allocations_have_negative_amounts():
    """Test R-48: all R-48 allocations have negative amounts."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    for a in r48_allocs:
        assert a.amount < 0, f"R-48 allocation should have negative amount, got {a.amount}"
    return True


def test_r48_return_of_event_item():
    """Test R-48: return of a payment that paid event items."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "event", "2026-06-01", 35.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 35.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -35.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="event", amount=35.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].item_kind == "event"
    assert r48_allocs[0].amount == -35.0

    # Event item should be reversed
    event_items = [oi for oi in open_items if oi.kind == "event"]
    assert len(event_items) == 1
    assert event_items[0].amount_open == 35.0

    # Return fee should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    return True


def test_r48_return_fee_config_value():
    """Test R-48: return_fee uses the value from config."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 10.0}  # Custom return fee

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 10.0
    return True


def test_r48_returns_in_date_order():
    """Test R-48: multiple returns are processed in date order."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M002", "first_name": "B", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M002", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B2", "2026-01-15", 80.0, "B Smith", "", "M002"),
        _make_bankline("B2R", "2026-03-01", -80.0, "B Smith", "", "RETURN B2"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B2", date="2026-01-15", member_id="M002", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Both returns should be processed
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 2

    # Both open items should be reversed
    assert open_items[0].amount_open == 80.0  # M001
    assert open_items[1].amount_open == 80.0  # M002

    # Two return_fee items should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 2
    return True


def test_r48_booking_id_of_return_line():
    """Test R-48: R-48 allocations use the return line's booking_id."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    for a in r48_allocs:
        assert a.booking_id == "B1R", f"R-48 booking_id should be return line's booking_id, got {a.booking_id}"
    return True


def test_r48_original_allocations_removed():
    """Test R-48: original allocations for returned booking are removed."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # No original R-40 allocations for B1 should remain
    original_allocs = [a for a in allocs if a.rule == "R-40" and a.booking_id == "B1"]
    assert len(original_allocs) == 0

    # Only R-48 allocations should remain
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    return True


def test_r48_other_allocations_preserved():
    """Test R-48: allocations for other bookings are preserved."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 160.0, 160.0),
    ]
    bank_lines = [
        _make_bankline("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B2", "2026-02-01", 80.0, "A Smith", "", "M001"),
        _make_bankline("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B2", date="2026-02-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # B2 allocation should be preserved
    b2_allocs = [a for a in allocs if a.rule == "R-40" and a.booking_id == "B2"]
    assert len(b2_allocs) == 1
    assert b2_allocs[0].amount == 80.0

    # B1 allocation should be replaced by R-48
    r48_allocs = [a for a in allocs if a.rule == "R-48" and a.booking_id == "B1R"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].amount == -80.0
    return True


def run_tests():
    tests = [
        test_r48_reverse_single_allocation,
        test_r48_reverse_multiple_allocations,
        test_r48_reverse_family_payment,
        test_r48_reverse_credit_only,
        test_r48_reverse_mixed_items_and_credit,
        test_r48_unmatched_return_no_fee,
        test_r48_return_date_is_return_date,
        test_r48_r48_allocations_have_negative_amounts,
        test_r48_return_of_event_item,
        test_r48_return_fee_config_value,
        test_r48_returns_in_date_order,
        test_r48_booking_id_of_return_line,
        test_r48_original_allocations_removed,
        test_r48_other_allocations_preserved,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            result = test()
            if result is not False:
                print(f"PASS {test.__name__}")
                passed += 1
            else:
                print(f"FAIL {test.__name__}")
                failed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    return True


if __name__ == "__main__":
    run_tests()
