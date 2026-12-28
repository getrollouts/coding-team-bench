# tests/test_members.py - Tests for members module

import csv
import os
import tempfile
from members import load_members, load_changes, apply_changes, find_duplicates
from utils import normalize, levenshtein


def _write_csv(path, rows):
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def test_load_members_basic():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        members = load_members(members_path)
        assert len(members) == 1
        assert members[0]['member_id'] == 'M001'


def test_apply_status_change():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        changes_path = os.path.join(td, 'changes.csv')
        _write_csv(changes_path, [
            {'change_id': '1', 'date': '2026-06-15', 'member_id': 'M001', 'field': 'status', 'new_value': 'student'}
        ])
        members, audit, rejected = apply_changes(load_members(members_path), load_changes(changes_path), '2026-12-31')
        assert members[0]['status'] == 'student'
        assert len(rejected) == 0
        assert len(audit) == 1
        assert audit[0]['field'] == 'status'


def test_future_change_ignored():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        changes_path = os.path.join(td, 'changes.csv')
        _write_csv(changes_path, [
            {'change_id': '1', 'date': '2027-01-01', 'member_id': 'M001', 'field': 'status', 'new_value': 'student'}
        ])
        members, audit, rejected = apply_changes(load_members(members_path), load_changes(changes_path), '2026-12-31')
        assert members[0]['status'] == 'regular'
        assert len(rejected) == 0
        assert len(audit) == 0


def test_unknown_member_rejected():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        changes_path = os.path.join(td, 'changes.csv')
        _write_csv(changes_path, [
            {'change_id': '1', 'date': '2026-06-15', 'member_id': 'M999', 'field': 'status', 'new_value': 'student'}
        ])
        members, audit, rejected = apply_changes(load_members(members_path), load_changes(changes_path), '2026-12-31')
        assert len(rejected) == 1
        assert rejected[0]['reason'] == 'unknown_member'


def test_unknown_field_rejected():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        changes_path = os.path.join(td, 'changes.csv')
        _write_csv(changes_path, [
            {'change_id': '1', 'date': '2026-06-15', 'member_id': 'M001', 'field': 'nonexistent', 'new_value': 'x'}
        ])
        members, audit, rejected = apply_changes(load_members(members_path), load_changes(changes_path), '2026-12-31')
        assert len(rejected) == 1
        assert rejected[0]['reason'] == 'unknown_field'


def test_left_change():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''}
        ])
        changes_path = os.path.join(td, 'changes.csv')
        _write_csv(changes_path, [
            {'change_id': '1', 'date': '2026-06-15', 'member_id': 'M001', 'field': 'left', 'new_value': '2026-06-15'}
        ])
        members, audit, rejected = apply_changes(load_members(members_path), load_changes(changes_path), '2026-12-31')
        assert members[0]['left'] == '2026-06-15'


def test_find_duplicates_same_email():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M002', 'first_name': 'Jane', 'last_name': 'Smith',
             'birth_date': '1991-02-02', 'street': 'Other St', 'zip': '5678',
             'city': 'City2', 'email': 'JOHN@EXAMPLE.COM', 'iban': 'CH456',
             'family_id': 'F002', 'status': 'regular', 'joined': '2021-01-01', 'left': ''}
        ])
        dups = find_duplicates(load_members(members_path))
        assert len(dups) == 1
        assert dups[0]['reason'] == 'email'


def test_find_duplicates_same_birth_name_similar():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M002', 'first_name': 'Jon', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Other St', 'zip': '5678',
             'city': 'City2', 'email': 'jane@example.com', 'iban': 'CH456',
             'family_id': 'F002', 'status': 'regular', 'joined': '2021-01-01', 'left': ''}
        ])
        dups = find_duplicates(load_members(members_path))
        assert len(dups) == 1
        assert dups[0]['reason'] == 'name_birth'


def test_find_duplicates_no_duplicates():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M002', 'first_name': 'Jane', 'last_name': 'Smith',
             'birth_date': '1991-02-02', 'street': 'Other St', 'zip': '5678',
             'city': 'City2', 'email': 'jane@example.com', 'iban': 'CH456',
             'family_id': 'F002', 'status': 'regular', 'joined': '2021-01-01', 'left': ''}
        ])
        dups = find_duplicates(load_members(members_path))
        assert len(dups) == 0


def test_find_duplicates_email_wins_over_name_birth():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M002', 'first_name': 'Jon', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Other St', 'zip': '5678',
             'city': 'City2', 'email': 'JOHN@example.com', 'iban': 'CH456',
             'family_id': 'F002', 'status': 'regular', 'joined': '2021-01-01', 'left': ''}
        ])
        dups = find_duplicates(load_members(members_path))
        assert len(dups) == 1
        assert dups[0]['reason'] == 'email'


def test_find_duplicates_member_id_order():
    with tempfile.TemporaryDirectory() as td:
        members_path = os.path.join(td, 'members.csv')
        _write_csv(members_path, [
            {'member_id': 'M002', 'first_name': 'John', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Main St', 'zip': '1234',
             'city': 'City', 'email': 'john@example.com', 'iban': 'CH123',
             'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M001', 'first_name': 'Jon', 'last_name': 'Doe',
             'birth_date': '1990-01-01', 'street': 'Other St', 'zip': '5678',
             'city': 'City2', 'email': 'jane@example.com', 'iban': 'CH456',
             'family_id': 'F002', 'status': 'regular', 'joined': '2021-01-01', 'left': ''}
        ])
        dups = find_duplicates(load_members(members_path))
        assert dups[0]['member_id_a'] == 'M001'
        assert dups[0]['member_id_b'] == 'M002'
