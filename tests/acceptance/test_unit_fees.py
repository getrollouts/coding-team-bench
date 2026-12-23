"""Unit tests for fees.py public functions.

Tests based on SPEC.md exact values for fees per member and family.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import date
from kasse.models import Member, FamilyFee
from kasse import fees


def _make_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date) if isinstance(birth_date, str) else birth_date,
        address="123 Main St",
        email=f"{member_id}@example.ch",
        joined=date.fromisoformat(joined) if isinstance(joined, str) else joined,
        family_id=family_id,
        status=status,
    )


# === compute_family_fees tests ===

def test_compute_family_fees_single_member_no_family():
    """A member without family_id gets their own virtual family."""
    m = _make_member("M001", "Test", "1990-01-01", "2020-01-01", None, "regular")
    result = fees.compute_family_fees([m])
    assert len(result) == 1
    key = list(result.keys())[0]
    ff = result[key]
    assert ff.members == ["M001"]
    assert ff.total_fee == 120.0


def test_compute_family_fees_regular_family():
    """A family of 2 adults + 2 children, total capped at 260."""
    members = [
        _make_member("M001", "Parent1", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Parent2", "1982-02-02", "2010-02-02", "F01", "regular"),
        _make_member("M003", "Child1", "2010-05-05", "2015-01-01", "F01", "regular"),
        _make_member("M004", "Child2", "2012-07-07", "2016-01-01", "F01", "regular"),
    ]
    result = fees.compute_family_fees(members)
    assert "F01" in result
    ff = result["F01"]
    assert ff.members == ["M001", "M002", "M003", "M004"]
    assert ff.total_fee == 260.0


def test_compute_family_fees_not_capped():
    """A small family where total < 260 should not be capped."""
    members = [
        _make_member("M001", "Parent", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Child", "2015-05-05", "2018-01-01", "F01", "regular"),
    ]
    result = fees.compute_family_fees(members)
    assert "F01" in result
    ff = result["F01"]
    assert ff.total_fee == 180.0


def test_compute_family_fees_honorary_member():
    """Honorary members pay 0, but are still part of the family."""
    members = [
        _make_member("M001", "Adult", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Honorary", "1940-01-01", "2000-01-01", "F01", "honorary"),
    ]
    result = fees.compute_family_fees(members)
    assert "F01" in result
    ff = result["F01"]
    assert ff.total_fee == 120.0


def test_compute_family_fees_mixed_categories():
    """Family with adult, student, and child."""
    members = [
        _make_member("M001", "Parent", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Student", "2005-05-05", "2015-01-01", "F01", "student"),
        _make_member("M003", "Child", "2015-07-07", "2018-01-01", "F01", "regular"),
    ]
    result = fees.compute_family_fees(members)
    assert "F01" in result
    ff = result["F01"]
    assert ff.total_fee == 260.0


def test_compute_family_fees_pensioner():
    """Pensioner fee is 80."""
    members = [
        _make_member("M001", "Pensioner", "1950-01-01", "2000-01-01", "F01", "pensioner"),
    ]
    result = fees.compute_family_fees(members)
    ff = list(result.values())[0]
    assert ff.total_fee == 80.0


# === compute_member_fees tests ===

def test_compute_member_fees_regular_adult():
    """Regular adult without late joiner: 120."""
    m = _make_member("M001", "Adult", "1980-01-01", "2020-01-01", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 120.0


def test_compute_member_fees_child():
    """Child under 18: 60."""
    m = _make_member("M001", "Child", "2015-01-01", "2020-01-01", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 60.0


def test_compute_member_fees_student():
    """Student: 80."""
    m = _make_member("M001", "Student", "2005-01-01", "2020-01-01", None, "student")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 80.0


def test_compute_member_fees_pensioner():
    """Pensioner: 80."""
    m = _make_member("M001", "Pensioner", "1950-01-01", "2020-01-01", None, "pensioner")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 80.0


def test_compute_member_fees_honorary():
    """Honorary member: 0."""
    m = _make_member("M001", "Honorary", "1940-01-01", "2020-01-01", None, "honorary")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 0.0


def test_compute_member_fees_late_joiner_adult():
    """Adult joining after June 1: half fee = 60."""
    m = _make_member("M001", "Late Adult", "1985-01-01", "2026-07-15", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 60.0


def test_compute_member_fees_late_joiner_child():
    """Child joining after June 1: half fee = 30."""
    m = _make_member("M001", "Late Child", "2015-01-01", "2026-08-01", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 30.0


def test_compute_member_fees_late_joiner_student():
    """Student joining after June 1: half fee = 40."""
    m = _make_member("M001", "Late Student", "2005-01-01", "2026-09-01", None, "student")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 40.0


def test_compute_member_fees_late_joiner_pensioner():
    """Pensioner joining after June 1: half fee = 40."""
    m = _make_member("M001", "Late Pensioner", "1950-01-01", "2026-07-01", None, "pensioner")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 40.0


def test_compute_member_fees_not_late_joiner():
    """Member joining on or before June 30: full fee."""
    m = _make_member("M001", "Early Adult", "1985-06-01", "2026-06-30", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 120.0


def test_compute_member_fees_family_equal_distribution():
    """Family fees distributed equally among members."""
    members = [
        _make_member("M001", "Parent", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Child", "2015-05-05", "2018-01-01", "F01", "regular"),
    ]
    family_fees = fees.compute_family_fees(members)
    member_fees = fees.compute_member_fees(members, family_fees)
    assert member_fees["M001"] == 90.0
    assert member_fees["M002"] == 90.0


def test_compute_member_fees_family_capped_distribution():
    """Capped family fees distributed equally."""
    members = [
        _make_member("M001", "Parent", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Parent2", "1982-02-02", "2010-02-02", "F01", "regular"),
        _make_member("M003", "Child", "2010-05-05", "2015-01-01", "F01", "regular"),
        _make_member("M004", "Child2", "2012-07-07", "2016-01-01", "F01", "regular"),
    ]
    family_fees = fees.compute_family_fees(members)
    member_fees = fees.compute_member_fees(members, family_fees)
    assert member_fees["M001"] == 65.0
    assert member_fees["M002"] == 65.0
    assert member_fees["M003"] == 65.0
    assert member_fees["M004"] == 65.0


def test_compute_member_fees_honorary_in_family():
    """Honorary member in a family still pays 0."""
    members = [
        _make_member("M001", "Adult", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Honorary", "1940-01-01", "2000-01-01", "F01", "honorary"),
    ]
    family_fees = fees.compute_family_fees(members)
    member_fees = fees.compute_member_fees(members, family_fees)
    assert member_fees["M001"] == 60.0
    assert member_fees["M002"] == 0.0


def test_compute_member_fees_status_overrides_age():
    """Status field takes precedence over age-based classification."""
    m = _make_member("M001", "Student Adult", "1980-01-01", "2020-01-01", None, "student")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 80.0


def test_compute_member_fees_child_born_dec_31():
    """Child born Dec 31 is under 18 on Dec 31 of current year."""
    m = _make_member("M001", "BornDec31", "2008-12-31", "2020-01-01", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 60.0


def test_compute_member_fees_child_born_jan_01():
    """Child born Jan 1 is 18+ on Dec 31 of current year."""
    m = _make_member("M001", "BornJan01", "2008-01-01", "2020-01-01", None, "regular")
    family_fees = fees.compute_family_fees([m])
    member_fees = fees.compute_member_fees([m], family_fees)
    assert member_fees["M001"] == 120.0


if __name__ == "__main__":
    test_funcs = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    passed = 0
    failed = 0
    for test_func in test_funcs:
        try:
            test_func()
            print(f"PASS: {test_func.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test_func.__name__}: {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
