"""Tests for T04: Fee computation."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from clubadmin.data_types import Member, Change
from clubadmin.fees import (
    compute_fees, compute_fee_class, is_member_on_day,
    compute_class_for_half, round2,
)


def make_member(
    member_id="M0001",
    first_name="Test",
    last_name="User",
    birth_date="1990-01-01",
    street="Test St",
    zip="1234",
    city="City",
    email="test@example.com",
    iban="CH1234",
    family_id="F001",
    status="regular",
    joined="2020-01-01",
    left="",
):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date=birth_date,
        street=street,
        zip=zip,
        city=city,
        email=email,
        iban=iban,
        family_id=family_id,
        status=status,
        joined=joined,
        left=left,
    )


def make_change(change_id, date, member_id, field, new_value):
    return Change(
        change_id=change_id,
        date=date,
        member_id=member_id,
        field=field,
        new_value=new_value,
    )


class TestComputeFeeClass:
    """Tests for R-20: Fee class determination."""

    def test_honorary(self):
        assert compute_fee_class("honorary", "1990-01-01", date(2026, 1, 1)) == "honorary"

    def test_youth(self):
        # Born 2010-06-15, on 2026-01-01 age=15 -> youth
        assert compute_fee_class("regular", "2010-06-15", date(2026, 1, 1)) == "youth"

    def test_student(self):
        # Student status overrides age
        assert compute_fee_class("student", "1990-01-01", date(2026, 1, 1)) == "student"

    def test_pensioner_status(self):
        assert compute_fee_class("pensioner", "1990-01-01", date(2026, 1, 1)) == "pensioner"

    def test_pensioner_age_65(self):
        # Born 1961-01-01, on 2026-01-01 age=65 -> pensioner
        assert compute_fee_class("regular", "1961-01-01", date(2026, 1, 1)) == "pensioner"

    def test_adult(self):
        # Born 1990-01-01, on 2026-01-01 age=36 -> adult
        assert compute_fee_class("regular", "1990-01-01", date(2026, 1, 1)) == "adult"

    def test_birthday_turns_18(self):
        # Born 2008-03-10, on 2026-03-10 age=18 -> adult
        assert compute_fee_class("regular", "2008-03-10", date(2026, 3, 10)) == "adult"

    def test_birthday_turns_18_day_before(self):
        # Born 2008-03-10, on 2026-03-09 age=17 -> youth
        assert compute_fee_class("regular", "2008-03-10", date(2026, 3, 9)) == "youth"

    def test_adult_turns_65(self):
        # Born 1961-01-01, on 2026-01-01 age=65 -> pensioner
        assert compute_fee_class("regular", "1961-01-01", date(2026, 1, 1)) == "pensioner"

    def test_adult_day_before_65(self):
        # Born 1961-01-02, on 2026-01-01 age=64 -> adult
        assert compute_fee_class("regular", "1961-01-02", date(2026, 1, 1)) == "adult"


class TestIsMemberOnDay:
    """Tests for R-21: Membership check."""

    def test_active_member(self):
        m = make_member(joined="2020-01-01", left="")
        assert is_member_on_day(m, date(2026, 1, 1)) is True

    def test_member_left(self):
        m = make_member(joined="2020-01-01", left="2025-12-31")
        assert is_member_on_day(m, date(2026, 1, 1)) is False

    def test_member_left_on_day(self):
        m = make_member(joined="2020-01-01", left="2025-12-31")
        assert is_member_on_day(m, date(2025, 12, 31)) is True

    def test_member_joined_on_day(self):
        m = make_member(joined="2020-01-01", left="")
        assert is_member_on_day(m, date(2020, 1, 1)) is True

    def test_member_not_joined_yet(self):
        m = make_member(joined="2020-01-01", left="")
        assert is_member_on_day(m, date(2019, 12, 31)) is False


class TestHalfYearFees:
    """Tests for R-21: Half-year fee calculation."""

    def test_regular_member_both_halves(self):
        m = make_member()
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[])
        assert len(fees) == 1
        f = fees[0]
        assert f["class_h1"] == "adult"
        assert f["class_h2"] == "adult"
        assert f["fee_h1"] == 60.00
        assert f["fee_h2"] == 60.00
        assert f["fee"] == 120.00

    def test_member_joined_in_h2(self):
        m = make_member(joined="2026-07-01")
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[])
        assert len(fees) == 1
        f = fees[0]
        assert f["fee_h1"] == 0.00
        assert f["fee_h2"] == 60.00

    def test_member_left_in_h1(self):
        m = make_member(joined="2020-01-01", left="2026-06-30")
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[])
        assert len(fees) == 1
        f = fees[0]
        assert f["fee_h1"] == 60.00
        assert f["fee_h2"] == 0.00

    def test_member_left_before_year(self):
        m = make_member(joined="2020-01-01", left="2025-12-31")
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[])
        assert len(fees) == 0

    def test_status_change_during_year(self):
        m = make_member(status="regular")
        change = make_change("C1", "2026-07-01", "M0001", "status", "student")
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[change])
        assert len(fees) == 1
        f = fees[0]
        assert f["class_h1"] == "adult"
        assert f["class_h2"] == "student"
        assert f["fee_h1"] == 60.00
        assert f["fee_h2"] == 40.00


class TestDiscount:
    """Tests for R-22: Discount."""

    def test_discount(self):
        """Test that discount is applied correctly."""
        import tempfile
        import os
        with tempfile.TemporaryDirectory() as td:
            with open(os.path.join(td, "discounts.csv"), "w") as f:
                f.write("member_id,year,percent\n")
                f.write("M0001,2026,10\n")
            m = make_member()
            config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
            fees = compute_fees([m], config, input_dir=td, changes=[])
            f = fees[0]
            assert f["discount"] == 12.00  # 10% of 120
            assert f["fee"] == 108.00  # 120 - 12


class TestFamilyCap:
    """Tests for R-23: Family cap."""

    def test_family_cap(self):
        """Test that family cap is applied."""
        m1 = make_member(member_id="M0001", birth_date="1990-01-01")  # older
        m2 = make_member(member_id="M0002", birth_date="1995-01-01")  # younger
        m1.family_id = "F001"
        m2.family_id = "F001"
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 200}
        fees = compute_fees([m1, m2], config, input_dir=None, changes=[])
        assert len(fees) == 2
        # Total after discount = 240, cap = 200, reduction = 40
        # Youngest (M0002, born 1995) gets reduced first
        f1 = fees[0]  # M0001
        f2 = fees[1]  # M0002
        assert f1["family_reduction"] == 0.00
        assert f2["family_reduction"] == 40.00
        assert f1["fee"] == 120.00
        assert f2["fee"] == 80.00

    def test_family_cap_youngest_reduced_first(self):
        """Test that youngest member is reduced first."""
        m1 = make_member(member_id="M0001", birth_date="1990-01-01")  # older
        m2 = make_member(member_id="M0002", birth_date="1995-01-01")  # younger
        m1.family_id = "F001"
        m2.family_id = "F001"
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 100}
        fees = compute_fees([m1, m2], config, input_dir=None, changes=[])
        # Total = 240, cap = 100, reduction = 140
        # Youngest (M0002) reduced first: 120 -> 0 (reduction 120)
        # Older (M0001) reduced: 120 -> 100 (reduction 20)
        f1 = fees[0]  # M0001
        f2 = fees[1]  # M0002
        assert f1["family_reduction"] == 20.00
        assert f2["family_reduction"] == 120.00
        assert f1["fee"] == 100.00
        assert f2["fee"] == 0.00

    def test_family_cap_no_reduction(self):
        """Test that no reduction when under cap."""
        m1 = make_member(member_id="M0001", birth_date="1990-01-01")
        m2 = make_member(member_id="M0002", birth_date="1995-01-01")
        m1.family_id = "F001"
        m2.family_id = "F001"
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 300}
        fees = compute_fees([m1, m2], config, input_dir=None, changes=[])
        for f in fees:
            assert f["family_reduction"] == 0.00


class TestHonorary:
    """Test honorary members."""

    def test_honorary_member(self):
        m = make_member(status="honorary")
        config = {"year": 2026, "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}, "family_cap": 260}
        fees = compute_fees([m], config, input_dir=None, changes=[])
        assert len(fees) == 1
        f = fees[0]
        assert f["class_h1"] == "honorary"
        assert f["class_h2"] == "honorary"
        assert f["fee_h1"] == 0.00
        assert f["fee_h2"] == 0.00
        assert f["fee"] == 0.00


class TestRound2:
    """Test rounding."""

    def test_round_half_up(self):
        assert round2(0.005) == 0.01
        assert round2(0.015) == 0.02
        assert round2(0.025) == 0.03
        assert round2(0.105) == 0.11
        assert round2(0.205) == 0.21


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
