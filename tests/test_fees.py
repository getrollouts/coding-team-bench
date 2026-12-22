"""Tests for fee calculation (fees.py - dev-b)."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from datetime import date
from kasse.models import Member
from kasse import fees


def create_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date),
        address="Test Address",
        email="test@example.ch",
        joined=date.fromisoformat(joined),
        family_id=family_id,
        status=status,
    )


def test_honorary_member_fee():
    """Honorary members pay 0."""
    m = create_member("M008", "Ruth Brunner", "1948-12-11", "1975-05-01", None, "honorary")
    result = fees.compute_member_fee(m)
    assert result == 0.0, f"Expected 0.0 for honorary member, got {result}"


def test_regular_adult_fee():
    """Regular adult (18+) pays 120."""
    m = create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", None, "regular")
    result = fees.compute_member_fee(m)
    assert result == 120.0, f"Expected 120.0 for regular adult, got {result}"


def test_student_fee():
    """Student pays 80."""
    m = create_member("M014", "Fabienne Schmid", "2001-08-08", "2023-02-01", None, "student")
    result = fees.compute_member_fee(m)
    assert result == 80.0, f"Expected 80.0 for student, got {result}"


def test_pensioner_fee():
    """Pensioner pays 80."""
    m = create_member("M006", "Sandra Meier", "1957-09-02", "2003-01-01", None, "pensioner")
    result = fees.compute_member_fee(m)
    assert result == 80.0, f"Expected 80.0 for pensioner, got {result}"


def test_under_18_fee():
    """Regular member under 18 pays 60."""
    # Mia Weber turns 18 on 2026-12-31, so she is under 18 for the entire year 2026
    m = create_member("M016", "Mia Weber", "2008-12-31", "2022-01-15", None, "regular")
    result = fees.compute_member_fee(m)
    assert result == 60.0, f"Expected 60.0 for under 18, got {result}"


def test_under_18_young_child():
    """Young child pays 60."""
    m = create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular")
    result = fees.compute_member_fee(m)
    assert result == 60.0, f"Expected 60.0 for under 18 child, got {result}"


def test_half_fee_july_1():
    """Member joining on July 1 pays half fee."""
    m = create_member("M017", "Daniel Graf", "1985-05-16", "2026-07-01", None, "regular")
    result = fees.compute_member_fee(m)
    assert result == 60.0, f"Expected 60.0 (half of 120) for July 1 joiner, got {result}"


def test_half_fee_august():
    """Member joining in August pays half fee."""
    m = create_member("M011", "Beat Frei", "1979-06-06", "2026-08-15", None, "regular")
    result = fees.compute_member_fee(m)
    assert result == 60.0, f"Expected 60.0 (half of 120) for August joiner, got {result}"


def test_no_half_fee_before_july():
    """Member joining before July 1 pays full fee."""
    m = create_member("M019", "Kevin Baumann", "2010-03-03", "2026-06-30", None, "regular")
    result = fees.compute_member_fee(m)
    # Kevin is under 18 (turns 18 in 2028), so base fee is 60, and he joined before July 1 -> full fee
    assert result == 60.0, f"Expected 60.0 (full child fee), got {result}"


def test_no_half_fee_prior_year():
    """Member joining in a prior year pays full fee."""
    m = create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")
    result = fees.compute_member_fee(m)
    assert result == 120.0, f"Expected 120.0 (full adult fee), got {result}"


def test_student_under_18():
    """Student status takes precedence over age. Jonas Keller is 18+ but is student."""
    m = create_member("M007", "Jonas Keller", "2003-04-25", "2022-09-01", None, "student")
    result = fees.compute_member_fee(m)
    assert result == 80.0, f"Expected 80.0 for student, got {result}"


def test_family_fee_cap():
    """Family total is capped at 260."""
    m1 = create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular")
    m2 = create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular")
    m3 = create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular")
    m4 = create_member("M004", "Nico Huber", "2015-11-21", "2021-04-01", "F01", "regular")
    family_total = fees.compute_family_fee([m1, m2, m3, m4])
    individual_sum = 120 + 120 + 60 + 60  # = 360
    assert family_total == 260.0, f"Expected 260.0 (cap), got {family_total} (sum of individual: {individual_sum})"


def test_family_under_cap():
    """Family total equals sum if under cap."""
    m1 = create_member("M009", "Laura Steiner", "2009-02-14", "2024-03-01", "F02", "regular")
    m2 = create_member("M010", "Patrick Steiner", "1976-10-19", "2024-03-01", "F02", "regular")
    family_total = fees.compute_family_fee([m1, m2])
    # Laura is under 18 (60), Patrick is adult (120) = 180
    assert family_total == 180.0, f"Expected 180.0, got {family_total}"


def test_compute_all_fees_families():
    """Test compute_all_fees for family distribution."""
    members = [
        create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular"),
        create_member("M002", "Thomas Huber", "1982-07-30", "2015-02-01", "F01", "regular"),
        create_member("M003", "Lea Huber", "2012-05-09", "2018-03-15", "F01", "regular"),
        create_member("M004", "Nico Huber", "2015-11-21", "2021-04-01", "F01", "regular"),
    ]
    result = fees.compute_all_fees(members)
    # F01: individual fees = 120+120+60+60=360, capped at 260
    # Proportional: M001=120/360*260=86.67, M002=86.67, M003=43.33, M004=43.33
    assert abs(result["M001"] - 86.67) < 0.01, f"M001: expected ~86.67, got {result['M001']}"
    assert abs(result["M002"] - 86.67) < 0.01, f"M002: expected ~86.67, got {result['M002']}"
    assert abs(result["M003"] - 43.33) < 0.01, f"M003: expected ~43.33, got {result['M003']}"
    assert abs(result["M004"] - 43.33) < 0.01, f"M004: expected ~43.33, got {result['M004']}"


def test_compute_all_fees_single_member():
    """Single member (no family) pays individual fee."""
    m = create_member("M005", "Marco Bianchi", "1990-01-17", "2019-08-20", None, "regular")
    result = fees.compute_all_fees([m])
    assert result["M005"] == 120.0, f"Expected 120.0, got {result['M005']}"


def test_compute_all_fees_honorary_in_family():
    """Honorary members in a family contribute 0 to fee."""
    m1 = create_member("M001", "Anna Huber", "1984-03-12", "2015-02-01", "F01", "regular")
    m2 = create_member("M008", "Ruth Brunner", "1948-12-11", "1975-05-01", "F01", "honorary")
    result = fees.compute_all_fees([m1, m2])
    assert result["M001"] == 120.0, f"M001: expected 120.0, got {result['M001']}"
    assert result["M008"] == 0.0, f"M008: expected 0.0, got {result['M008']}"


if __name__ == "__main__":
    test_honorary_member_fee()
    print("PASS: test_honorary_member_fee")
    test_regular_adult_fee()
    print("PASS: test_regular_adult_fee")
    test_student_fee()
    print("PASS: test_student_fee")
    test_pensioner_fee()
    print("PASS: test_pensioner_fee")
    test_under_18_fee()
    print("PASS: test_under_18_fee")
    test_under_18_young_child()
    print("PASS: test_under_18_young_child")
    test_half_fee_july_1()
    print("PASS: test_half_fee_july_1")
    test_half_fee_august()
    print("PASS: test_half_fee_august")
    test_no_half_fee_before_july()
    print("PASS: test_no_half_fee_before_july")
    test_no_half_fee_prior_year()
    print("PASS: test_no_half_fee_prior_year")
    test_student_under_18()
    print("PASS: test_student_under_18")
    test_family_fee_cap()
    print("PASS: test_family_fee_cap")
    test_family_under_cap()
    print("PASS: test_family_under_cap")
    test_compute_all_fees_families()
    print("PASS: test_compute_all_fees_families")
    test_compute_all_fees_single_member()
    print("PASS: test_compute_all_fees_single_member")
    test_compute_all_fees_honorary_in_family()
    print("PASS: test_compute_all_fees_honorary_in_family")
    print("\nAll fee tests passed!")
