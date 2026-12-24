"""Tests for T04: Compute member fees."""
import os
import sys
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club.data import Member, Fee, Discount, Change
from club.fees import round_half_up, compute_fees, _get_fee_class
from datetime import date


def test_round_half_up():
    """Test half-up rounding (R-01)."""
    assert round_half_up(0.005) == 0.01
    assert round_half_up(0.015) == 0.02
    assert round_half_up(0.025) == 0.03
    assert round_half_up(1.505) == 1.51
    assert round_half_up(2.505) == 2.51
    assert round_half_up(0.004) == 0.0
    assert round_half_up(0.001) == 0.0


def test_get_fee_class_honorary():
    """Test fee class for honorary members."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="1950-01-01",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="honorary",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2026-01-01", []) == "honorary"
    assert _get_fee_class(member, "2026-07-01", []) == "honorary"


def test_get_fee_class_youth():
    """Test fee class for youth (age < 18)."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="2010-06-15",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="regular",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2026-01-01", []) == "youth"
    assert _get_fee_class(member, "2026-06-15", []) == "youth"
    assert _get_fee_class(member, "2026-06-16", []) == "youth"


def test_get_fee_class_student():
    """Test fee class for student members."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="1990-01-01",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="student",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2026-01-01", []) == "student"


def test_get_fee_class_pensioner_by_age():
    """Test fee class for pensioner by age (>= 65)."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="1960-01-01",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="regular",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2025-12-31", []) == "pensioner"
    assert _get_fee_class(member, "2026-01-01", []) == "pensioner"


def test_get_fee_class_pensioner_by_status():
    """Test fee class for pensioner by status."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="2000-01-01",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="pensioner",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2026-01-01", []) == "pensioner"


def test_get_fee_class_adult():
    """Test fee class for adult members."""
    member = Member(
        member_id="M0001",
        first_name="Hans",
        last_name="Muller",
        birth_date="1980-01-01",
        street="Hauptstrasse 1",
        zip="4000",
        city="Basel",
        email="hans@example.ch",
        iban="CH123456",
        family_id="F001",
        status="regular",
        joined="2020-01-01",
        left=""
    )
    assert _get_fee_class(member, "2026-01-01", []) == "adult"


def test_compute_fees_basic():
    """Test basic fee computation."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="Muller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
    ]

    config = type("Config", (), {
        "year": 2026,
        "today": "2026-12-15",
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    })()

    fees = compute_fees(members, members, config, [], [])

    assert len(fees) == 1
    assert fees[0].member_id == "M0001"
    assert fees[0].year == 2026
    assert fees[0].class_h1 == "adult"
    assert fees[0].class_h2 == "adult"
    assert fees[0].fee_h1 == 60.00
    assert fees[0].fee_h2 == 60.00
    assert fees[0].discount == 0.00
    assert fees[0].family_reduction == 0.00
    assert fees[0].fee == 120.00


def test_compute_fees_half_year():
    """Test fee computation when member only owes one half."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="Muller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2026-07-01",
            left=""
        ),
    ]

    config = type("Config", (), {
        "year": 2026,
        "today": "2026-12-15",
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    })()

    fees = compute_fees(members, members, config, [], [])

    assert len(fees) == 1
    assert fees[0].class_h1 == ""
    assert fees[0].class_h2 == "adult"
    assert fees[0].fee_h1 == 0.00
    assert fees[0].fee_h2 == 60.00


def test_compute_fees_discount():
    """Test discount application."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="Muller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
    ]

    config = type("Config", (), {
        "year": 2026,
        "today": "2026-12-15",
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    })()

    discounts = [Discount(member_id="M0001", year=2026, percent=10)]

    fees = compute_fees(members, members, config, discounts, [])

    assert len(fees) == 1
    assert fees[0].discount == 12.00
    assert fees[0].fee == 108.00


def test_compute_fees_sorted():
    """Test that fees are sorted by member_id."""
    members = [
        Member(
            member_id="M0003",
            first_name="Hans",
            last_name="Muller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0001",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1980-01-01",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="peter@example.ch",
            iban="CH654321",
            family_id="F002",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Anna",
            last_name="Fischer",
            birth_date="1980-01-01",
            street="Bahnhofstrasse 3",
            zip="4058",
            city="Basel",
            email="anna@example.ch",
            iban="CH111111",
            family_id="F003",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
    ]

    config = type("Config", (), {
        "year": 2026,
        "today": "2026-12-15",
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    })()

    fees = compute_fees(members, members, config, [], [])

    assert len(fees) == 3
    assert fees[0].member_id == "M0001"
    assert fees[1].member_id == "M0002"
    assert fees[2].member_id == "M0003"


def test_compute_fees_family_cap_with_status_change():
    """
    Test that family cap is respected even if a member becomes honorary after the fee date.
    """
    year = 2026
    today = "2026-12-15"

    config = type("Config", (), {
        "year": year,
        "today": today,
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 100.00,
        "due_date": "2026-03-31",
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        "return_fee": 5,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    })()

    m001 = Member(
        member_id="M001",
        first_name="Alice",
        last_name="Smith",
        birth_date="1980-01-01",
        street="Street 1",
        zip="4000",
        city="Basel",
        email="alice@example.ch",
        iban="CH123",
        family_id="F001",
        status="regular",
        joined="2026-01-01",
        left=""
    )

    m002_original = Member(
        member_id="M002",
        first_name="Bob",
        last_name="Jones",
        birth_date="1980-01-01",
        street="Street 2",
        zip="4000",
        city="Basel",
        email="bob@example.ch",
        iban="CH456",
        family_id="F001",
        status="regular",
        joined="2026-01-01",
        left=""
    )

    m002_updated = Member(
        member_id="M002",
        first_name="Bob",
        last_name="Jones",
        birth_date="1980-01-01",
        street="Street 2",
        zip="4000",
        city="Basel",
        email="bob@example.ch",
        iban="CH456",
        family_id="F001",
        status="honorary",
        joined="2026-01-01",
        left=""
    )

    changes = [
        Change(
            change_id="C001",
            date="2026-07-02",
            member_id="M002",
            field="status",
            new_value="honorary"
        )
    ]

    original_members = [m001, m002_original]
    updated_members = [m001, m002_updated]

    fees = compute_fees(original_members, updated_members, config, [], changes)

    fee_m001 = next(f for f in fees if f.member_id == "M001")
    fee_m002 = next(f for f in fees if f.member_id == "M002")

    assert fee_m001.fee == 100.00, f"M001 fee should be 100.00, got {fee_m001.fee}"
    assert fee_m002.fee == 0.00, f"M002 fee should be 0.00, got {fee_m002.fee}"
    assert fee_m001.family_reduction == 20.00, f"M001 family_reduction should be 20.00, got {fee_m001.family_reduction}"
    assert fee_m002.family_reduction == 120.00, f"M002 family_reduction should be 120.00, got {fee_m002.family_reduction}"


if __name__ == "__main__":
    test_round_half_up()
    print("PASS: test_round_half_up")
    test_get_fee_class_honorary()
    print("PASS: test_get_fee_class_honorary")
    test_get_fee_class_youth()
    print("PASS: test_get_fee_class_youth")
    test_get_fee_class_student()
    print("PASS: test_get_fee_class_student")
    test_get_fee_class_pensioner_by_age()
    print("PASS: test_get_fee_class_pensioner_by_age")
    test_get_fee_class_pensioner_by_status()
    print("PASS: test_get_fee_class_pensioner_by_status")
    test_get_fee_class_adult()
    print("PASS: test_get_fee_class_adult")
    test_compute_fees_basic()
    print("PASS: test_compute_fees_basic")
    test_compute_fees_half_year()
    print("PASS: test_compute_fees_half_year")
    test_compute_fees_discount()
    print("PASS: test_compute_fees_discount")
    test_compute_fees_sorted()
    print("PASS: test_compute_fees_sorted")
    test_compute_fees_family_cap_with_status_change()
    print("PASS: test_compute_fees_family_cap_with_status_change")
    print("RESULT passed=12 failed=0")
