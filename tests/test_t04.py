"""Tests for fee computation (T04 - R-20, R-21, R-22, R-23)."""
import unittest
from decimal import Decimal
from clubadmin.data_types import Member, FeeRecord, round_half_up
from clubadmin import fees as fees_mod


class TestDetermineFeeClass(unittest.TestCase):
    """Tests for R-20: Fee class determination."""

    def test_honorary(self):
        """Honorary status always results in honorary class."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="honorary", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "1990-01-01", "2026-06-15")
        self.assertEqual(result, "honorary")

    def test_youth_under_18(self):
        """Members under 18 are youth (unless honorary or student)."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="2015-06-15", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "2015-06-15", "2026-06-14")
        self.assertEqual(result, "youth")

    def test_youth_on_birthday(self):
        """On their 18th birthday, a member is no longer youth."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="2008-03-10", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "2008-03-10", "2026-03-10")
        self.assertEqual(result, "adult")

    def test_student(self):
        """Student status results in student class (unless youth or honorary)."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="student", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "1990-01-01", "2026-06-15")
        self.assertEqual(result, "student")

    def test_pensioner_status(self):
        """Pensioner status results in pensioner class."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1950-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="pensioner", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "1950-01-01", "2026-06-15")
        self.assertEqual(result, "pensioner")

    def test_pensioner_by_age(self):
        """Members aged 65+ are pensioner (unless honorary, youth, or student)."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1960-06-15", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "1960-06-15", "2025-06-15")
        self.assertEqual(result, "pensioner")

    def test_adult(self):
        """Regular members between 18 and 64 are adult."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        result = fees_mod.determine_fee_class(member, [], "1990-01-01", "2026-06-15")
        self.assertEqual(result, "adult")

    def test_status_change(self):
        """Status changes should be reflected in fee class."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        status_history = [("2026-07-01", "student")]
        result_before = fees_mod.determine_fee_class(member, status_history, "1990-01-01", "2026-06-15")
        self.assertEqual(result_before, "adult")
        result_after = fees_mod.determine_fee_class(member, status_history, "1990-01-01", "2026-07-02")
        self.assertEqual(result_after, "student")


class TestIsMemberOnDate(unittest.TestCase):
    """Tests for R-21: Membership on a date."""

    def test_member_active(self):
        """A member who joined and hasn't left is active."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        self.assertTrue(fees_mod.is_member_on_date(member, "2026-06-15"))

    def test_member_joined_later(self):
        """A member who joined after the date is not active."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2026-07-01", left=""
        )
        self.assertFalse(fees_mod.is_member_on_date(member, "2026-06-15"))

    def test_member_left_earlier(self):
        """A member who left before the date is not active."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left="2026-01-01"
        )
        self.assertFalse(fees_mod.is_member_on_date(member, "2026-06-15"))

    def test_member_left_on_date(self):
        """A member who left on the date is still active on that date."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left="2026-06-15"
        )
        self.assertTrue(fees_mod.is_member_on_date(member, "2026-06-15"))

    def test_member_joined_on_date(self):
        """A member who joined on the date is active on that date."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2026-06-15", left=""
        )
        self.assertTrue(fees_mod.is_member_on_date(member, "2026-06-15"))


class TestComputeFees(unittest.TestCase):
    """Tests for R-20, R-21, R-22, R-23: Fee computation."""

    def test_basic_fee(self):
        """Basic adult fee for a full-year member."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = []

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].member_id, "M0001")
        self.assertEqual(records[0].class_h1, "adult")
        self.assertEqual(records[0].class_h2, "adult")
        self.assertEqual(records[0].fee_h1, Decimal("60.00"))
        self.assertEqual(records[0].fee_h2, Decimal("60.00"))
        self.assertEqual(records[0].discount, Decimal("0.00"))
        self.assertEqual(records[0].family_reduction, Decimal("0.00"))
        self.assertEqual(records[0].fee, Decimal("120.00"))

    def test_honorary_fee(self):
        """Honorary members pay 0."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="honorary", joined="2020-01-01", left=""
        )
        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = []

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].fee_h1, Decimal("0.00"))
        self.assertEqual(records[0].fee_h2, Decimal("0.00"))
        self.assertEqual(records[0].fee, Decimal("0.00"))

    def test_discount(self):
        """Discount reduces the year fee."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = [{"member_id": "M0001", "year": 2026, "percent": 10}]

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].discount, Decimal("12.00"))
        self.assertEqual(records[0].fee, Decimal("108.00"))

    def test_half_year_member(self):
        """A member who joins mid-year only owes the half they are a member of."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2026-07-15", left=""
        )
        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = []

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].class_h1, "")
        self.assertEqual(records[0].fee_h1, Decimal("0.00"))
        self.assertEqual(records[0].class_h2, "adult")
        self.assertEqual(records[0].fee_h2, Decimal("60.00"))
        self.assertEqual(records[0].fee, Decimal("60.00"))

    def test_status_change_before_joined_ignored(self):
        """Status changes before the member joined should NOT apply."""
        member = Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="2000-01-01", street="Street 1", zip="1234",
            city="City", email="john@example.com", iban="",
            family_id="", status="regular", joined="2026-01-15", left=""
        )
        member._status_history = [("2026-01-10", "student")]
        member._original_status = "regular"

        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = []

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].class_h1, "adult")
        self.assertEqual(records[0].fee_h1, Decimal("60.00"))

    def test_status_change_after_joined_applies(self):
        """Status changes after the member joined should apply."""
        member = Member(
            member_id="M0001", first_name="John", last_name="Doe",
            birth_date="2000-01-01", street="Street 1", zip="1234",
            city="City", email="john@example.com", iban="",
            family_id="", status="regular", joined="2026-01-01", left=""
        )
        member._status_history = [("2026-03-01", "student")]
        member._original_status = "regular"

        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 260
        discounts = []

        records = fees_mod.compute_fees([member], config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].class_h1, "adult")
        self.assertEqual(records[0].class_h2, "student")
        self.assertEqual(records[0].fee_h1, Decimal("60.00"))
        self.assertEqual(records[0].fee_h2, Decimal("40.00"))

    def test_family_cap(self):
        """Family cap limits total family fee."""
        members = [
            Member(
                member_id="M0001", first_name="Parent", last_name="Family",
                birth_date="1980-01-01", street="Street 1", zip="1234",
                city="City", email="parent@example.com", iban="",
                family_id="F001", status="regular", joined="2020-01-01", left=""
            ),
            Member(
                member_id="M0002", first_name="Child", last_name="Family",
                birth_date="2010-06-01", street="Street 1", zip="1234",
                city="City", email="child@example.com", iban="",
                family_id="F001", status="regular", joined="2020-01-01", left=""
            ),
        ]
        config_year = 2026
        annual_fees = {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0}
        family_cap = 100
        discounts = []

        records = fees_mod.compute_fees(members, config_year, annual_fees, family_cap, discounts)
        self.assertEqual(len(records), 2)
        m0002 = [r for r in records if r.member_id == "M0002"][0]
        m0001 = [r for r in records if r.member_id == "M0001"][0]
        self.assertEqual(m0002.fee, Decimal("0.00"))
        self.assertEqual(m0001.fee, Decimal("100.00"))


class TestFindFirstMemberDay(unittest.TestCase):
    """Tests for _find_first_member_day."""

    def test_member_all_year(self):
        """Member who is active all year."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2020-01-01", left=""
        )
        result_h1 = fees_mod._find_first_member_day(member, "2026-01-01", "2026-06-30")
        self.assertEqual(result_h1, "2026-01-01")
        result_h2 = fees_mod._find_first_member_day(member, "2026-07-01", "2026-12-31")
        self.assertEqual(result_h2, "2026-07-01")

    def test_member_joins_mid_h1(self):
        """Member who joins mid-H1."""
        member = Member(
            member_id="M0001", first_name="Test", last_name="User",
            birth_date="1990-01-01", street="Street 1", zip="1234",
            city="City", email="test@example.com", iban="",
            family_id="", status="regular", joined="2026-03-15", left=""
        )
        result_h1 = fees_mod._find_first_member_day(member, "2026-01-01", "2026-06-30")
        self.assertEqual(result_h1, "2026-03-15")
        result_h2 = fees_mod._find_first_member_day(member, "2026-07-01", "2026-12-31")
        self.assertEqual(result_h2, "2026-07-01")


class TestRoundHalfUp(unittest.TestCase):
    """Tests for R-01: Rounding."""

    def test_half_up(self):
        """0.005 rounds to 0.01."""
        self.assertEqual(round_half_up(0.005), Decimal("0.01"))

    def test_round_down(self):
        """0.004 rounds to 0.00."""
        self.assertEqual(round_half_up(0.004), Decimal("0.00"))

    def test_round_up(self):
        """0.006 rounds to 0.01."""
        self.assertEqual(round_half_up(0.006), Decimal("0.01"))


def run():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestDetermineFeeClass))
    suite.addTests(loader.loadTestsFromTestCase(TestIsMemberOnDate))
    suite.addTests(loader.loadTestsFromTestCase(TestComputeFees))
    suite.addTests(loader.loadTestsFromTestCase(TestFindFirstMemberDay))
    suite.addTests(loader.loadTestsFromTestCase(TestRoundHalfUp))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    run()
