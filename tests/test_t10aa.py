"""Tests for T10aa: Identify return bank lines and extract booking references (R-48 part 1)."""
import os
import sys
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import dataclass
from clubadmin.payments import (
    process_returns, set_members_for_matching,
)
from clubadmin.data_types import OpenItem, Allocation, Unmatched


@dataclass
class _BankLine:
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


def _make_openitem(member_id, year, kind, date, amount_original, amount_open):
    return OpenItem(member_id=member_id, year=year, kind=kind,
                    date=date, amount_original=amount_original, amount_open=amount_open)


def test_r48_negative_amount_return():
    """Test R-48: negative bank line with RETURN reference reverses payment."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),  # Already paid
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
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

    # Should have the original allocation and a return allocation
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].booking_id == "B1R"
    assert r48_allocs[0].amount == -80.0

    # Open item should be reversed (80.0 again)
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 80.0

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0

    # No unmatched entries
    assert len(unmatched) == 0
    return True


def test_r48_camt_return_with_is_return():
    """Test R-48: CAMT entry with is_return=True reverses payment."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", 80.0, "A Smith", "", "RETURN B1", is_return=True),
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

    # Should have a return allocation
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].booking_id == "B1R"

    # Open item should be reversed
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 80.0

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_duplicate_return():
    """Test R-48: duplicate return of same booking is listed as unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
        _BankLine("B1R2", "2026-07-01", -80.0, "A Smith", "", "RETURN B1"),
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

    # First return should succeed
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1

    # Second return should be unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R2"
    return True


def test_r48_nonexistent_booking():
    """Test R-48: return of non-existent booking is listed as unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B999"),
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

    # No return allocations
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0

    # Should be unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R"
    return True


def test_r48_return_without_return_keyword():
    """Test R-48: negative line without RETURN keyword is unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "Some other text"),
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

    # Should be unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R"
    return True


def test_r48_case_insensitive():
    """Test R-48: RETURN keyword matching is case-insensitive."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "return b1"),  # lowercase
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

    # Should have a return allocation
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert len(unmatched) == 0
    return True


def test_r48_dash_separator():
    """Test R-48: RETURN-B1 format with dash separator."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN-B1"),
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

    # Should have a return allocation
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert len(unmatched) == 0
    return True


def test_r48_positive_amount_not_return():
    """Test R-48: positive amount lines without is_return=True are skipped."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", 80.0, "A Smith", "", "RETURN B1"),  # Positive, not a return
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

    # No return allocations should be created
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0
    # No unmatched entries
    assert len(unmatched) == 0
    return True


def test_r48_returns_only_negative_or_is_return():
    """Test R-48: only negative lines or is_return=True lines are processed."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-01", 80.0, "A Smith", "", "RETURN B1", is_return=True),  # is_return=True
        _BankLine("B2R", "2026-07-01", -80.0, "A Smith", "", "RETURN B1"),  # negative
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

    # First return (B1R with is_return=True) should succeed
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1
    assert r48_allocs[0].booking_id == "B1R"

    # Second return (B2R, duplicate) should be unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B2R"
    return True


def test_r48_family_return():
    """Test R-48: return of family payment reverses all family allocations."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M002", "first_name": "B", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M002", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 160.0, "A Smith", "", "Familie Smith"),
        _BankLine("B1R", "2026-06-01", -160.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-41",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B1", date="2026-01-01", member_id="M002", rule="R-41",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Should have return allocations for both members
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 2

    # Both open items should be reversed
    for oi in open_items:
        if oi.kind == "fee":
            assert oi.amount_open == 80.0

    # Return fee should be for lowest member_id (M001)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    return True


def run_tests():
    tests = [
        test_r48_negative_amount_return,
        test_r48_camt_return_with_is_return,
        test_r48_duplicate_return,
        test_r48_nonexistent_booking,
        test_r48_return_without_return_keyword,
        test_r48_case_insensitive,
        test_r48_dash_separator,
        test_r48_positive_amount_not_return,
        test_r48_returns_only_negative_or_is_return,
        test_r48_family_return,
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
