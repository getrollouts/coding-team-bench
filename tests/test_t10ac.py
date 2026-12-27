"""Tests for T10ac: Add return_fee items and handle unmatched returns (R-48 part 3)."""
import os
import sys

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


def test_r48_lowest_member_id_family():
    """Test R-48: return_fee is added for the member with lowest member_id."""
    members = [
        {"member_id": "M003", "first_name": "C", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M002", "first_name": "B", "last_name": "Smith", "family_id": "F001", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M002", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M003", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 240.0, "A Smith", "", "Familie Smith"),
        _BankLine("B1R", "2026-06-01", -240.0, "A Smith", "", "RETURN B1"),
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

    # Return fee should be for lowest member_id (M001)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_r48_already_returned_no_fee():
    """Test R-48: already-returned booking does not add fee again."""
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

    # Only one return_fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0

    # Second return should be in unmatched with reason unknown_return
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R2"
    return True


def test_r48_unmatched_return_no_fee():
    """Test R-48: return of unmatched payment adds no fee."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = []
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "Unbekannt", "", "Beitrag"),
        _BankLine("B1R", "2026-06-01", -80.0, "Unbekannt", "", "RETURN B1"),
    ]
    allocations = []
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


def test_r48_unknown_return_added_to_unmatched():
    """Test R-48: unknown return is added to unmatched with reason unknown_return."""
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

    # Unknown return should be in unmatched with reason unknown_return
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R"
    assert unknown_returns[0].reference == "RETURN B999"
    return True


def test_r48_no_duplicate_in_unmatched():
    """Test R-48: unmatched list should not contain duplicates."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = []
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "Unbekannt", "", "Beitrag"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B999"),
        _BankLine("B2R", "2026-07-01", -80.0, "A Smith", "", "RETURN B888"),
    ]
    allocations = []
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Each unknown return should appear exactly once
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 2
    booking_ids = [u.booking_id for u in unknown_returns]
    assert booking_ids.count("B1R") == 1
    assert booking_ids.count("B2R") == 1
    return True


def test_r48_return_fee_dated_on_return_date():
    """Test R-48: return_fee item is dated on the return date."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "Beitrag 2026"),
        _BankLine("B1R", "2026-06-15", -80.0, "A Smith", "", "RETURN B1"),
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

    # Return fee should be dated on return date
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].date == "2026-06-15"
    assert return_fee_items[0].year == 2026
    return True


def test_r48_return_of_credit_only():
    """Test R-48: return of a payment that only created credit."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = []  # No open items
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B1"),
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

    # Return fee should still be added for the member
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].member_id == "M001"
    assert return_fee_items[0].amount_open == 5.0
    return True


def run_tests():
    tests = [
        test_r48_lowest_member_id_family,
        test_r48_already_returned_no_fee,
        test_r48_unmatched_return_no_fee,
        test_r48_unknown_return_added_to_unmatched,
        test_r48_no_duplicate_in_unmatched,
        test_r48_return_fee_dated_on_return_date,
        test_r48_return_of_credit_only,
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
