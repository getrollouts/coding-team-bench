#!/usr/bin/env python3
"""Tests for T03: Produce members_current.csv (F-01) with applied changes and anonymization.

Implements R-10, R-11, R-91.
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.members import produce_members_current, apply_changes, _anonymize_member


class TestProduceMembersCurrent(unittest.TestCase):
    """Tests for produce_members_current function."""

    def setUp(self):
        self.members_data = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'street': 'Main St 2', 'zip': '1234',
             'city': 'City1', 'email': 'bob@example.ch', 'iban': 'CH5678',
             'family_id': 'F001', 'status': 'regular', 'joined': '2021-03-15', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'street': 'Main St 3', 'zip': '1234',
             'city': 'City1', 'email': 'carol@example.ch', 'iban': 'CH9012',
             'family_id': '', 'status': 'student', 'joined': '2022-09-01', 'left': ''},
        ]
        self.config = {'year': 2026, 'today': '2026-06-30'}
        self.today = date(2026, 6, 30)

    def test_basic_produces_sorted_members(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today)
        member_ids = [m['member_id'] for m in members_current]
        self.assertEqual(member_ids, sorted(member_ids))
        self.assertEqual(len(members_current), 3)

    def test_applies_changes(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
                         'field': 'status', 'new_value': 'student'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['status'], 'student')

    def test_changes_included_in_output(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today)
        expected_columns = {'member_id', 'first_name', 'last_name', 'birth_date', 'street',
                           'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'}
        for member in members_current:
            self.assertEqual(set(member.keys()), expected_columns)

    def test_all_members_including_former(self):
        members_data = [{'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
                        'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
                        'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
                        'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': '2026-01-01'}]
        members_current = produce_members_current(members_data, [], self.config, self.today)
        self.assertEqual(len(members_current), 1)
        self.assertEqual(members_current[0]['member_id'], 'M0001')
        self.assertEqual(members_current[0]['left'], '2026-01-01')

    def test_anonymize_member(self):
        member = {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
                  'birth_date': '1990-01-01', 'street': 'Main St 1', 'zip': '1234',
                  'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1234',
                  'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        anonymized = _anonymize_member(member)
        self.assertEqual(anonymized['first_name'], 'deleted')
        self.assertEqual(anonymized['last_name'], '')
        self.assertEqual(anonymized['street'], '')
        self.assertEqual(anonymized['zip'], '')
        self.assertEqual(anonymized['city'], '')
        self.assertEqual(anonymized['email'], '')
        self.assertEqual(anonymized['iban'], '')
        self.assertEqual(anonymized['birth_date'], '1990-01-01')
        self.assertEqual(anonymized['family_id'], 'F001')
        self.assertEqual(anonymized['status'], 'regular')
        self.assertEqual(anonymized['joined'], '2020-01-01')
        self.assertEqual(anonymized['left'], '')

    def test_anonymize_deleted_members(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0002'})
        m0002 = next(m for m in members_current if m['member_id'] == 'M0002')
        self.assertEqual(m0002['first_name'], 'deleted')
        self.assertEqual(m0002['last_name'], '')
        self.assertEqual(m0002['street'], '')
        self.assertEqual(m0002['zip'], '')
        self.assertEqual(m0002['city'], '')
        self.assertEqual(m0002['email'], '')
        self.assertEqual(m0002['iban'], '')
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['first_name'], 'Alice')
        self.assertEqual(m0001['email'], 'alice@example.ch')

    def test_anonymize_all_members(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001', 'M0002', 'M0003'})
        for member in members_current:
            self.assertEqual(member['first_name'], 'deleted')
            self.assertEqual(member['last_name'], '')
            self.assertEqual(member['email'], '')
            self.assertEqual(member['iban'], '')

    def test_no_deleted_members(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members=set())
        for member in members_current:
            self.assertNotEqual(member['first_name'], 'deleted')

    def test_deleted_member_not_in_members(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M9999'})
        self.assertEqual(len(members_current), 3)

    def test_changes_applied_before_anonymization(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
                         'field': 'email', 'new_value': 'newemail@example.ch'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['first_name'], 'deleted')
        self.assertEqual(m0001['email'], '')

    def test_status_change_affects_member(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
                         'field': 'status', 'new_value': 'pensioner'},
                        {'change_id': 'C002', 'date': '2026-04-01', 'member_id': 'M0002',
                         'field': 'status', 'new_value': 'student'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['status'], 'pensioner')
        m0002 = next(m for m in members_current if m['member_id'] == 'M0002')
        self.assertEqual(m0002['status'], 'student')

    def test_left_field_change(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-05-01', 'member_id': 'M0001',
                         'field': 'left', 'new_value': '2026-05-01'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['left'], '2026-05-01')

    def test_empty_new_value_clears_field(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
                         'field': 'email', 'new_value': ''}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['email'], '')

    def test_future_changes_ignored(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-07-01', 'member_id': 'M0001',
                         'field': 'status', 'new_value': 'student'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['status'], 'regular')

    def test_unknown_member_change_ignored(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M9999',
                         'field': 'status', 'new_value': 'student'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        self.assertEqual(len(members_current), 3)

    def test_unknown_field_change_ignored(self):
        changes_data = [{'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
                         'field': 'nonexistent', 'new_value': 'value'}]
        members_current = produce_members_current(self.members_data, changes_data, self.config, self.today)
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertNotIn('nonexistent', m0001)

    def test_no_changes_no_deleted(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today)
        self.assertEqual(len(members_current), 3)
        self.assertEqual(members_current[0]['member_id'], 'M0001')
        self.assertEqual(members_current[1]['member_id'], 'M0002')
        self.assertEqual(members_current[2]['member_id'], 'M0003')

    def test_sorting_member_id_ascending(self):
        members_data = [
            {'member_id': 'M0005', 'first_name': 'Eve', 'last_name': 'Brown',
             'birth_date': '1990-01-01', 'street': 'Street 5', 'zip': '1234',
             'city': 'City1', 'email': 'eve@example.ch', 'iban': 'CH5',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'street': 'Street 1', 'zip': '1234',
             'city': 'City1', 'email': 'alice@example.ch', 'iban': 'CH1',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1990-01-01', 'street': 'Street 3', 'zip': '1234',
             'city': 'City1', 'email': 'carol@example.ch', 'iban': 'CH3',
             'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        ]
        members_current = produce_members_current(members_data, [], self.config, self.today)
        member_ids = [m['member_id'] for m in members_current]
        self.assertEqual(member_ids, ['M0001', 'M0003', 'M0005'])

    def test_r91_preserves_member_id(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['member_id'], 'M0001')

    def test_r91_preserves_birth_date(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['birth_date'], '1990-01-01')

    def test_r91_preserves_family_id(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['family_id'], 'F001')

    def test_r91_preserves_status(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['status'], 'regular')

    def test_r91_preserves_joined(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['joined'], '2020-01-01')

    def test_r91_preserves_left(self):
        members_current = produce_members_current(self.members_data, [], self.config, self.today,
                                                  deleted_members={'M0001'})
        m0001 = next(m for m in members_current if m['member_id'] == 'M0001')
        self.assertEqual(m0001['left'], '')


if __name__ == '__main__':
    unittest.main()
