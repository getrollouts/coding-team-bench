"""Tests for T10c: Handle unknown returns and write unmatched.csv (R-48 part 3).

This ticket ensures that:
- Unknown returns (reference does not match RETURN+booking_id pattern, or the booking_id does not exist)
  are added to unmatched.csv with reason=unknown_return
- Already-returned payments (the booking was already reversed) are added to unmatched.csv
  with reason=unknown_return
- unmatched.csv is written with all unmatched lines including these unknown_return entries
- unmatched.csv is complete and consistent with the allocations.csv produced by T10b
- open_items.csv reflects the return_fee items and restored amounts from T10b
"""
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


def test_unknown_return_no_return_keyword():
    """Test R-48: a negative line without RETURN keyword is unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "REFUND B1"),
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

    # Should be in unmatched with reason unknown_return
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R"
    assert unknown_returns[0].reference == "REFUND B1"

    # No return_fee should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0

    # No R-48 allocations
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0
    return True


def test_unknown_return_booking_id_not_found():
    """Test R-48: return referencing a non-existent booking is unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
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

    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R"

    # No return_fee for unknown return
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0
    return True


def test_already_returned_booking():
    """Test R-48: a second return of the same booking is unknown_return."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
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

    # First return should be processed (R-48 allocation)
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 1

    # Second return should be in unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B1R2"

    # Only one return_fee (from first return)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    return True


def test_unmatched_return_no_fee_added():
    """Test R-48: return of an unmatched payment adds no return_fee."""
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

    # No return_fee for unmatched return
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0

    # No R-48 allocations
    r48_allocs = [a for a in allocs if a.rule == "R-48"]
    assert len(r48_allocs) == 0
    return True


def test_unknown_return_consistent_with_allocations():
    """Test R-48: unmatched unknown returns are consistent with allocations."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
        {"member_id": "M002", "first_name": "B", "last_name": "Jones", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
        _make_openitem("M002", 2026, "fee", "2026-01-01", 60.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _BankLine("B2", "2026-02-01", 60.0, "B Jones", "", "M002"),
        _BankLine("B3", "2026-03-01", -50.0, "Unknown", "", "RETURN B999"),
        _BankLine("B4", "2026-04-01", -30.0, "Unknown", "", "REFUND"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
        Allocation(booking_id="B2", date="2026-02-01", member_id="M002", rule="R-40",
                   item_year=2026, item_kind="fee", amount=60.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Both B3 and B4 should be in unmatched with reason unknown_return
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 2
    booking_ids = {u.booking_id for u in unknown_returns}
    assert "B3" in booking_ids
    assert "B4" in booking_ids

    # Original allocations for B1 and B2 should be preserved (no returns for them)
    b1_allocs = [a for a in allocs if a.booking_id == "B1"]
    b2_allocs = [a for a in allocs if a.booking_id == "B2"]
    assert len(b1_allocs) == 1
    assert len(b2_allocs) == 1

    # No return_fee items (no valid returns)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0
    return True


def test_open_items_reflect_return_fee():
    """Test R-48: open_items.csv reflects return_fee items from valid returns."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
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

    # Open item should be restored
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 80.0

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0
    assert return_fee_items[0].amount_original == 5.0
    assert return_fee_items[0].date == "2026-06-01"
    assert return_fee_items[0].year == 2026
    return True


def test_open_items_reflect_restored_amounts():
    """Test R-48: open_items reflect restored amounts after return.

    When a payment of 50.0 is returned, the open item that was paid by 50.0
    should have its amount_open increased by 50.0 (the allocation amount).
    If the open item started at 100.0 and was partially paid (50.0),
    the allocation of 50.0 would have reduced amount_open to 50.0.
    The return adds back 50.0, restoring it to 100.0.

    In process_returns, the test setup provides allocations that represent
    what was already done. The open_items.amount_open reflects the state
    BEFORE the return processing. When a return is processed, it adds
    back the allocation amount to the matched open item.
    """
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    # Open item started at 100.0, was paid 50.0, so amount_open=50.0
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 100.0, 50.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 50.0, "A Smith", "", "M001"),
        _BankLine("B1R", "2026-06-01", -50.0, "A Smith", "", "RETURN B1"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=50.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Open item should be restored: 50.0 + 50.0 (allocation) = 100.0
    fee_items = [oi for oi in open_items if oi.kind == "fee"]
    assert len(fee_items) == 1
    assert fee_items[0].amount_open == 100.0

    # Return fee item should be added
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 1
    assert return_fee_items[0].amount_open == 5.0
    return True


def test_no_duplicate_in_unmatched():
    """Test R-48: each unknown return appears exactly once in unmatched."""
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

    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 2
    booking_ids = [u.booking_id for u in unknown_returns]
    assert booking_ids.count("B1R") == 1
    assert booking_ids.count("B2R") == 1
    return True


def test_unknown_return_preserves_other_allocations():
    """Test R-48: unknown returns do not affect other allocations."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 200.0, 200.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 100.0, "A Smith", "", "M001"),
        _BankLine("B2", "2026-02-01", 50.0, "A Smith", "", "M001"),
        _BankLine("B3", "2026-03-01", -50.0, "A Smith", "", "RETURN B999"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=100.0),
        Allocation(booking_id="B2", date="2026-02-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=50.0),
    ]
    unmatched_list = []
    config = {"return_fee": 5.0}

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # B1 and B2 allocations should be preserved
    b1_allocs = [a for a in allocs if a.booking_id == "B1"]
    b2_allocs = [a for a in allocs if a.booking_id == "B2"]
    assert len(b1_allocs) == 1
    assert len(b2_allocs) == 1

    # B3 should be in unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1
    assert unknown_returns[0].booking_id == "B3"

    # No return_fee (no valid returns)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0
    return True


def test_unknown_return_with_return_fee_config():
    """Test R-48: unknown returns do not add return_fee regardless of config."""
    members = [
        {"member_id": "M001", "first_name": "A", "last_name": "Smith", "family_id": "", "iban": "", "status": "regular", "left": ""},
    ]
    set_members_for_matching(members)
    open_items = [
        _make_openitem("M001", 2026, "fee", "2026-01-01", 80.0, 0.0),
    ]
    bank_lines = [
        _BankLine("B1", "2026-01-01", 80.0, "A Smith", "", "M001"),
        _BankLine("B1R", "2026-06-01", -80.0, "A Smith", "", "RETURN B999"),
    ]
    allocations = [
        Allocation(booking_id="B1", date="2026-01-01", member_id="M001", rule="R-40",
                   item_year=2026, item_kind="fee", amount=80.0),
    ]
    unmatched_list = []
    config = {"return_fee": 10.0}  # Higher return fee

    allocs, unmatched, new_items = process_returns(
        bank_lines, allocations, open_items, unmatched_list, config
    )

    # Unknown return should be in unmatched
    unknown_returns = [u for u in unmatched if u.reason == "unknown_return"]
    assert len(unknown_returns) == 1

    # No return_fee for unknown return (even with higher config value)
    return_fee_items = [oi for oi in open_items if oi.kind == "return_fee"]
    assert len(return_fee_items) == 0
    return True


def run_tests():
    tests = [
        test_unknown_return_no_return_keyword,
        test_unknown_return_booking_id_not_found,
        test_already_returned_booking,
        test_unmatched_return_no_fee_added,
        test_unknown_return_consistent_with_allocations,
        test_open_items_reflect_return_fee,
        test_open_items_reflect_restored_amounts,
        test_no_duplicate_in_unmatched,
        test_unknown_return_preserves_other_allocations,
        test_unknown_return_with_return_fee_config,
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
