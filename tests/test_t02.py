"""Tests for T02: Member changes and current member list."""

import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import (
    apply_member_changes,
    detect_duplicates,
    normalize_name,
    levenshtein_distance,
    get_fee_class,
)


def test_apply_member_changes_basic():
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
    assert len(members) == 1
    assert members[0]['city'] == 'New City'
    assert len(rejected) == 0
    assert len(audit) == 1
    assert audit[0]['field'] == 'city'
    assert audit[0]['old_value'] == 'City'
    assert audit[0]['new_value'] == 'New City'


def test_apply_member_changes_unknown_member():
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
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_member'
    assert len(audit) == 0


def test_apply_member_changes_unknown_field():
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
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_field'
    assert len(audit) == 0


def test_apply_member_changes_future_date():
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
    assert members[0]['city'] == 'City'
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_member_changes_sorting():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C002', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City2'},
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'City1'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert members[0]['city'] == 'City2'
    assert audit[0]['change_id'] == 'C001'
    assert audit[1]['change_id'] == 'C002'


def test_apply_member_changes_empty_value():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': 'CH123', 'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'iban', 'new_value': ''},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert members[0]['iban'] == ''


def test_apply_member_changes_status():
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
    assert members[0]['status'] == 'student'


def test_apply_member_changes_left():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'left', 'new_value': '2026-06-30'},
    ]
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert members[0]['left'] == '2026-06-30'


def test_apply_member_changes_no_changes():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    changes = []
    today = '2026-12-15'
    members, rejected, audit = apply_member_changes(members, changes, today)
    assert len(members) == 1
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_member_changes_original_unchanged():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'street': 'Main St', 'zip': '12345', 'city': 'City', 'email': 'john@example.com',
         'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ]
    original_city = members[0]['city']
    changes = [
        {'change_id': 'C001', 'date': '2026-01-01', 'member_id': 'M0001', 'field': 'city', 'new_value': 'New City'},
    ]
    today = '2026-12-15'
    apply_member_changes(members, changes, today)
    assert members[0]['city'] == original_city


def test_normalize_name_basic():
    assert normalize_name('John') == 'john'
    assert normalize_name('JOHN') == 'john'
    assert normalize_name('john doe') == 'john doe'


def test_normalize_name_german():
    # Mueller without umlaut and Muller with umlaut should both normalize to mueller
    assert normalize_name("Mueller") == "mueller"
    assert normalize_name("M\u00fcller") == "mueller"

def test_normalize_name_german_OLD():
    assert normalize_name('Mueller') == 'mueller'
    assert normalize_name('Schmid') == 'schmid'
    assert normalize_name('Bosch') == 'bosch'


def test_normalize_name_accents():
    assert normalize_name('Chloe') == 'chloe'
    assert normalize_name('Renée') == 'renee'


def test_normalize_name_special_chars():
    assert normalize_name('John.Doe-123') == 'john doe'
    assert normalize_name('  John  Doe  ') == 'john doe'


def test_levenshtein_distance_basic():
    assert levenshtein_distance('', '') == 0
    assert levenshtein_distance('a', '') == 1
    assert levenshtein_distance('', 'a') == 1
    assert levenshtein_distance('a', 'a') == 0
    assert levenshtein_distance('abc', 'abc') == 0
    assert levenshtein_distance('abc', 'adc') == 1
    assert levenshtein_distance('abc', 'abcd') == 1
    assert levenshtein_distance('abc', 'xyz') == 3


def test_detect_duplicates_email():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'JOHN@EXAMPLE.COM', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'email'
    assert duplicates[0]['member_id_a'] == 'M0001'
    assert duplicates[0]['member_id_b'] == 'M0002'


def test_detect_duplicates_name_birth():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'name_birth'


def test_detect_duplicates_no_duplicates():
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'jane@example.com', 'iban': '', 'family_id': '', 'status': 'regular', 'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_get_fee_class_honorary():
    assert get_fee_class('honorary', '1990-01-01', '2026-01-01') == 'honorary'


def test_get_fee_class_youth():
    assert get_fee_class('regular', '2010-01-01', '2026-01-01') == 'youth'
    assert get_fee_class('regular', '2008-12-31', '2026-12-30') == 'youth'
    assert get_fee_class('regular', '2008-12-31', '2026-12-31') == 'adult'


def test_get_fee_class_student():
    assert get_fee_class('student', '1990-01-01', '2026-01-01') == 'student'


def test_get_fee_class_pensioner_status():
    assert get_fee_class('pensioner', '1990-01-01', '2026-01-01') == 'pensioner'


def test_get_fee_class_pensioner_age():
    assert get_fee_class('regular', '1960-01-01', '2026-01-01') == 'pensioner'


def test_get_fee_class_adult():
    assert get_fee_class('regular', '1990-01-01', '2026-01-01') == 'adult'


if __name__ == '__main__':
    import traceback
    tests = [
        test_apply_member_changes_basic,
        test_apply_member_changes_unknown_member,
        test_apply_member_changes_unknown_field,
        test_apply_member_changes_future_date,
        test_apply_member_changes_sorting,
        test_apply_member_changes_empty_value,
        test_apply_member_changes_status,
        test_apply_member_changes_left,
        test_apply_member_changes_no_changes,
        test_apply_member_changes_original_unchanged,
        test_normalize_name_basic,
        test_normalize_name_german,
        test_normalize_name_accents,
        test_normalize_name_special_chars,
        test_levenshtein_distance_basic,
        test_detect_duplicates_email,
        test_detect_duplicates_name_birth,
        test_detect_duplicates_no_duplicates,
        test_get_fee_class_honorary,
        test_get_fee_class_youth,
        test_get_fee_class_student,
        test_get_fee_class_pensioner_status,
        test_get_fee_class_pensioner_age,
        test_get_fee_class_adult,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f'PASS {test.__name__}')
            passed += 1
        except Exception as e:
            print(f'FAIL {test.__name__}: {e}')
            traceback.print_exc()
            failed += 1
    print(f'RESULT passed={passed} failed={failed}')
    sys.exit(1 if failed > 0 else 0)
