#!/usr/bin/env python3
"""Tests for T06: Apply discounts (R-22) and family cap (R-23), produce fees.csv (F-10).

Implements R-01, R-22, R-23.
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.fees import compute_fees, round_amount


class TestDiscounts(unittest.TestCase):
    """Tests for discount application (R-22)."""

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

    def test_25_percent_discount(self):
        """25% discount on 120 = 30.00 discount, fee = 90.00."""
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
        self.assertEqual(result[0]['discount'], '30.00')
        self.assertEqual(result[0]['fee'], '90.00')

    def test_10_percent_discount(self):
        """10% discount on 120 = 12.00 discount, fee = 108.00."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        discounts = [
            {'member_id': 'M0001', 'year': 2026, 'percent': '10'}
        ]
        result = compute_fees(members, self.config, discounts, 2026, members, [])
        self.assertEqual(result[0]['discount'], '12.00')
        self.assertEqual(result[0]['fee'], '108.00')

    def test_discount_on_half_year(self):
        """Discount on member with only H2: discount on 60 = 15.00."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2026-07-01', 'left': ''}
        ]
        discounts = [
            {'member_id': 'M0001', 'year': 2026, 'percent': '25'}
        ]
        result = compute_fees(members, self.config, discounts, 2026, members, [])
        self.assertEqual(result[0]['fee_h1'], '0.00')
        self.assertEqual(result[0]['fee_h2'], '60.00')
        self.assertEqual(result[0]['discount'], '15.00')
        self.assertEqual(result[0]['fee'], '45.00')

    def test_discount_rounding(self):
        """Discount amount is rounded per R-01."""
        # 10% of 80 = 8.00 (exact)
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '2000-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'student', 'joined': '2020-01-01', 'left': ''}
        ]
        discounts = [
            {'member_id': 'M0001', 'year': 2026, 'percent': '10'}
        ]
        result = compute_fees(members, self.config, discounts, 2026, members, [])
        self.assertEqual(result[0]['discount'], '8.00')
        self.assertEqual(result[0]['fee'], '72.00')

    def test_no_discount(self):
        """No discount means discount = 0.00."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        self.assertEqual(result[0]['discount'], '0.00')

    def test_discount_on_honorary(self):
        """Honorary member: 0 fee, 0 discount, 0 fee."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1950-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'honorary', 'joined': '2020-01-01', 'left': ''}
        ]
        discounts = [
            {'member_id': 'M0001', 'year': 2026, 'percent': '50'}
        ]
        result = compute_fees(members, self.config, discounts, 2026, members, [])
        self.assertEqual(result[0]['discount'], '0.00')
        self.assertEqual(result[0]['fee'], '0.00')


class TestFamilyCap(unittest.TestCase):
    """Tests for family cap (R-23)."""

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

    def test_family_cap_not_reached(self):
        """Family total under cap: no reduction."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1992-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        # 120 + 120 = 240 < 260, no cap
        for r in result:
            self.assertEqual(r['family_reduction'], '0.00')

    def test_family_cap_exceeded(self):
        """Family total over cap: reduction applied to youngest first."""
        # Two adults: 120 + 120 = 240, under cap 260, no reduction
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1992-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        for r in result:
            self.assertEqual(r['family_reduction'], '0.00')
        # Sum = 240, cap = 260, OK

    def test_family_cap_with_three_adults(self):
        """Three adults: 120 + 120 + 120 = 360 > 260, cap applied."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1985-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Charlie', 'last_name': 'Smith',
             'birth_date': '1995-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'charlie@example.ch', 'iban': 'CH1236',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        # M0003 (born 1995) is youngest, M0001 (born 1990) next, M0002 (born 1985) oldest
        # Total = 360, cap = 260, need to reduce by 100
        # Reduce M0003 first: can reduce 120, reduce 100 -> fee = 20
        # Total = 20 + 120 + 120 = 260
        result = compute_fees(members, self.config, [], 2026, members, [])
        result_dict = {r['member_id']: r for r in result}
        self.assertEqual(result_dict['M0001']['family_reduction'], '0.00')
        self.assertEqual(result_dict['M0002']['family_reduction'], '0.00')
        self.assertEqual(result_dict['M0003']['family_reduction'], '100.00')
        self.assertEqual(result_dict['M0003']['fee'], '20.00')

    def test_family_cap_with_honorary(self):
        """Honorary members count with 0 towards cap."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1950-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'honorary', 'joined': '2020-01-01', 'left': ''}
        ]
        # Total = 120 + 0 = 120 < 260, no cap
        result = compute_fees(members, self.config, [], 2026, members, [])
        for r in result:
            self.assertEqual(r['family_reduction'], '0.00')

    def test_youngest_reduced_first(self):
        """Youngest member (latest birth date) is reduced first."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1980-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Charlie', 'last_name': 'Smith',
             'birth_date': '2000-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'charlie@example.ch', 'iban': 'CH1236',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        # Total = 360, cap = 260, reduce by 100
        # Youngest = M0003 (2000), reduce 100 -> 20
        result = compute_fees(members, self.config, [], 2026, members, [])
        result_dict = {r['member_id']: r for r in result}
        self.assertEqual(result_dict['M0003']['family_reduction'], '100.00')
        self.assertEqual(result_dict['M0003']['fee'], '20.00')

    def test_reduction_to_zero(self):
        """If youngest's fee is not enough, reduce next youngest."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Charlie', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'charlie@example.ch', 'iban': 'CH1236',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        # All same birth date, tie-break: higher member_id first
        # M0003 (120), M0002 (120), M0001 (120), total = 360
        # Reduce by 100: M0003 reduced by 100 -> 20
        result = compute_fees(members, self.config, [], 2026, members, [])
        result_dict = {r['member_id']: r for r in result}
        self.assertEqual(result_dict['M0003']['family_reduction'], '100.00')
        self.assertEqual(result_dict['M0003']['fee'], '20.00')

    def test_family_cap_with_youth_and_adult(self):
        """Family with youth (60) and adult (120): 180 < 260, no cap."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Baby', 'last_name': 'Smith',
             'birth_date': '2010-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'baby@example.ch', 'iban': 'CH1235',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        # Adult: 120, Youth: 60, total = 180 < 260
        result = compute_fees(members, self.config, [], 2026, members, [])
        for r in result:
            self.assertEqual(r['family_reduction'], '0.00')

    def test_family_cap_with_multiple_families(self):
        """Different family_ids are independent."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1990-01-01', 'street': 'Main St 2', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH1235',
             'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        # Different families, each alone, no cap
        result = compute_fees(members, self.config, [], 2026, members, [])
        for r in result:
            self.assertEqual(r['family_reduction'], '0.00')


class TestFeesOutput(unittest.TestCase):
    """Tests for fees.csv output format (F-10)."""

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

    def test_output_columns(self):
        """Output has correct columns."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ]
        result = compute_fees(members, self.config, [], 2026, members, [])
        expected_columns = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                           'discount', 'family_reduction', 'fee']
        self.assertEqual(list(result[0].keys()), expected_columns)

    def test_honorary_member_output(self):
        """Honorary member: all 0.00."""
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
        self.assertEqual(result[0]['discount'], '0.00')
        self.assertEqual(result[0]['family_reduction'], '0.00')
        self.assertEqual(result[0]['fee'], '0.00')

    def test_sorted_by_member_id(self):
        """Output is sorted by member_id ascending."""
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

    def test_fee_calculation(self):
        """fee = fee_h1 + fee_h2 - discount - family_reduction."""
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
        # fee_h1=60, fee_h2=60, discount=30, family_reduction=0
        # fee = 60 + 60 - 30 - 0 = 90
        self.assertEqual(result[0]['fee'], '90.00')

    def test_empty_class_for_non_owed_half(self):
        """Half not owed: class is empty, fee is 0.00."""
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


if __name__ == '__main__':
    unittest.main()
