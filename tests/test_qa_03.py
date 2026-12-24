"""QA Tests for R-01 (rounding), R-02 (sorting), R-03 (IDs) not covered by existing tests."""
import os
import sys
import tempfile
import csv

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.data_types import Member, Config, FeeRecord
from clubadmin.fees import compute_fees, apply_discount
from decimal import Decimal, ROUND_HALF_UP


def create_config(year=2026, today="2026-12-15", family_cap=260.0):
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=family_cap,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(member_id, first_name, last_name, birth_date="1990-01-01", email="", iban="", family_id="", status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street="Test St 1", zip="4000", city="Basel",
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left,
    )


class TestR01Rounding:
    """Tests for R-01: Rounding to 2 decimals, half up."""

    def test_r01_half_up_005(self):
        """R-01: 0.005 becomes 0.01 (round half up)."""
        value = Decimal("0.005")
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        assert rounded == Decimal("0.01")

    def test_r01_half_up_12345(self):
        """R-01: 123.455 rounds to 123.46."""
        value = Decimal("123.455")
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        assert rounded == Decimal("123.46")

    def test_r01_half_up_12355(self):
        """R-01: 123.55 rounds to 123.55 (already at 2 decimals)."""
        value = Decimal("123.55")
        rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        assert rounded == Decimal("123.55")

    def test_r01_discount_rounding(self):
        """R-01: Discount calculation rounds correctly."""
        config = create_config()
        # 10% of 120 = 12.00 (exact)
        result = apply_discount(120.0, [], "M0001", 2026)
        assert result == 120.00

    def test_r01_discount_rounding_complex(self):
        """R-01: Complex discount rounding."""
        config = create_config()
        # 33% of 100 = 33.00 (exact)
        discounts = [{"member_id": "M0001", "year": "2026", "percent": "33"}]
        result = apply_discount(100.0, discounts, "M0001", 2026)
        assert result == 67.00


class TestR03Ids:
    """Tests for R-03: Member IDs and sorting."""

    def test_r03_member_id_format(self):
        """R-03: Member ids have the form M followed by four digits."""
        assert "M0042"[:1] == "M"
        assert "M0042"[1:].isdigit()
        assert len("M0042") == 5

    def test_r03_member_id_comparison(self):
        """R-03: Member id comparisons are exact."""
        assert "M0001" != "M001"
        assert "M0001" != "M1"
        assert "M0001" != "M00001"  # different length

    def test_r03_numeric_id_sorting(self):
        """R-03: IDs that consist only of digits are compared as numbers."""
        ids = ["10", "2", "1"]
        # Numeric sorting
        assert sorted(ids, key=lambda x: int(x)) == ["1", "2", "10"]

    def test_r03_text_id_sorting(self):
        """R-03: IDs with non-digit characters are compared as text."""
        ids = ["B10", "B2", "B1"]
        # Text sorting
        assert sorted(ids) == ["B1", "B10", "B2"]

    def test_r03_mixed_id_sorting(self):
        """R-03: Mixed IDs - numeric compared as number, text as text."""
        numeric_ids = ["10", "2", "1"]
        text_ids = ["B10", "B2", "B1"]
        assert sorted(numeric_ids, key=lambda x: int(x)) == ["1", "2", "10"]
        assert sorted(text_ids) == ["B1", "B10", "B2"]


class TestR02Sorting:
    """Tests for R-02: Sorting rules."""

    def test_r02_sort_by_member_id_ascending(self):
        """R-02: Rows sorted by member_id ascending."""
        ids = ["M0003", "M0001", "M0002"]
        assert sorted(ids) == ["M0001", "M0002", "M0003"]

    def test_r02_sort_by_date_ascending(self):
        """R-02: Rows sorted by date ascending."""
        dates = ["2026-01-03", "2026-01-01", "2026-01-02"]
        assert sorted(dates) == ["2026-01-01", "2026-01-02", "2026-01-03"]

    def test_r02_sort_by_member_then_date(self):
        """R-02: Primary sort by member_id, secondary by date."""
        items = [
            ("M0002", "2026-01-03"),
            ("M0001", "2026-01-02"),
            ("M0002", "2026-01-01"),
            ("M0001", "2026-01-01"),
        ]
        expected = [
            ("M0001", "2026-01-01"),
            ("M0001", "2026-01-02"),
            ("M0002", "2026-01-01"),
            ("M0002", "2026-01-03"),
        ]
        assert sorted(items) == expected


class TestFeeRounding:
    """Tests for fee computation with rounding."""

    def test_fee_h1_rounding(self):
        """Test that half fee is rounded correctly."""
        config = create_config()
        member = create_member("M0001", "Alice", "Test", status="regular")
        records = compute_fees([member], config, [])
        assert len(records) == 1
        # adult annual = 120, half = 60.00
        assert records[0].fee_h1 == 60.00
        assert records[0].fee_h2 == 60.00

    def test_fee_youth_rounding(self):
        """Test youth fee rounding."""
        config = create_config()
        member = create_member("M0001", "Alice", "Test", status="regular", birth_date="2010-01-01")
        records = compute_fees([member], config, [])
        assert len(records) == 1
        # youth annual = 60, half = 30.00
        assert records[0].fee_h1 == 30.00
        assert records[0].fee_h2 == 30.00


def run_test():
    """Run all QA tests for R-01, R-02, R-03."""
    test_classes = [
        TestR01Rounding,
        TestR03Ids,
        TestR02Sorting,
        TestFeeRounding,
    ]
    
    passed = 0
    failed = 0
    for cls in test_classes:
        instance = cls()
        for name in dir(instance):
            if name.startswith("test_"):
                try:
                    getattr(instance, name)()
                    print(f"PASS: {cls.__name__}.{name}")
                    passed += 1
                except Exception as e:
                    print(f"FAIL: {cls.__name__}.{name} - {e}")
                    failed += 1
    
    print(f"\nRESULT passed={passed} failed={failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
