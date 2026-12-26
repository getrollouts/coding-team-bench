"""Tests for T04: Audit log (R-13, R-91, F-04)."""

import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import (
    apply_member_changes,
)


def test_audit_applied_change():
    """R-13: Every applied change produces one audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['date'] == '2026-01-01'
    assert audit[0]['change_id'] == 'C001'
    assert audit[0]['member_id'] == 'M0001'
    assert audit[0]['field'] == 'city'
    assert audit[0]['old_value'] == 'City'
    assert audit[0]['new_value'] == 'New City'


def test_audit_empty_value():
    """R-13: An empty new_value should be recorded as empty."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': 'CH123', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'iban', 'new_value': ''},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'iban'
    assert audit[0]['old_value'] == 'CH123'
    assert audit[0]['new_value'] == ''


def test_audit_no_changes_for_future():
    """R-13: Future changes are not applied and no audit line is created."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2027-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 0


def test_audit_no_changes_for_unknown_member():
    """R-13: Changes for unknown members are rejected and no audit line is created."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M9999', 'field': 'city', 'new_value': 'New City'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 0
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_member'


def test_audit_no_changes_for_unknown_field():
    """R-13: Changes with unknown field are rejected and no audit line is created."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'unknown_field', 'new_value': 'value'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 0
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_field'


def test_audit_status_change():
    """R-13: A status change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'status', 'new_value': 'student'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'status'
    assert audit[0]['old_value'] == 'regular'
    assert audit[0]['new_value'] == 'student'


def test_audit_left_change():
    """R-13: A left change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-06-30', 'member_id': 'M0001', 'field': 'left', 'new_value': '2026-06-30'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'left'
    assert audit[0]['old_value'] == ''
    assert audit[0]['new_value'] == '2026-06-30'


def test_audit_multiple_changes_same_member():
    """R-13: Multiple changes to the same member create multiple audit lines."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
        {'change_id': 'C002', 'date': '2026-02-01', 'member_id': 'M0001', 'field': 'email', 'new_value': 'new@example.com'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 2
    assert audit[0]['field'] == 'city'
    assert audit[1]['field'] == 'email'


def test_audit_multiple_members():
    """R-13: Changes to different members create separate audit lines."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'street': 'Other St', 'zip': '67890', 'city': 'Other City', 'email': 'jane@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2021-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
        {'change_id': 'C002', 'date': '2026-02-01', 'member_id': 'M0002', 'field': 'city', 'new_value': 'New City 2'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 2
    assert audit[0]['member_id'] == 'M0001'
    assert audit[1]['member_id'] == 'M0002'


def test_audit_order_by_date_then_change_id():
    """R-10: Changes are applied in order of date, then change_id, and audit follows this order."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C002', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City2'},
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City1'},
        {'change_id': 'C003', 'date': '2026-02-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City3'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 3
    # Should be in order: C001 (same date, lower change_id), C002, C003
    assert audit[0]['change_id'] == 'C001'
    assert audit[1]['change_id'] == 'C002'
    assert audit[2]['change_id'] == 'C003'


def test_audit_with_mixed_rejections():
    """R-13: Audit only includes applied changes, not rejected ones."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M9999', 'field': 'city', 'new_value': 'New City'},
        {'change_id': 'C002', 'date': '2026-01-02', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
        {'change_id': 'C003', 'date': '2026-01-03', 'member_id': 'M0001', 'field': 'bad_field', 'new_value': 'value'},
        {'change_id': 'C004', 'date': '2026-01-04', 'member_id': 'M0001', 'field': 'email', 'new_value': 'new@example.com'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 2
    assert audit[0]['change_id'] == 'C002'
    assert audit[1]['change_id'] == 'C004'
    assert len(rejected) == 2


def test_audit_first_name_change():
    """R-13: A first_name change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'first_name', 'new_value': 'Jane'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'first_name'
    assert audit[0]['old_value'] == 'John'
    assert audit[0]['new_value'] == 'Jane'


def test_audit_last_name_change():
    """R-13: A last_name change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'last_name', 'new_value': 'Smith'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'last_name'
    assert audit[0]['old_value'] == 'Doe'
    assert audit[0]['new_value'] == 'Smith'


def test_audit_birth_date_change():
    """R-13: A birth_date change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'birth_date', 'new_value': '1990-02-02'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'birth_date'
    assert audit[0]['old_value'] == '1990-01-01'
    assert audit[0]['new_value'] == '1990-02-02'


def test_audit_street_change():
    """R-13: A street change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'street', 'new_value': 'New St'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'street'
    assert audit[0]['old_value'] == 'Main St'
    assert audit[0]['new_value'] == 'New St'


def test_audit_zip_change():
    """R-13: A zip change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'zip', 'new_value': '54321'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'zip'
    assert audit[0]['old_value'] == '12345'
    assert audit[0]['new_value'] == '54321'


def test_audit_family_id_change():
    """R-13: A family_id change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'family_id', 'new_value': 'F001'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'family_id'
    assert audit[0]['old_value'] == ''
    assert audit[0]['new_value'] == 'F001'


def test_audit_joined_change():
    """R-13: A joined change should create an audit line."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'joined', 'new_value': '2019-01-01'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 1
    assert audit[0]['field'] == 'joined'
    assert audit[0]['old_value'] == '2020-01-01'
    assert audit[0]['new_value'] == '2019-01-01'


def test_audit_empty_audit_on_no_changes():
    """When there are no changes, audit should be empty."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = []
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 0


def test_audit_same_field_multiple_times():
    """R-13: Multiple changes to the same field create separate audit lines with correct old/new values."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City1'},
        {'change_id': 'C002', 'date': '2026-02-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City2'},
        {'change_id': 'C003', 'date': '2026-03-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City3'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 3
    # First change: old='City', new='City1'
    assert audit[0]['old_value'] == 'City'
    assert audit[0]['new_value'] == 'City1'
    # Second change: old='City1', new='City2'
    assert audit[1]['old_value'] == 'City1'
    assert audit[1]['new_value'] == 'City2'
    # Third change: old='City2', new='City3'
    assert audit[2]['old_value'] == 'City2'
    assert audit[2]['new_value'] == 'City3'
    # Final member state should have City3
    assert members[0]['city'] == 'City3'


def test_audit_change_id_sorting():
    """When dates are equal, changes are sorted by change_id."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'street': 'Other St', 'zip': '67890', 'city': 'Other City', 'email': 'jane@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2021-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C002', 'date': '2026-01-01', 'member_id': 'M0002', 'field': 'city', 'new_value': 'City2'},
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City1'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 2
    # C001 comes before C002
    assert audit[0]['change_id'] == 'C001'
    assert audit[1]['change_id'] == 'C002'


def test_audit_string_ids_sorted_correctly():
    """Change IDs that are strings should be sorted as strings."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C010', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City1'},
        {'change_id': 'C002', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City2'},
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City3'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(audit) == 3
    # String sorting: C001 < C002 < C010
    assert audit[0]['change_id'] == 'C001'
    assert audit[1]['change_id'] == 'C002'
    assert audit[2]['change_id'] == 'C010'


if __name__ == '__main__':
    import traceback
    tests = [
        test_audit_applied_change,
        test_audit_empty_value,
        test_audit_no_changes_for_future,
        test_audit_no_changes_for_unknown_member,
        test_audit_no_changes_for_unknown_field,
        test_audit_status_change,
        test_audit_left_change,
        test_audit_multiple_changes_same_member,
        test_audit_multiple_members,
        test_audit_order_by_date_then_change_id,
        test_audit_with_mixed_rejections,
        test_audit_first_name_change,
        test_audit_last_name_change,
        test_audit_birth_date_change,
        test_audit_street_change,
        test_audit_zip_change,
        test_audit_family_id_change,
        test_audit_joined_change,
        test_audit_empty_audit_on_no_changes,
        test_audit_same_field_multiple_times,
        test_audit_change_id_sorting,
        test_audit_string_ids_sorted_correctly,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
