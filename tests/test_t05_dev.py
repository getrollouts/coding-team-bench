"""Developer tests for T05 (fee class computation)."""
import pytest
from datetime import date
from src.fees import compute_fee_class, compute_half_fee, compute_fees
from src.data_types import Member, Config, FeeRecord

# Test fixtures
def make_member(member_id, birth_date, status, joined, left=None, family_id=None):
    return Member(
        member_id=member_id,
        first_name="Test",
        last_name="User",
        birth_date=birth_date,
        street="Test St",
        zip="1234",
        city="Test City",
        email="test@test.com",
        iban="CH1234567890",
        family_id=family_id or "",
        status=status,
        joined=joined,
        left=left,
    )

EXAMPLE_CONFIG = Config(
    year=2026,
    today="2026-11-06",
    fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
    family_cap=260,
    due_date="2026-03-31",
    collection_date="2027-01-15",
    creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
    return_fee=5,
    reminder_fees={"1": 0, "2": 10, "3": 20},
)


class TestComputeFeeClass:
    """Tests for R-20: fee class computation."""

    def test_honorary_overrides_all(self):
        m = make_member("M001", "1950-01-01", "honorary", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "honorary"

    def test_youth_under_18(self):
        m = make_member("M002", "2010-06-15", "regular", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "youth"  # age 15

    def test_youth_becomes_adult_on_birthday(self):
        m = make_member("M003", "2008-06-15", "regular", "2000-01-01")
        assert compute_fee_class(m, "2026-06-14") == "youth"  # age 17
        assert compute_fee_class(m, "2026-06-15") == "adult"  # age 18

    def test_pensioner_by_status(self):
        m = make_member("M004", "1980-01-01", "pensioner", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "pensioner"  # age 46, but status=pensioner

    def test_pensioner_by_age(self):
        m = make_member("M005", "1960-01-01", "regular", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "pensioner"  # age 66

    def test_pensioner_becomes_pensioner_on_65th_birthday(self):
        m = make_member("M006", "1961-01-01", "regular", "2000-01-01")
        assert compute_fee_class(m, "2025-12-31") == "adult"  # age 64
        assert compute_fee_class(m, "2026-01-01") == "pensioner"  # age 65

    def test_student(self):
        m = make_member("M007", "1980-01-01", "student", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "student"  # age 46, status=student

    def test_adult(self):
        m = make_member("M008", "1980-01-01", "regular", "2000-01-01")
        assert compute_fee_class(m, "2026-06-15") == "adult"

    def test_left_member(self):
        m = make_member("M009", "1980-01-01", "regular", "2000-01-01", left="2025-06-01")
        assert compute_fee_class(m, "2026-06-15") == "adult"  # left already

    def test_not_yet_joined(self):
        m = make_member("M010", "1980-01-01", "regular", "2027-01-01")
        assert compute_fee_class(m, "2026-06-15") == "adult"  # not joined yet


class TestComputeHalfFee:
    """Tests for R-21: half-year fee calculation."""

    def test_h1_full_year_member(self):
        m = make_member("M001", "1980-01-01", "regular", "2000-01-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == "adult"
        assert f == 60.00  # 120 / 2

    def test_h2_full_year_member(self):
        m = make_member("M001", "1980-01-01", "regular", "2000-01-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H2")
        assert c == "adult"
        assert f == 60.00  # 120 / 2

    def test_half_not_owed_joined_after_year(self):
        m = make_member("M002", "1980-01-01", "regular", "2026-07-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == ""
        assert f == 0.00

    def test_half_not_owed_left_before_year(self):
        m = make_member("M003", "1980-01-01", "regular", "2000-01-01", left="2025-06-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == ""
        assert f == 0.00

    def test_half_not_owed_left_in_h1(self):
        m = make_member("M004", "1980-01-01", "regular", "2000-01-01", left="2026-04-01")
        c1, f1 = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        c2, f2 = compute_half_fee(m, EXAMPLE_CONFIG, "H2")
        assert c1 == "adult"  # H1: member from 2000-01-01 to 2026-04-01
        assert f1 == 60.00
        assert c2 == ""  # H2: left before H2
        assert f2 == 0.00

    def test_half_fee_youth(self):
        m = make_member("M005", "2010-06-15", "regular", "2000-01-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == "youth"
        assert f == 30.00  # 60 / 2

    def test_half_fee_pensioner(self):
        m = make_member("M006", "1960-01-01", "pensioner", "2000-01-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == "pensioner"
        assert f == 40.00  # 80 / 2

    def test_half_fee_honorary(self):
        m = make_member("M007", "1950-01-01", "honorary", "2000-01-01")
        c, f = compute_half_fee(m, EXAMPLE_CONFIG, "H1")
        assert c == "honorary"
        assert f == 0.00  # 0 / 2


class TestComputeFees:
    """Tests for compute_fees."""

    def test_single_member(self):
        m = make_member("M001", "1980-01-01", "regular", "2000-01-01")
        fees = compute_fees([m], EXAMPLE_CONFIG, [])
        assert len(fees) == 1
        assert fees[0].member_id == "M001"
        assert fees[0].class_h1 == "adult"
        assert fees[0].class_h2 == "adult"
        assert fees[0].fee_h1 == 60.00
        assert fees[0].fee_h2 == 60.00
        assert fees[0].fee == 120.00

    def test_member_with_discount(self):
        m = make_member("M001", "1980-01-01", "regular", "2000-01-01")
        discounts = [{"member_id": "M001", "year": 2026, "percent": 20}]
        fees = compute_fees([m], EXAMPLE_CONFIG, discounts)
        assert len(fees) == 1
        assert fees[0].discount == 24.00  # 120 * 20% = 24
        assert fees[0].fee == 96.00  # 120 - 24

    def test_empty_members(self):
        fees = compute_fees([], EXAMPLE_CONFIG, [])
        assert len(fees) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
