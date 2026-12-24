"""Tests for T06: Discounts (R-22), family cap (R-23), and fees.csv (F-10)."""
import unittest
from club_admin.data_types import Member, Discount, FeeRecord
from club_admin.fees import compute_fees, round_half_up


class TestDiscounts(unittest.TestCase):
    """Test R-22: Discount application."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left="", family_id="F001"):
        return Member(
            member_id=member_id,
            first_name="Test",
            last_name="User",
            birth_date=birth_date,
            street="Test St",
            zip="1234",
            city="Test City",
            email="test@example.com",
            iban="CH1234567890123456789",
            family_id=family_id,
            status=status,
            joined=joined,
            left=left,
        )

    def test_discount_basic(self):
        """A 10% discount on adult fee (120) should give discount of 12.00."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=10.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.discount, "12.00")
        self.assertEqual(rec.fee, "108.00")

    def test_discount_partial_year(self):
        """A 20% discount on a half-year fee."""
        member = self._make_member(joined="2026-07-01", left="")  # Only H2
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=20.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        # Only H2: fee_h2 = 60.00, year_fee = 60.00, discount = 60 * 0.2 = 12.00
        self.assertEqual(rec.discount, "12.00")
        self.assertEqual(rec.fee, "48.00")

    def test_discount_rounding(self):
        """Discount should be rounded per R-01 (half up)."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        # 33% of 120 = 39.6, should round to 39.60
        discount = Discount(member_id="M0001", year=2026, percent=33.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.discount, "39.60")

    def test_discount_half_up_rounding(self):
        """Discount with 0.005 should round up."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        # 16.666...% of 120 = 20.00 (exact)
        discount = Discount(member_id="M0001", year=2026, percent=16.666)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        # 120 * 16.666 / 100 = 19.9992, rounds to 20.00
        self.assertEqual(rec.discount, "20.00")

    def test_discount_wrong_year(self):
        """Discount for wrong year should not apply."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2025, percent=10.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.discount, "0.00")

    def test_discount_wrong_member(self):
        """Discount for wrong member should not apply."""
        member = self._make_member(member_id="M0001")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0002", year=2026, percent=10.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.discount, "0.00")

    def test_discount_on_youth(self):
        """Discount on youth fee (60)."""
        member = self._make_member(birth_date="2010-01-01")  # Youth
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=50.0)
        records = compute_fees([member], config_fees, 2026, [discount], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        # year_fee = 60, discount = 30.00
        self.assertEqual(rec.discount, "30.00")
        self.assertEqual(rec.fee, "30.00")


class TestFamilyCap(unittest.TestCase):
    """Test R-23: Family cap."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left="", family_id="F001"):
        return Member(
            member_id=member_id,
            first_name="Test",
            last_name="User",
            birth_date=birth_date,
            street="Test St",
            zip="1234",
            city="Test City",
            email="test@example.com",
            iban="CH1234567890123456789",
            family_id=family_id,
            status=status,
            joined=joined,
            left=left,
        )

    def test_family_cap_single_member(self):
        """Single member with fee under cap should not be reduced."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 260.0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.family_reduction, "0.00")
        self.assertEqual(rec.fee, "120.00")

    def test_family_cap_two_members_under_cap(self):
        """Two members with total under cap should not be reduced."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")
        m2 = self._make_member(member_id="M0002", birth_date="1995-01-01")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 260.0)
        self.assertEqual(len(records), 2)
        for rec in records:
            self.assertEqual(rec.family_reduction, "0.00")

    def test_family_cap_two_members_over_cap(self):
        """Two adult members (240 total) with cap 200: youngest gets reduced."""
        m1 = self._make_member(member_id="M0001", birth_date="1980-01-01")  # older
        m2 = self._make_member(member_id="M0002", birth_date="1990-01-01")  # younger
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 200.0)
        self.assertEqual(len(records), 2)
        # Total = 240, cap = 200, excess = 40
        # Youngest (M0002) gets reduced by 40
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        self.assertEqual(m1_rec.family_reduction, "0.00")
        self.assertEqual(m2_rec.family_reduction, "40.00")
        self.assertEqual(m1_rec.fee, "120.00")
        self.assertEqual(m2_rec.fee, "80.00")

    def test_family_cap_youngest_reduced_first(self):
        """Reduction starts with youngest member (latest birth date)."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")  # youngest
        m2 = self._make_member(member_id="M0002", birth_date="1980-01-01")  # older
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 200.0)
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        # Youngest (M0001) gets reduced first
        self.assertEqual(m1_rec.family_reduction, "40.00")
        self.assertEqual(m2_rec.family_reduction, "0.00")

    def test_family_cap_equal_birth_date_higher_member_id_first(self):
        """Equal birth dates: higher member_id gets reduced first."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")
        m2 = self._make_member(member_id="M0002", birth_date="1990-01-01")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 200.0)
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        # Equal birth dates: higher member_id (M0002) gets reduced first
        self.assertEqual(m2_rec.family_reduction, "40.00")
        self.assertEqual(m1_rec.family_reduction, "0.00")

    def test_family_cap_reduction_to_zero(self):
        """Reduction can bring fee to 0."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")  # youngest
        m2 = self._make_member(member_id="M0002", birth_date="1980-01-01")  # older
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 100.0)
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        # Total = 240, cap = 100, excess = 140
        # Youngest (M0001, fee=120) reduced to 0: reduction=120, remaining=20
        # M0002 reduced by 20: fee=100
        self.assertEqual(m1_rec.family_reduction, "120.00")
        self.assertEqual(m1_rec.fee, "0.00")
        self.assertEqual(m2_rec.family_reduction, "20.00")
        self.assertEqual(m2_rec.fee, "100.00")

    def test_family_cap_honorary_count_with_zero(self):
        """Honorary members count with 0 in family cap calculation."""
        m1 = self._make_member(member_id="M0001", status="honorary")  # honorary
        m2 = self._make_member(member_id="M0002", birth_date="1990-01-01")  # adult
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 260.0)
        # Honorary has fee 0, adult has fee 120, total = 120 <= 260
        for rec in records:
            self.assertEqual(rec.family_reduction, "0.00")

    def test_family_cap_different_families(self):
        """Members of different families are not affected by each other."""
        m1 = self._make_member(member_id="M0001", family_id="F001", birth_date="1990-01-01")
        m2 = self._make_member(member_id="M0002", family_id="F002", birth_date="1990-01-01")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 200.0)
        # Each family has only one member, total per family = 120 <= 200
        for rec in records:
            self.assertEqual(rec.family_reduction, "0.00")

    def test_family_cap_empty_family_id(self):
        """Members with empty family_id are not subject to family cap."""
        m1 = self._make_member(member_id="M0001", family_id="")
        m2 = self._make_member(member_id="M0002", family_id="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 200.0)
        # No family_id, so no family cap applies
        for rec in records:
            self.assertEqual(rec.family_reduction, "0.00")

    def test_family_cap_three_members(self):
        """Family cap with three members."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")  # youngest
        m2 = self._make_member(member_id="M0002", birth_date="1985-01-01")  # middle
        m3 = self._make_member(member_id="M0003", birth_date="1980-01-01")  # oldest
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2, m3], config_fees, 2026, [], 200.0)
        # Total = 360, cap = 200, excess = 160
        # Youngest (M0001, fee=120) reduced to 0: reduction=120, remaining=40
        # Middle (M0002, fee=120) reduced by 40: fee=80
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        m3_rec = [r for r in records if r.member_id == "M0003"][0]
        self.assertEqual(m1_rec.family_reduction, "120.00")
        self.assertEqual(m1_rec.fee, "0.00")
        self.assertEqual(m2_rec.family_reduction, "40.00")
        self.assertEqual(m2_rec.fee, "80.00")
        self.assertEqual(m3_rec.family_reduction, "0.00")
        self.assertEqual(m3_rec.fee, "120.00")


class TestFeesCsvOutput(unittest.TestCase):
    """Test F-10: fees.csv output format."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left="", family_id="F001"):
        return Member(
            member_id=member_id,
            first_name="Test",
            last_name="User",
            birth_date=birth_date,
            street="Test St",
            zip="1234",
            city="Test City",
            email="test@example.com",
            iban="CH1234567890123456789",
            family_id=family_id,
            status=status,
            joined=joined,
            left=left,
        )

    def test_fees_csv_columns(self):
        """Fees should have all required columns."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 260.0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertIsInstance(rec.member_id, str)
        self.assertIsInstance(rec.year, int)
        self.assertIsInstance(rec.class_h1, str)
        self.assertIsInstance(rec.class_h2, str)
        self.assertIsInstance(rec.fee_h1, str)
        self.assertIsInstance(rec.fee_h2, str)
        self.assertIsInstance(rec.discount, str)
        self.assertIsInstance(rec.family_reduction, str)
        self.assertIsInstance(rec.fee, str)

    def test_fees_sorted_by_member_id(self):
        """Fees should be sorted by member_id."""
        m1 = self._make_member(member_id="M0003")
        m2 = self._make_member(member_id="M0001")
        m3 = self._make_member(member_id="M0002")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2, m3], config_fees, 2026, [], 260.0)
        ids = [r.member_id for r in records]
        self.assertEqual(ids, ["M0001", "M0002", "M0003"])

    def test_fees_only_members_owing_half(self):
        """Only members who owe at least one half should be included."""
        m1 = self._make_member(member_id="M0001", joined="2020-01-01", left="")  # Full year
        m2 = self._make_member(member_id="M0002", joined="2027-01-01", left="")  # Joined after year
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 260.0)
        ids = [r.member_id for r in records]
        self.assertEqual(ids, ["M0001"])

    def test_fees_empty_class_for_non_owed_half(self):
        """Class should be empty if half is not owed."""
        member = self._make_member(joined="2026-07-01", left="")  # Only H2
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 260.0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "")
        self.assertEqual(rec.fee_h1, "0.00")
        self.assertEqual(rec.class_h2, "adult")
        self.assertEqual(rec.fee_h2, "60.00")

    def test_honorary_member_in_output(self):
        """Honorary members should appear with 0.00 fees."""
        member = self._make_member(status="honorary")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 260.0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.fee_h1, "0.00")
        self.assertEqual(rec.fee_h2, "0.00")
        self.assertEqual(rec.fee, "0.00")

    def test_fee_calculation_with_discount_and_reduction(self):
        """Fee = fee_h1 + fee_h2 - discount - family_reduction."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=10.0)
        records = compute_fees([member], config_fees, 2026, [discount], 260.0)
        rec = records[0]
        # fee = 60 + 60 - 12 - 0 = 108
        self.assertEqual(rec.fee, "108.00")

    def test_fee_format_two_decimals(self):
        """All amount fields should have exactly two decimal places."""
        member = self._make_member()
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 260.0)
        rec = records[0]
        for field in ["fee_h1", "fee_h2", "discount", "family_reduction", "fee"]:
            value = getattr(rec, field)
            self.assertRegex(value, r'^\d+\.\d{2}$')


class TestIntegration(unittest.TestCase):
    """Integration tests combining discounts and family cap."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left="", family_id="F001"):
        return Member(
            member_id=member_id,
            first_name="Test",
            last_name="User",
            birth_date=birth_date,
            street="Test St",
            zip="1234",
            city="Test City",
            email="test@example.com",
            iban="CH1234567890123456789",
            family_id=family_id,
            status=status,
            joined=joined,
            left=left,
        )

    def test_discount_then_family_cap(self):
        """Discount is applied first, then family cap."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")  # youngest
        m2 = self._make_member(member_id="M0002", birth_date="1980-01-01")  # older
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=50.0)  # 50% on M0001
        records = compute_fees([m1, m2], config_fees, 2026, [discount], 200.0)
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        # M0001: year_fee = 120, discount = 60, effective = 60
        # M0002: year_fee = 120, discount = 0, effective = 120
        # Total = 180 <= 200, no family cap reduction
        self.assertEqual(m1_rec.discount, "60.00")
        self.assertEqual(m1_rec.family_reduction, "0.00")
        self.assertEqual(m1_rec.fee, "60.00")
        self.assertEqual(m2_rec.discount, "0.00")
        self.assertEqual(m2_rec.family_reduction, "0.00")
        self.assertEqual(m2_rec.fee, "120.00")

    def test_discount_then_family_cap_reduction(self):
        """Discount reduces effective fee before family cap."""
        m1 = self._make_member(member_id="M0001", birth_date="1990-01-01")  # youngest
        m2 = self._make_member(member_id="M0002", birth_date="1980-01-01")  # older
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        discount = Discount(member_id="M0001", year=2026, percent=50.0)  # 50% on M0001
        records = compute_fees([m1, m2], config_fees, 2026, [discount], 150.0)
        m1_rec = [r for r in records if r.member_id == "M0001"][0]
        m2_rec = [r for r in records if r.member_id == "M0002"][0]
        # M0001: year_fee = 120, discount = 60, effective = 60
        # M0002: year_fee = 120, discount = 0, effective = 120
        # Total = 180 > 150, excess = 30
        # Youngest (M0001, effective=60) reduced by 30: fee=30
        self.assertEqual(m1_rec.discount, "60.00")
        self.assertEqual(m1_rec.family_reduction, "30.00")
        self.assertEqual(m1_rec.fee, "30.00")
        self.assertEqual(m2_rec.discount, "0.00")
        self.assertEqual(m2_rec.family_reduction, "0.00")
        self.assertEqual(m2_rec.fee, "120.00")


if __name__ == "__main__":
    unittest.main()
