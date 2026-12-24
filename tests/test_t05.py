#!/usr/bin/env python3
"""Tests for T05: Compute fee classes (R-20) and half-year fees (R-21).

Implements R-01, R-20, R-21.
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.fees import compute_fee_class, compute_fees, round_amount


class TestRoundAmount(unittest.TestCase):
    """Tests for round_amount (R-01)."""

    def test_round_half_up_005(self):
        self.assertEqual(round_amount(0.005), 0.01)

    def test_round_half_up_015(self):
        self.assertEqual(round_amount(0.015), 0.02)

    def test_round_half_up_12345(self):
        self.assertEqual(round_amount(1.2345), 1.23)

    def test_round_half_up_12355(self):
        self.assertEqual(round_amount(1.2355), 1.24)

    def test_round_half_up_100(self):
        self.assertEqual(round_amount(100), 100.0)

    def test_round_half_up_0(self):
        self.assertEqual(round_amount(0), 0.0)

    def test_round_half_up_negative(self):
        self.assertEqual(round_amount(-0.005), -0.01)


class TestComputeFeeClass(unittest.TestCase):
    """Tests for compute_fee_class (R-20)."""

    def test_honorary_status(self):
        """Honorary status always gives honorary class."""
        result = compute_fee_class('1990-01-01', 'honorary', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'honorary')

    def test_honorary_overrides_age(self):
        """Honorary overrides youth status."""
        result = compute_fee_class('2010-01-01', 'honorary', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'honorary')

    def test_youth_under_18(self):
        """Youth: under 18 on that day."""
        # Born 2010-06-15, on 2026-01-01 age is 15
        result = compute_fee_class('2010-06-15', 'regular', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'youth')

    def test_youth_on_birthday_18(self):
        """Youth: on 18th birthday, age becomes 18, so not youth."""
        # Born 2008-03-10, on 2026-03-10 age is 18
        result = compute_fee_class('2008-03-10', 'regular', date(2026, 3, 10), date(2026, 12, 31))
        self.assertEqual(result, 'adult')

    def test_youth_day_before_birthday_18(self):
        """Youth: day before 18th birthday, age is 17."""
        # Born 2008-03-10, on 2026-03-09 age is 17
        result = compute_fee_class('2008-03-10', 'regular', date(2026, 3, 9), date(2026, 12, 31))
        self.assertEqual(result, 'youth')

    def test_student_status(self):
        """Student status gives student class."""
        result = compute_fee_class('1990-01-01', 'student', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'student')

    def test_student_overrides_youth(self):
        """Student overrides youth (student must be 18+ to be student)."""
        result = compute_fee_class('2000-01-01', 'student', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'student')

    def test_pensioner_status(self):
        """Pensioner status gives pensioner class."""
        result = compute_fee_class('1990-01-01', 'pensioner', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'pensioner')

    def test_pensioner_age_65(self):
        """Age 65+ gives pensioner class."""
        # Born 1961-01-01, on 2026-01-01 age is 65
        result = compute_fee_class('1961-01-01', 'regular', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'pensioner')

    def test_pensioner_age_64(self):
        """Age 64 with regular status gives adult."""
        # Born 1962-01-01, on 2026-01-01 age is 64
        result = compute_fee_class('1962-01-01', 'regular', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'adult')

    def test_adult_default(self):
        """Adult is the default."""
        result = compute_fee_class('1980-01-01', 'regular', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'adult')

    def test_priority_honorary_over_youth(self):
        """Honorary > youth."""
        result = compute_fee_class('2010-01-01', 'honorary', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'honorary')

    def test_priority_youth_over_student(self):
        """Youth > student."""
        result = compute_fee_class('2010-01-01', 'student', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'youth')

    def test_priority_student_over_pensioner(self):
        """Student > pensioner: status=student, age 26 (not 65+)."""
        result = compute_fee_class('2000-01-01', 'student', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'student')

    def test_priority_pensioner_over_adult(self):
        """Pensioner > adult."""
        result = compute_fee_class('1980-01-01', 'pensioner', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'pensioner')

    def test_pensioner_status_over_age(self):
        """Pensioner status takes precedence over age 65+."""
        # 60 year old with pensioner status
        result = compute_fee_class('1966-01-01', 'pensioner', date(2026, 1, 1), date(2026, 12, 31))
        self.assertEqual(result, 'pensioner')


class TestComputeFees(unittest.TestCase):
    """Tests for compute_fees (R-21)."""

    def setUp(self):
        self.config = {
            'year': 2026,
            'today': '2026-12-15',
            'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
            'family_cap': 260,
            'due_date': '2026-03-31',
            'collection_date': '2027-01-15',
            'creditor': {'name': 'SC Example', 'iban': 'CH123', 'creditor_id': 'CH123'},
            'return_fee': 5,
            'reminder_fees': {'1': 0, '2': 10, '3': 20}
        }

    def test_full_year_adult(self):
        """Adult member for full year: 60 + 60 = 120."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['member_id'], 'M0001')
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['class_h2'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')
        self.assertEqual(result[0]['fee_h2'], '60.00')
        self.assertEqual(result[0]['fee'], '120.00')

    def test_half_year_joined_in_h2(self):
        """Member joins in H2: only owes H2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2026-07-15', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['class_h1'], '')
        self.assertEqual(result[0]['fee_h1'], '0.00')
        self.assertEqual(result[0]['class_h2'], 'adult')
        self.assertEqual(result[0]['fee_h2'], '60.00')
        self.assertEqual(result[0]['fee'], '60.00')

    def test_half_year_left_in_h1(self):
        """Member leaves in H1: only owes H1."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': '2026-05-01'}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')
        self.assertEqual(result[0]['class_h2'], '')
        self.assertEqual(result[0]['fee_h2'], '0.00')
        self.assertEqual(result[0]['fee'], '60.00')

    def test_youth_fee(self):
        """Youth member: 30 + 30 = 60."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '2010-06-15', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'youth')
        self.assertEqual(result[0]['class_h2'], 'youth')
        self.assertEqual(result[0]['fee_h1'], '30.00')
        self.assertEqual(result[0]['fee_h2'], '30.00')
        self.assertEqual(result[0]['fee'], '60.00')

    def test_honorary_fee(self):
        """Honorary member: 0 + 0 = 0."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1950-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'honorary', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'honorary')
        self.assertEqual(result[0]['class_h2'], 'honorary')
        self.assertEqual(result[0]['fee_h1'], '0.00')
        self.assertEqual(result[0]['fee_h2'], '0.00')
        self.assertEqual(result[0]['fee'], '0.00')

    def test_student_fee(self):
        """Student member: 40 + 40 = 80."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '2000-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'student', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'student')
        self.assertEqual(result[0]['class_h2'], 'student')
        self.assertEqual(result[0]['fee_h1'], '40.00')
        self.assertEqual(result[0]['fee_h2'], '40.00')
        self.assertEqual(result[0]['fee'], '80.00')

    def test_pensioner_fee(self):
        """Pensioner member: 40 + 40 = 80."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1960-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'pensioner', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'pensioner')
        self.assertEqual(result[0]['class_h2'], 'pensioner')
        self.assertEqual(result[0]['fee_h1'], '40.00')
        self.assertEqual(result[0]['fee_h2'], '40.00')
        self.assertEqual(result[0]['fee'], '80.00')

    def test_status_change_affects_fee_class(self):
        """Status change during the year affects the fee class for that half."""
        # Use a younger member so regular status doesn't make them pensioner by age
        members_data = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'pensioner', 'joined': '2020-01-01', 'left': ''}
        ]
        members_current = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        changes = [
            {'change_id': 'C001', 'date': '2026-07-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'regular'}
        ]
        result = compute_fees(members_current, self.config, [], 2026, members_data, changes)
        # H1: pensioner (change on 2026-07-01 doesn't affect H1)
        # H2: regular adult (change on 2026-07-01 affects H2, status=regular, age=36)
        self.assertEqual(result[0]['class_h1'], 'pensioner')
        self.assertEqual(result[0]['class_h2'], 'adult')

    def test_joined_on_h1_first_day(self):
        """Member joins on 2026-01-01: owes both halves."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2026-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')

    def test_joined_on_h2_first_day(self):
        """Member joins on 2026-07-01: only owes H2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2026-07-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], '')
        self.assertEqual(result[0]['fee_h1'], '0.00')
        self.assertEqual(result[0]['class_h2'], 'adult')
        self.assertEqual(result[0]['fee_h2'], '60.00')

    def test_left_on_h1_last_day(self):
        """Member leaves on 2026-06-30: only owes H1."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': '2026-06-30'}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')
        self.assertEqual(result[0]['class_h2'], '')
        self.assertEqual(result[0]['fee_h2'], '0.00')

    def test_left_on_h2_first_day(self):
        """Member leaves on 2026-07-01: member is a member on 2026-07-01 (inclusive), so owes H2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': '2026-07-01'}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')
        self.assertEqual(result[0]['class_h2'], 'adult')
        self.assertEqual(result[0]['fee_h2'], '60.00')

    def test_joined_in_middle_of_h1(self):
        """Member joins in middle of H1: owes H1 and H2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2026-03-15', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['class_h1'], 'adult')
        self.assertEqual(result[0]['fee_h1'], '60.00')
        self.assertEqual(result[0]['class_h2'], 'adult')
        self.assertEqual(result[0]['fee_h2'], '60.00')
        self.assertEqual(result[0]['fee'], '120.00')

    def test_sorted_by_member_id(self):
        """Result is sorted by member_id."""
        members = [
            {'member_id': 'M0003', 'first_name': 'Charlie', 'last_name': 'Brown',
             'birth_date': '1990-01-01', 'street': 'Main St 3', 'zip': '1234',
             'city': 'City1', 'email': 'charlie@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1990-01-01', 'street': 'Main St 2', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        ids = [r['member_id'] for r in result]
        self.assertEqual(ids, ['M0001', 'M0002', 'M0003'])

    def test_discount(self):
        """Discount reduces the fee."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        discounts = [
            {'member_id': 'M0001', 'year': 2026, 'percent': '25'}
        ]
        result = compute_fees(members, self.config, discounts, 2026, members, [])
        # fee = 120, discount = 25%, discount_amount = 30.00
        self.assertEqual(result[0]['discount'], '30.00')
        self.assertEqual(result[0]['fee'], '90.00')


if __name__ == '__main__':
    unittest.main()
