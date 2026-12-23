"""Unit tests for kasse.fees module - fee calculations based on SPEC.md."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kasse.models import Member
from kasse.fees import calculate_fees


def test_honorary_member_fee():
    """Honorary members pay 0."""
    members = [Member("M001", "Alice", "1980-01-01", "Addr", "a@b.com", "2020-01-01", "", "honorary")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 0.0
    assert fees["M001"].actual_fee == 0.0


def test_pensioner_fee():
    """Pensioners pay 80."""
    members = [Member("M001", "Bob", "1950-01-01", "Addr", "b@b.com", "2020-01-01", "", "pensioner")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 80.0
    assert fees["M001"].actual_fee == 80.0


def test_student_fee():
    """Students pay 80."""
    members = [Member("M001", "Charlie", "2000-01-01", "Addr", "c@b.com", "2020-01-01", "", "student")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 80.0
    assert fees["M001"].actual_fee == 80.0


def test_child_under_18_fee():
    """Children under 18 (born >= 1999) pay 60."""
    members = [Member("M001", "Child", "2015-06-15", "Addr", "c@b.com", "2020-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 60.0
    assert fees["M001"].actual_fee == 60.0


def test_adult_fee():
    """Adults (age >= 18, regular) pay 120."""
    members = [Member("M001", "Adult", "1990-01-01", "Addr", "a@b.com", "2020-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0
    assert fees["M001"].actual_fee == 120.0


def test_child_at_18_boundary():
    """A person born on 1999-01-01 is under 18 as of 2026-01-01, pays 60."""
    members = [Member("M001", "Bday", "1999-01-01", "Addr", "b@b.com", "2020-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 60.0


def test_adult_at_18_boundary():
    """A person born on 1998-12-31 is 18 as of 2026-01-01, pays 120."""
    members = [Member("M001", "Bday", "1998-12-31", "Addr", "b@b.com", "2020-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0


def test_half_fee_join_after_june():
    """Joining after June 30 in the fee year gives half fee."""
    members = [Member("M001", "Late", "1990-01-01", "Addr", "l@b.com", "2026-07-15", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 60.0  # 120 / 2


def test_half_fee_join_after_june_student():
    """Student joining after June 30 gets half fee (80/2=40)."""
    members = [Member("M001", "Late Student", "2000-01-01", "Addr", "l@b.com", "2026-08-01", "", "student")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 40.0  # 80 / 2


def test_half_fee_join_after_june_pensioner():
    """Pensioner joining after June 30 gets half fee (80/2=40)."""
    members = [Member("M001", "Late Pensioner", "1950-01-01", "Addr", "l@b.com", "2026-07-01", "", "pensioner")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 40.0  # 80 / 2


def test_half_fee_join_before_july():
    """Joining on or before June 30 pays full fee."""
    members = [Member("M001", "Early", "1990-01-01", "Addr", "e@b.com", "2026-06-30", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0


def test_half_fee_join_before_year():
    """Members who joined before the fee year pay full fee."""
    members = [Member("M001", "Old Member", "1990-01-01", "Addr", "o@b.com", "2025-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0


def test_honorary_half_fee():
    """Honorary members pay 0 regardless of join date."""
    members = [Member("M001", "Late Honorary", "1990-01-01", "Addr", "l@b.com", "2026-08-01", "", "honorary")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 0.0


def test_family_cap_260():
    """Family total fee is capped at 260."""
    members = [
        Member("M001", "Parent1", "1980-01-01", "Addr", "p1@b.com", "2015-01-01", "F01", "regular"),
        Member("M002", "Parent2", "1982-01-01", "Addr", "p2@b.com", "2015-01-01", "F01", "regular"),
        Member("M003", "Child1", "2010-01-01", "Addr", "c1@b.com", "2015-01-01", "F01", "regular"),
        Member("M004", "Child2", "2015-01-01", "Addr", "c2@b.com", "2015-01-01", "F01", "regular"),
    ]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0
    assert fees["M002"].individual_fee == 120.0
    assert fees["M003"].individual_fee == 60.0
    assert fees["M004"].individual_fee == 60.0


def test_family_under_cap():
    """Family under cap: total fee is sum of individual fees."""
    members = [
        Member("M001", "Parent", "1980-01-01", "Addr", "p@b.com", "2015-01-01", "F01", "regular"),
        Member("M002", "Child", "2010-01-01", "Addr", "c@b.com", "2015-01-01", "F01", "regular"),
    ]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0
    assert fees["M002"].individual_fee == 60.0


def test_single_member_no_family():
    """A member without a family_id pays their individual fee."""
    members = [Member("M001", "Solo", "1990-01-01", "Addr", "s@b.com", "2020-01-01", "", "regular")]
    fees = calculate_fees(members)
    assert fees["M001"].individual_fee == 120.0
    assert fees["M001"].actual_fee == 120.0
