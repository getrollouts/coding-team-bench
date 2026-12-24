"""Tests for T05: Fee class determination (R-20) and half-year fee computation (R-21)."""
import unittest
from datetime import date
from club_admin.data_types import Member, Change
from club_admin.fees import determine_fee_class_at_date, member_owes_half, compute_fees, round_half_up


class TestDetermineFeeClassAtDate(unittest.TestCase):
    """Test R-20: Fee class determination."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left=""):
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
            family_id="F001",
            status=status,
            joined=joined,
            left=left,
        )

    def test_honorary_status(self):
        """Honorary status should always return honorary."""
        member = self._make_member(status="honorary")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "honorary")
        self.assertEqual(determine_fee_class_at_date(member, "2026-12-31"), "honorary")

    def test_youth_under_18(self):
        """Age < 18 should return youth (unless honorary)."""
        member = self._make_member(birth_date="2010-06-15", status="regular")
        # Before birthday: age 15
        self.assertEqual(determine_fee_class_at_date(member, "2026-01-01"), "youth")
        # After birthday: age 16
        self.assertEqual(determine_fee_class_at_date(member, "2026-07-01"), "youth")

    def test_youth_on_birthday(self):
        """Age changes on birthday. On birthday, age increases."""
        member = self._make_member(birth_date="2008-03-10", status="regular")
        # Day before birthday: age 17
        self.assertEqual(determine_fee_class_at_date(member, "2026-03-09"), "youth")
        # On birthday: age 18
        self.assertEqual(determine_fee_class_at_date(member, "2026-03-10"), "adult")

    def test_student_status(self):
        """Student status should return student (unless youth or honorary)."""
        member = self._make_member(birth_date="2000-01-01", status="student")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "student")

    def test_student_youth_priority(self):
        """Youth (< 18) takes priority over student."""
        member = self._make_member(birth_date="2010-06-15", status="student")
        # Age 15: youth takes priority
        self.assertEqual(determine_fee_class_at_date(member, "2026-01-01"), "youth")
        # Age 20: student
        self.assertEqual(determine_fee_class_at_date(member, "2026-07-01"), "student")

    def test_pensioner_status(self):
        """Pensioner status should return pensioner (unless youth or honorary)."""
        member = self._make_member(birth_date="1950-01-01", status="pensioner")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "pensioner")

    def test_pensioner_by_age(self):
        """Age >= 65 should return pensioner (unless honorary, youth, or student)."""
        member = self._make_member(birth_date="1961-01-01", status="regular")
        # Day before 65th birthday: age 64
        self.assertEqual(determine_fee_class_at_date(member, "2025-12-31"), "adult")
        # On 65th birthday: age 65
        self.assertEqual(determine_fee_class_at_date(member, "2026-01-01"), "pensioner")

    def test_adult(self):
        """Regular status, age 18-64, should return adult."""
        member = self._make_member(birth_date="1980-06-15", status="regular")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "adult")

    def test_adult_on_65th_birthday(self):
        """On 65th birthday, regular becomes pensioner."""
        member = self._make_member(birth_date="1961-06-15", status="regular")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "pensioner")

    def test_honorary_overrides_youth(self):
        """Honorary status takes priority over youth."""
        member = self._make_member(birth_date="2010-06-15", status="honorary")
        self.assertEqual(determine_fee_class_at_date(member, "2026-06-15"), "honorary")


class TestMemberOwesHalf(unittest.TestCase):
    """Test R-21: Half-year fee computation."""

    def _make_member(self, member_id="M0001", joined="2020-01-01", left=""):
        return Member(
            member_id=member_id,
            first_name="Test",
            last_name="User",
            birth_date="2000-01-01",
            street="Test St",
            zip="1234",
            city="Test City",
            email="test@example.com",
            iban="CH1234567890123456789",
            family_id="F001",
            status="regular",
            joined=joined,
            left=left,
        )

    def test_full_year_member(self):
        """Member for full year owes both halves."""
        member = self._make_member(joined="2020-01-01", left="")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))

    def test_member_left_during_h1(self):
        """Member who left during H1 owes H1 but not H2."""
        member = self._make_member(joined="2020-01-01", left="2026-04-22")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertFalse(member_owes_half(member, "H2", 2026))

    def test_member_left_during_h2(self):
        """Member who left during H2 owes both halves."""
        member = self._make_member(joined="2020-01-01", left="2026-09-15")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))

    def test_member_joined_during_h1(self):
        """Member who joined during H1 owes H1 but not H2 (if left before H2)."""
        member = self._make_member(joined="2026-03-01", left="2026-05-15")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertFalse(member_owes_half(member, "H2", 2026))

    def test_member_joined_during_h2(self):
        """Member who joined during H2 owes H2 but not H1."""
        member = self._make_member(joined="2026-08-01", left="")
        self.assertFalse(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))

    def test_member_joined_after_year(self):
        """Member who joined after the year owes no halves."""
        member = self._make_member(joined="2027-01-01", left="")
        self.assertFalse(member_owes_half(member, "H1", 2026))
        self.assertFalse(member_owes_half(member, "H2", 2026))

    def test_member_left_before_year(self):
        """Member who left before the year owes no halves."""
        member = self._make_member(joined="2020-01-01", left="2025-12-31")
        self.assertFalse(member_owes_half(member, "H1", 2026))
        self.assertFalse(member_owes_half(member, "H2", 2026))

    def test_member_left_on_h1_end(self):
        """Member who left on 2026-06-30 owes H1."""
        member = self._make_member(joined="2020-01-01", left="2026-06-30")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertFalse(member_owes_half(member, "H2", 2026))

    def test_member_left_on_h2_start(self):
        """Member who left on 2026-07-01 owes H2 (inclusive)."""
        member = self._make_member(joined="2020-01-01", left="2026-07-01")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))

    def test_member_joined_on_h1_start(self):
        """Member who joined on 2026-01-01 owes H1."""
        member = self._make_member(joined="2026-01-01", left="")
        self.assertTrue(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))

    def test_member_joined_on_h2_start(self):
        """Member who joined on 2026-07-01 owes H2."""
        member = self._make_member(joined="2026-07-01", left="")
        self.assertFalse(member_owes_half(member, "H1", 2026))
        self.assertTrue(member_owes_half(member, "H2", 2026))


class TestRoundHalfUp(unittest.TestCase):
    """Test R-01: Half-up rounding."""

    def test_round_half_up_basic(self):
        self.assertEqual(round_half_up(1.0), "1.00")
        self.assertEqual(round_half_up(0.5), "0.50")
        self.assertEqual(round_half_up(1.5), "1.50")

    def test_round_half_up_half(self):
        """0.005 should round up to 0.01."""
        self.assertEqual(round_half_up(0.005), "0.01")

    def test_round_half_up_down(self):
        """0.004 should round down to 0.00."""
        self.assertEqual(round_half_up(0.004), "0.00")

    def test_round_half_up_three_decimals(self):
        """1.235 should round up to 1.24."""
        self.assertEqual(round_half_up(1.235), "1.24")

    def test_round_half_up_integer(self):
        """120/2 = 60.0."""
        self.assertEqual(round_half_up(60.0), "60.00")

    def test_round_half_up_half_fee(self):
        """120/2 = 60.0, 60/2 = 30.0, 80/2 = 40.0."""
        self.assertEqual(round_half_up(120 / 2), "60.00")
        self.assertEqual(round_half_up(60 / 2), "30.00")
        self.assertEqual(round_half_up(80 / 2), "40.00")


class TestComputeFeesBasic(unittest.TestCase):
    """Test compute_fees with basic cases (no discounts, no family cap)."""

    def _make_member(self, member_id="M0001", birth_date="2000-01-01", status="regular",
                     joined="2020-01-01", left=""):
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
            family_id="F001",
            status=status,
            joined=joined,
            left=left,
        )

    def test_compute_fees_adult_full_year(self):
        """Adult member for full year should have fee 60.00 + 60.00 = 120.00."""
        member = self._make_member(joined="2020-01-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "adult")
        self.assertEqual(rec.class_h2, "adult")
        self.assertEqual(rec.fee_h1, "60.00")
        self.assertEqual(rec.fee_h2, "60.00")
        self.assertEqual(rec.fee, "120.00")

    def test_compute_fees_youth_full_year(self):
        """Youth member for full year should have fee 30.00 + 30.00 = 60.00."""
        member = self._make_member(birth_date="2010-06-15", joined="2020-01-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "youth")
        self.assertEqual(rec.class_h2, "youth")
        self.assertEqual(rec.fee_h1, "30.00")
        self.assertEqual(rec.fee_h2, "30.00")

    def test_compute_fees_only_h1(self):
        """Member who left during H1 should only owe H1."""
        member = self._make_member(joined="2020-01-01", left="2026-04-22")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "adult")
        self.assertEqual(rec.class_h2, "")
        self.assertEqual(rec.fee_h1, "60.00")
        self.assertEqual(rec.fee_h2, "0.00")

    def test_compute_fees_only_h2(self):
        """Member who joined during H2 should only owe H2."""
        member = self._make_member(joined="2026-08-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "")
        self.assertEqual(rec.class_h2, "adult")
        self.assertEqual(rec.fee_h1, "0.00")
        self.assertEqual(rec.fee_h2, "60.00")

    def test_compute_fees_honorary(self):
        """Honorary member should have 0.00 fee."""
        member = self._make_member(status="honorary", joined="2020-01-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec.class_h1, "honorary")
        self.assertEqual(rec.fee_h1, "0.00")

    def test_compute_fees_no_owes(self):
        """Member who joined after the year should not appear in output."""
        member = self._make_member(joined="2027-01-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([member], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 0)

    def test_compute_fees_multiple_members(self):
        """Multiple members should all be included."""
        m1 = self._make_member(member_id="M0001", joined="2020-01-01", left="")
        m2 = self._make_member(member_id="M0002", joined="2026-08-01", left="")
        config_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        records = compute_fees([m1, m2], config_fees, 2026, [], 0)
        self.assertEqual(len(records), 2)
        ids = {r.member_id for r in records}
        self.assertEqual(ids, {"M0001", "M0002"})


if __name__ == "__main__":
    unittest.main()
