"""Tests for T08: Bank payment processing."""
import os
import sys
import csv
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from club_admin.models import (
    Member, OpenItem, BankLine, Config, Allocation, Donation
)
from club_admin.payments import (
    process_payments, round_amount, normalize, levenshtein_distance,
    extract_member_ids, is_donation
)


def test_extract_member_ids():
    """Test R-40: extract member IDs from reference."""
    assert extract_member_ids("M0001") == ["M0001"]
    assert extract_member_ids("m-0042") == ["M0042"]
    assert extract_member_ids("M 0042") == ["M0042"]
    assert extract_member_ids("M0001 M0002") == ["M0001", "M0002"]
    assert extract_member_ids("Beitrag M0001") == ["M0001"]
    assert extract_member_ids("") == []
    assert extract_member_ids("No member id") == []
    assert extract_member_ids("M00011") == []  # M00011 is not a valid 4-digit member ID


def test_normalize():
    """Test R-11: normalize text."""
    assert normalize("Hans Mueller") == "hans mueller"
    assert normalize("Müller") == "mueller"
    assert normalize("Straße") == "strasse"
    assert normalize("Ärger") == "aerger"
    assert normalize("") == ""


def test_levenshtein_distance():
    """Test Levenshtein distance."""
    assert levenshtein_distance("", "") == 0
    assert levenshtein_distance("a", "a") == 0
    assert levenshtein_distance("abc", "abc") == 0
    assert levenshtein_distance("abc", "abd") == 1
    assert levenshtein_distance("abc", "xyz") == 3


def test_is_donation():
    """Test R-39: donation detection."""
    assert is_donation("Spende", "") == True
    assert is_donation("", "Spende") == True
    assert is_donation("Donation", "") == True
    assert is_donation("", "Donation") == True
    assert is_donation("M0001 M0002", "Beitrag") == False
    assert is_donation("M0001 Spende", "") == True  # 'spende' is a word
    assert is_donation("M0001 Spender", "") == False  # 'spende' is NOT a word


def test_round_amount():
    """Test round_amount function."""
    assert round_amount(1.005) == 1.01
    assert round_amount(1.004) == 1.0
    assert round_amount(1.5) == 1.5
    assert round_amount(0.0) == 0.0


def test_r40_single_member():
    """Test R-40: single member ID in reference."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="John Doe", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    assert len(allocations) == 1
    assert allocations[0].member_id == "M0001"
    assert allocations[0].rule == "R-40"
    assert allocations[0].amount == 120.0
    assert allocations[0].item_kind == "fee"
    assert len(unmatched) == 0
    assert items[0].amount_open == 0.0


def test_r40_partial_payment():
    """Test R-40 with partial payment (item not fully paid, no credit)."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=60.0, sender="John Doe", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # Payment of 60.0 to item of 120.0: 60.0 allocated, 60.0 item remaining, no credit
    assert len(allocations) == 1
    assert allocations[0].amount == 60.0
    assert allocations[0].item_kind == "fee"
    assert items[0].amount_open == 60.0


def test_r40_multiple_items_same_kind():
    """Test R-40 with multiple items of the same kind."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="event", date="2026-01-01", amount_original=50.0, amount_open=50.0),
        OpenItem(member_id="M0001", year=2026, kind="event", date="2026-01-02", amount_original=50.0, amount_open=50.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-03", amount=60.0, sender="John Doe", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # Should create allocations for both items
    assert len(allocations) == 2
    # First item fully paid (50.0), second partially paid (10.0)
    amounts = sorted([a.amount for a in allocations])
    assert amounts == [10.0, 50.0]
    # First item fully paid, second has 40.0 remaining
    assert items[0].amount_open == 0.0
    assert items[1].amount_open == 40.0


def test_r45_multiple_members():
    """Test R-45: multiple member IDs in reference."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
               street="123 Main", zip="1234", city="City", email="john@test.com",
               iban="", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1991-01-01",
               street="456 Main", zip="1234", city="City", email="jane@test.com",
               iban="", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
        OpenItem(member_id="M0002", year=2026, kind="fee", date="2026-01-01", amount_original=80.0, amount_open=80.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=150.0, sender="", sender_iban="", reference="M0001 M0002"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # M0001 gets 120.0 (full fee), M0002 gets 30.0 (partial)
    assert len(allocations) == 2
    amounts_by_member = {a.member_id: a.amount for a in allocations}
    assert amounts_by_member["M0001"] == 120.0
    assert amounts_by_member["M0002"] == 30.0
    assert items[0].amount_open == 0.0
    assert items[1].amount_open == 50.0


def test_r42_iban_matching():
    """Test R-42: IBAN matching."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="CH9300762011623852957", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="John Doe", sender_iban="CH93 00762 01162 38529 57", reference=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    assert len(allocations) == 1
    assert allocations[0].rule == "R-42"
    assert allocations[0].member_id == "M0001"
    assert items[0].amount_open == 0.0


def test_r43_name_matching():
    """Test R-43: name matching."""
    members = [Member(
        member_id="M0001", first_name="Hans", last_name="Mueller", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="hans@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="Hans Mueler", sender_iban="", reference=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    assert len(allocations) == 1
    assert allocations[0].rule == "R-43"
    assert allocations[0].member_id == "M0001"
    assert items[0].amount_open == 0.0


def test_r44_unmatched():
    """Test R-44: unmatched payment."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = []
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="Unknown", sender_iban="", reference=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    assert len(allocations) == 0
    assert len(unmatched) == 1
    assert unmatched[0].booking_id == "B001"


def test_r39_donation():
    """Test R-39: donation detection."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="", sender_iban="", reference="Spende"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    assert len(allocations) == 0  # Donations don't create allocations
    assert len(donations) == 1
    assert donations[0].amount == 120.0
    assert items[0].amount_open == 120.0  # Item not paid


def test_deduplication():
    """Test that duplicate booking_ids are deduplicated."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="John Doe", sender_iban="", reference="M0001"),
        BankLine(booking_id="B001", date="2026-01-16", amount=999.0, sender="Different", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # Only one allocation should be created (first in date order)
    assert len(allocations) == 1
    assert allocations[0].amount == 120.0  # First line's amount


def test_sorting_order():
    """Test that bank lines are processed in date then booking_id order."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=200.0, amount_open=200.0),
    ]
    lines = [
        BankLine(booking_id="B002", date="2026-01-15", amount=100.0, sender="", sender_iban="", reference="M0001"),
        BankLine(booking_id="B001", date="2026-01-15", amount=100.0, sender="", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # B001 should be processed first (same date, B001 < B002)
    # Both lines create allocations since item has 200.0
    assert len(allocations) == 2
    assert allocations[0].booking_id == "B001"
    assert allocations[1].booking_id == "B002"
    assert items[0].amount_open == 0.0


def test_item_ordering():
    """Test that items are paid in R-30 order."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="event", date="2026-01-01", amount_original=50.0, amount_open=50.0),
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01", amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=150.0, sender="", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(lines, items, members, config)

    # Fee (kind=0) should be paid before event (kind=1)
    # 150 total: 120 to fee, 30 to event, no credit
    assert len(allocations) == 2
    assert allocations[0].item_kind == "fee"
    assert allocations[0].amount == 120.0
    assert allocations[1].item_kind == "event"
    assert allocations[1].amount == 30.0
    assert items[0].amount_open == 20.0  # event partially paid
    assert items[1].amount_open == 0.0  # fee fully paid


def run_test():
    """Run all tests and return (success, reason)."""
    test_extract_member_ids()
    test_normalize()
    test_levenshtein_distance()
    test_is_donation()
    test_round_amount()
    test_r40_single_member()
    test_r40_partial_payment()
    test_r40_multiple_items_same_kind()
    test_r45_multiple_members()
    test_r42_iban_matching()
    test_r43_name_matching()
    test_r44_unmatched()
    test_r39_donation()
    test_deduplication()
    test_sorting_order()
    test_item_ordering()
    return True, "16 tests passed"
