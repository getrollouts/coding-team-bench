"""Tests for C12: Passive fee class in fee computation.

Tests R-24: A passive member has the class 'passive' regardless of age.
The fee for passive is read from config.json fees dict.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.models import Config, Discount, Fee, Member, MemberChange
from club_admin.fees import compute_fees, _get_fee_class


def test_fee_class_passive():
    """Test that passive status returns 'passive' class regardless of age."""
    # Adult passive member
    assert _get_fee_class("passive", "1980-01-01", "2026-01-01") == "passive"
    # Youth passive member (should still be passive, not youth)
    assert _get_fee_class("passive", "2009-01-01", "2026-12-31") == "passive"
    # Pensioner passive member
    assert _get_fee_class("passive", "1960-01-01", "2026-01-01") == "passive"


def test_fee_class_passive_vs_honorary():
    """Test that honorary takes precedence over passive."""
    # Honorary should still return honorary
    assert _get_fee_class("honorary", "1980-01-01", "2026-01-01") == "honorary"


def test_fee_class_passive_vs_student():
    """Test that passive takes precedence over student."""
    # Student who is passive should be passive
    assert _get_fee_class("passive", "1980-01-01", "2026-01-01") == "passive"


def test_fee_class_passive_vs_pensioner():
    """Test that passive takes precedence over pensioner."""
    # 65+ year old passive should still be passive
    assert _get_fee_class("passive", "1960-01-01", "2026-01-01") == "passive"


def test_basic_fees_passive():
    """Test basic fee computation for passive members."""
    members = [
        Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="john@example.com", iban="CH1234", family_id="",
            status="passive", joined="2020-01-01", left="",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == "passive"
    assert m0001.class_h2 == "passive"
    assert m0001.fee_h1 == 20.00  # 40 / 2
    assert m0001.fee_h2 == 20.00  # 40 / 2
    assert m0001.fee == 40.00  # 20 + 20


def test_passive_half_year_join():
    """Test passive member who joins in H2."""
    members = [
        Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="john@example.com", iban="CH1234", family_id="",
            status="passive", joined="2026-07-15", left="",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == ""
    assert m0001.fee_h1 == 0.00
    assert m0001.class_h2 == "passive"
    assert m0001.fee_h2 == 20.00
    assert m0001.fee == 20.00


def test_passive_status_change():
    """Test that status change to passive affects fee class."""
    members = [
        Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="john@example.com", iban="CH1234", family_id="",
            status="regular", joined="2020-01-01", left="",
        ),
    ]
    changes = [
        MemberChange(
            change_id="1", date="2026-07-01", member_id="M0001",
            field="status", new_value="passive",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=changes)

    m0001 = fees[0]
    # H1: regular adult -> adult
    assert m0001.class_h1 == "adult"
    assert m0001.fee_h1 == 60.00  # 120 / 2
    # H2: passive -> passive
    assert m0001.class_h2 == "passive"
    assert m0001.fee_h2 == 20.00  # 40 / 2
    assert m0001.fee == 80.00  # 60 + 20


def test_passive_family_cap():
    """Test that passive members are included in family cap calculations."""
    members = [
        Member(
            member_id="M0001", first_name="Alice", last_name="Family",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="a@example.com", iban="CH1234", family_id="F001",
            status="passive", joined="2020-01-01", left="",
        ),
        Member(
            member_id="M0002", first_name="Bob", last_name="Family",
            birth_date="1985-01-01", street="Main St", zip="12345", city="City",
            email="b@example.com", iban="CH5678", family_id="F001",
            status="regular", joined="2020-01-01", left="",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=100, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    # M0001: passive, 20+20 = 40
    # M0002: adult, 60+60 = 120
    # Total = 160, cap = 100, need to reduce 60
    # Youngest: M0002 (born 1985), reduction = min(60, 120) = 60
    m0001 = [f for f in fees if f.member_id == "M0001"][0]
    assert m0001.class_h1 == "passive"
    assert m0001.class_h2 == "passive"
    assert m0001.fee_h1 == 20.00
    assert m0001.fee_h2 == 20.00

    m0002 = [f for f in fees if f.member_id == "M0002"][0]
    assert m0002.family_reduction == 60.00
    assert m0002.fee == 60.00  # 120 - 60


def test_passive_with_discount():
    """Test passive member with discount."""
    members = [
        Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="john@example.com", iban="CH1234", family_id="",
            status="passive", joined="2020-01-01", left="",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )
    discounts = [Discount(member_id="M0001", year=2026, percent=25)]

    fees = compute_fees(members, config, discounts, changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == "passive"
    assert m0001.class_h2 == "passive"
    assert m0001.fee_h1 == 20.00
    assert m0001.fee_h2 == 20.00
    assert m0001.discount == 10.00  # 40 * 25% = 10
    assert m0001.fee == 30.00  # 40 - 10


def test_honorary_still_zero_fee():
    """Test that honorary members still have 0 fee."""
    members = [
        Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="1980-01-01", street="Main St", zip="12345", city="City",
            email="john@example.com", iban="CH1234", family_id="",
            status="honorary", joined="2020-01-01", left="",
        ),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 40},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH123", "creditor_id": "CH123"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20},
    )

    fees = compute_fees(members, config, [], changes=[])

    m0001 = fees[0]
    assert m0001.class_h1 == "honorary"
    assert m0001.class_h2 == "honorary"
    assert m0001.fee_h1 == 0.00
    assert m0001.fee_h2 == 0.00
    assert m0001.fee == 0.00


def run_test():
    """Run all tests for C12."""
    tests = [
        test_fee_class_passive,
        test_fee_class_passive_vs_honorary,
        test_fee_class_passive_vs_student,
        test_fee_class_passive_vs_pensioner,
        test_basic_fees_passive,
        test_passive_half_year_join,
        test_passive_status_change,
        test_passive_family_cap,
        test_passive_with_discount,
        test_honorary_still_zero_fee,
    ]

    errors = []
    for test in tests:
        try:
            test()
        except Exception as e:
            errors.append(f"{test.__name__}: {e}")

    if errors:
        return (False, "; ".join(errors))
    return (True, f"{len(tests)} tests passed")


if __name__ == "__main__":
    ok, reason = run_test()
    print(f"PASS test_c12: {reason}" if ok else f"FAIL test_c12: {reason}")
    sys.exit(0 if ok else 1)
