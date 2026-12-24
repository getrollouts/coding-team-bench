#!/usr/bin/env python3
"""Tests for T02: Apply member changes (R-10) and produce rejected_changes.csv and audit.csv"""
import sys
import os
import unittest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.members import apply_changes


class TestApplyChanges(unittest.TestCase):
    """Tests for apply_changes function."""

    def setUp(self):
        """Set up test data."""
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

    def test_basic_status_change(self):
        """Test a basic status change."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'student'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 0)
        self.assertEqual(len(result['audit']), 1)
        
        audit = result['audit'][0]
        self.assertEqual(audit['date'], '2026-03-01')
        self.assertEqual(audit['change_id'], 'C001')
        self.assertEqual(audit['member_id'], 'M0001')
        self.assertEqual(audit['field'], 'status')
        self.assertEqual(audit['old_value'], 'regular')
        self.assertEqual(audit['new_value'], 'student')
        
        self.assertEqual(result['members']['M0001']['status'], 'student')

    def test_unknown_member_rejected(self):
        """Test that changes for unknown members are rejected."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M9999',
             'field': 'status', 'new_value': 'student'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 1)
        self.assertEqual(len(result['audit']), 0)
        
        rejected = result['rejected'][0]
        self.assertEqual(rejected['change_id'], 'C001')
        self.assertEqual(rejected['member_id'], 'M9999')
        self.assertEqual(rejected['field'], 'status')
        self.assertEqual(rejected['reason'], 'unknown_member')

    def test_unknown_field_rejected(self):
        """Test that changes for unknown fields are rejected."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'nonexistent_field', 'new_value': 'value'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 1)
        self.assertEqual(len(result['audit']), 0)
        
        rejected = result['rejected'][0]
        self.assertEqual(rejected['change_id'], 'C001')
        self.assertEqual(rejected['member_id'], 'M0001')
        self.assertEqual(rejected['field'], 'nonexistent_field')
        self.assertEqual(rejected['reason'], 'unknown_field')

    def test_empty_new_value_clears_field(self):
        """Test that empty new_value clears the field."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'email', 'new_value': ''},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['audit']), 1)
        audit = result['audit'][0]
        self.assertEqual(audit['new_value'], '')
        self.assertEqual(result['members']['M0001']['email'], '')

    def test_changes_applied_in_order(self):
        """Test that changes are applied in order of date, then change_id."""
        changes_data = [
            {'change_id': 'C002', 'date': '2026-04-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'student'},
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'pensioner'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['audit']), 2)
        self.assertEqual(result['audit'][0]['change_id'], 'C001')
        self.assertEqual(result['audit'][0]['old_value'], 'regular')
        self.assertEqual(result['audit'][0]['new_value'], 'pensioner')
        self.assertEqual(result['audit'][1]['change_id'], 'C002')
        self.assertEqual(result['audit'][1]['old_value'], 'pensioner')
        self.assertEqual(result['audit'][1]['new_value'], 'student')
        self.assertEqual(result['members']['M0001']['status'], 'student')

    def test_future_changes_ignored(self):
        """Test that changes with date > today are ignored."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-07-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'student'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 0)
        self.assertEqual(len(result['audit']), 0)
        self.assertEqual(result['members']['M0001']['status'], 'regular')

    def test_left_field_change(self):
        """Test that changing the left field works."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-05-01', 'member_id': 'M0001',
             'field': 'left', 'new_value': '2026-05-01'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['audit']), 1)
        audit = result['audit'][0]
        self.assertEqual(audit['field'], 'left')
        self.assertEqual(audit['old_value'], '')
        self.assertEqual(audit['new_value'], '2026-05-01')
        self.assertEqual(result['members']['M0001']['left'], '2026-05-01')

    def test_multiple_members(self):
        """Test changes affecting multiple members."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'status', 'new_value': 'student'},
            {'change_id': 'C002', 'date': '2026-04-01', 'member_id': 'M0002',
             'field': 'status', 'new_value': 'pensioner'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['audit']), 2)
        self.assertEqual(len(result['rejected']), 0)
        self.assertEqual(result['members']['M0001']['status'], 'student')
        self.assertEqual(result['members']['M0002']['status'], 'pensioner')
        self.assertEqual(result['members']['M0003']['status'], 'student')

    def test_field_member_id_rejected(self):
        """Test that changing member_id is rejected as unknown_field."""
        changes_data = [
            {'change_id': 'C001', 'date': '2026-03-01', 'member_id': 'M0001',
             'field': 'member_id', 'new_value': 'M9999'},
        ]
        result = apply_changes(self.members_data, changes_data, self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 1)
        self.assertEqual(result['rejected'][0]['reason'], 'unknown_field')

    def test_no_changes(self):
        """Test with no changes data."""
        result = apply_changes(self.members_data, [], self.config, self.today)
        
        self.assertEqual(len(result['rejected']), 0)
        self.assertEqual(len(result['audit']), 0)
        self.assertEqual(result['members']['M0001']['status'], 'regular')


if __name__ == '__main__':
    unittest.main()
