"""Tests for ticket T02: Apply member changes (R-10) and produce rejected_changes.csv and audit.csv."""
import pytest
import os
import sys
import tempfile
import csv

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.data_types import Member, Change, RejectedChange, AuditEntry
from club_admin.members import apply_changes, process_members


class TestApplyChanges:
    """Tests for the apply_changes function."""

    def test_basic_change(self):
        """Test that a basic field change is applied correctly."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='new@example.com')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(result_members) == 1
        assert result_members[0].email == 'new@example.com'
        assert len(rejected) == 0
        assert len(audit) == 1
        assert audit[0].change_id == 'C001'
        assert audit[0].old_value == 'john@example.com'
        assert audit[0].new_value == 'new@example.com'

    def test_change_sorted_by_date_then_change_id(self):
        """Test that changes are applied in order of date, then change_id."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        # Two changes on the same date with different change_ids
        changes = [
            Change(change_id='C002', date='2026-01-15', member_id='M0001', field='email', new_value='second@example.com'),
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='first@example.com'),
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        # Both changes should be applied in order: C001 first, then C002
        # Final value should be 'second@example.com'
        assert result_members[0].email == 'second@example.com'
        assert len(audit) == 2
        assert audit[0].change_id == 'C001'
        assert audit[1].change_id == 'C002'

    def test_change_after_today_is_ignored(self):
        """Test that changes with date > today are not applied."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2027-01-15', member_id='M0001', field='email', new_value='future@example.com')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        # Change should not be applied
        assert result_members[0].email == 'john@example.com'
        assert len(rejected) == 0
        assert len(audit) == 0

    def test_change_on_today_is_applied(self):
        """Test that changes with date == today are applied."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-12-31', member_id='M0001', field='email', new_value='today@example.com')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert result_members[0].email == 'today@example.com'
        assert len(audit) == 1

    def test_unknown_member_rejected(self):
        """Test that changes for unknown members are rejected."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M9999', field='email', new_value='test@example.com')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(rejected) == 1
        assert rejected[0].reason == 'unknown_member'
        assert rejected[0].change_id == 'C001'
        assert rejected[0].member_id == 'M9999'
        assert len(audit) == 0

    def test_unknown_field_rejected(self):
        """Test that changes for unknown fields are rejected."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='unknown_field', new_value='test')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(rejected) == 1
        assert rejected[0].reason == 'unknown_field'
        assert rejected[0].change_id == 'C001'
        assert rejected[0].field == 'unknown_field'
        assert len(audit) == 0

    def test_member_id_field_rejected(self):
        """Test that changes to member_id are rejected."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='member_id', new_value='M9999')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(rejected) == 1
        assert rejected[0].reason == 'unknown_field'

    def test_empty_new_value_clears_field(self):
        """Test that empty new_value clears the field."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert result_members[0].email == ''
        assert len(audit) == 1
        assert audit[0].new_value == ''

    def test_status_change(self):
        """Test that status changes are applied correctly."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='status', new_value='student')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert result_members[0].status == 'student'
        assert len(audit) == 1
        assert audit[0].old_value == 'regular'
        assert audit[0].new_value == 'student'

    def test_left_change(self):
        """Test that left changes set the leaving date."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-06-15', member_id='M0001', field='left', new_value='2026-06-15')
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert result_members[0].left == '2026-06-15'
        assert len(audit) == 1
        assert audit[0].field == 'left'

    def test_multiple_changes_same_member(self):
        """Test multiple changes to the same member."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='first@example.com'),
            Change(change_id='C002', date='2026-02-15', member_id='M0001', field='email', new_value='second@example.com'),
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        # Final value should be the last one
        assert result_members[0].email == 'second@example.com'
        assert len(audit) == 2
        assert audit[0].new_value == 'first@example.com'
        assert audit[1].new_value == 'second@example.com'

    def test_no_changes(self):
        """Test with no changes."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = []
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(result_members) == 1
        assert len(rejected) == 0
        assert len(audit) == 0

    def test_empty_changes_list(self):
        """Test with empty changes list."""
        members = []
        changes = []
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        assert len(result_members) == 0
        assert len(rejected) == 0
        assert len(audit) == 0

    def test_rejected_changes_in_processing_order(self):
        """Test that rejected changes are in processing order."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C003', date='2026-03-15', member_id='M9999', field='email', new_value='test'),
            Change(change_id='C001', date='2026-01-15', member_id='M9998', field='email', new_value='test'),
            Change(change_id='C002', date='2026-02-15', member_id='M9997', field='email', new_value='test'),
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        # Should be in date then change_id order
        assert len(rejected) == 3
        assert rejected[0].change_id == 'C001'
        assert rejected[1].change_id == 'C002'
        assert rejected[2].change_id == 'C003'

    def test_audit_entries_in_processing_order(self):
        """Test that audit entries are in processing order."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Doe',
                birth_date='1991-01-01', street='Main St', zip='12345',
                city='City', email='jane@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C002', date='2026-02-15', member_id='M0002', field='email', new_value='new2@example.com'),
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='new1@example.com'),
        ]
        today = '2026-12-31'
        
        result_members, rejected, audit = apply_changes(members, changes, today)
        
        # Should be in date then change_id order
        assert len(audit) == 2
        assert audit[0].change_id == 'C001'
        assert audit[1].change_id == 'C002'


class TestProcessMembers:
    """Tests for the process_members function."""

    def test_process_members_returns_all_outputs(self):
        """Test that process_members returns current_members, rejected, audit, and duplicates."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        changes = [
            Change(change_id='C001', date='2026-01-15', member_id='M0001', field='email', new_value='new@example.com')
        ]
        today = '2026-12-31'
        
        current_members, rejected, audit, duplicates = process_members(members, changes, today)
        
        assert len(current_members) == 1
        assert len(rejected) == 0
        assert len(audit) == 1
        # duplicates will be empty since detect_duplicates raises NotImplementedError
        # and we catch it in process_members
        assert isinstance(duplicates, list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
