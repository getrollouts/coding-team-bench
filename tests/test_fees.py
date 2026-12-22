#!/usr/bin/env python3
"""Tests for fee calculation module."""

import sys
from pathlib import Path

# Add the repo root to the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import date
from kasse.models import Member
from kasse.fees import calculate_individual_fee, calculate_all_fees, FAMILY_CAP


def create_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member object."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date),
        address="Test Address",
        email="test@example.com",
        joined=date.fromisoformat(joined),
        family_id=family_id,
        status=status,
    )


def test_honorary_member_fee_zero():
    """Honorary members should pay nothing."""
    member = create_member("M001", "Test", "1980-01-01", "2015-01-01", None, "honorary")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 0.0, f"Expected 0.0 for honorary member, got {fee}"


def test_adult_fee():
    """Adults (18+) on Jan 1 should pay 120."""
    member = create_member("M001", "Adult", "1980-06-15", "2015-01-01", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0 for adult, got {fee}"


def test_child_fee():
    """Children under 18 on Jan 1 should pay 60."""
    member = create_member("M001", "Child", "2015-05-01", "2018-01-01", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for child, got {fee}"


def test_student_fee():
    """Students should pay 80."""
    member = create_member("M001", "Student", "2000-01-01", "2020-01-01", None, "student")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0 for student, got {fee}"


def test_pensioner_fee():
    """Pensioners should pay 80."""
    member = create_member("M001", "Pensioner", "1950-01-01", "2010-01-01", None, "pensioner")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0 for pensioner, got {fee}"


def test_late_joining_discount():
    """Members who join after June 30 pay half fee."""
    member = create_member("M001", "Late Joiner", "1990-01-01", "2026-07-01", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for late joining adult (half of 120), got {fee}"


def test_late_joining_student():
    """Late joining student pays half."""
    member = create_member("M001", "Late Student", "2000-01-01", "2026-08-01", None, "student")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 40.0, f"Expected 40.0 for late joining student (half of 80), got {fee}"


def test_joined_june_30_no_discount():
    """June 30 is NOT after June 30, so no discount."""
    member = create_member("M001", "June30", "1990-01-01", "2026-06-30", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0 for member joining on June 30, got {fee}"


def test_example_member_M001():
    """Anna Huber: regular adult, joined 2015, not late. Fee = 120."""
    member = create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 120.0, f"Expected 120.0 for M001, got {fee}"


def test_example_member_M005():
    """Marco Bianchi: regular adult, joined 2019-08-20 (after June 30). Fee = 60."""
    member = create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M005, got {fee}"


def test_example_member_M007():
    """Jonas Keller: student, joined 2022-09-01 (after June 30). Fee = 40."""
    member = create_member("M007", "Jonas Keller", "2003-04-25", "2022-09-01", None, "student")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 40.0, f"Expected 40.0 for M007, got {fee}"


def test_example_member_M011():
    """Beat Frei: regular adult, joined 2026-08-15 (after June 30). Fee = 60."""
    member = create_member("M011", "Beat Frei", "1979-06-06", "2026-08-15", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M011, got {fee}"


def test_example_member_M017():
    """Daniel Graf: regular adult, joined 2026-07-01 (after June 30). Fee = 60."""
    member = create_member("M017", "Daniel Graf", "1985-05-16", "2026-07-01", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M017, got {fee}"


def test_example_member_M019():
    """Kevin Baumann: regular, joined 2026-06-30. Fee = 60 (child, under 18)."""
    member = create_member("M019", "Kevin Baumann", "2010-03-03", "2026-06-30", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M019 (child), got {fee}"


def test_example_member_M003():
    """Lea Huber: regular, age 13 on Jan 1 2026. Fee = 60."""
    member = create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M003 (child), got {fee}"


def test_example_member_M008():
    """Ruth Brunner: honorary. Fee = 0."""
    member = create_member("M008", "Ruth Brunner", "1948-12-11", "1975-05-01", None, "honorary")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 0.0, f"Expected 0.0 for M008 (honorary), got {fee}"


def test_example_member_M014():
    """Fabienne Schmid: student, joined 2023-02-01. Fee = 80."""
    member = create_member("M014", "Fabienne Schmid", "2001-08-08", "2023-02-01", None, "student")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0 for M014 (student, not late), got {fee}"


def test_example_member_M024():
    """Nadine Lehmann: regular, joined 2018-09-01 (after June 30). Fee = 60."""
    member = create_member("M024", "Nadine Lehmann", "1991-11-11", "2018-09-01", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M024 (late joining), got {fee}"


def test_example_member_M009():
    """Laura Steiner: regular, age 16 on Jan 1 2026. Fee = 60."""
    member = create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M009 (child), got {fee}"


def test_example_member_M022():
    """Tim Zimmermann: student, joined 2014-04-01. Fee = 80."""
    member = create_member("M022", "Tim Zimmermann", "2006-08-01", "2014-04-01", "F03", "student")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 80.0, f"Expected 80.0 for M022 (student, not late), got {fee}"


def test_example_member_M016():
    """Mia Weber: regular, age 17 on Jan 1 2026. Fee = 60."""
    member = create_member("M016", "Mia Weber", "2008-12-31", "2022-01-15", None, "regular")
    fee = calculate_individual_fee(member, 2026)
    assert fee == 60.0, f"Expected 60.0 for M016 (child, under 18 on Jan 1), got {fee}"
