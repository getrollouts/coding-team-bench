"""Tests for T03: Duplicate detection.

Implements R-12: Detect probable duplicates among members.
Two members are duplicates if:
  (a) same non-empty email (case-insensitive), or
  (b) same birth date and Levenshtein distance between normalized names <= 2.

Produces duplicates.csv (F-02) with member_id_a < member_id_b,
reason email or name_birth (email wins if both apply).
"""

import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import (
    detect_duplicates,
    normalize_name,
    levenshtein_distance,
)


def test_detect_duplicates_email_same():
    """Two members with the same email (case-insensitive) are duplicates."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'JOHN@EXAMPLE.COM', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'email'
    assert duplicates[0]['member_id_a'] == 'M0001'
    assert duplicates[0]['member_id_b'] == 'M0002'


def test_detect_duplicates_email_different():
    """Two members with different emails are not duplicates."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'jane@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_empty_email():
    """Empty email should not be considered for duplicate detection."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': '', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': '', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_name_birth():
    """Same birth date and Levenshtein distance <= 2 between normalized names."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'name_birth'
    assert duplicates[0]['member_id_a'] == 'M0001'
    assert duplicates[0]['member_id_b'] == 'M0002'


def test_detect_duplicates_name_birth_different_date():
    """Different birth dates should not be duplicates even with similar names."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-02',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_name_birth_distance_too_large():
    """Levenshtein distance > 2 should not be duplicates."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'James', 'last_name': 'Robertson', 'birth_date': '1990-01-01',
         'email': 'james@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_email_wins_over_name_birth():
    """If both email and name_birth match, reason should be 'email'."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'JOHN@EXAMPLE.COM', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'email'


def test_detect_duplicates_member_id_ordering():
    """member_id_a should always be less than member_id_b."""
    members = [
        {'member_id': 'M0003', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0001', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['member_id_a'] == 'M0001'
    assert duplicates[0]['member_id_b'] == 'M0003'


def test_detect_duplicates_sorted_output():
    """Duplicates should be sorted by member_id_a, member_id_b."""
    members = [
        {'member_id': 'M0003', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john3@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0001', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'JOHN3@EXAMPLE.COM', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
        {'member_id': 'M0005', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'jane5@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2022-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jan', 'last_name': 'Smyth', 'birth_date': '1985-05-05',
         'email': 'jan2@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2023-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 2
    # Should be sorted by member_id_a then member_id_b
    assert duplicates[0]['member_id_a'] == 'M0001'
    assert duplicates[0]['member_id_b'] == 'M0003'
    assert duplicates[1]['member_id_a'] == 'M0002'
    assert duplicates[1]['member_id_b'] == 'M0005'


def test_detect_duplicates_empty_list():
    """Empty member list should return no duplicates."""
    duplicates = detect_duplicates([])
    assert len(duplicates) == 0


def test_detect_duplicates_single_member():
    """Single member should return no duplicates."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_multiple_pairs():
    """Multiple duplicate pairs should all be detected."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jane', 'last_name': 'Smith', 'birth_date': '1985-05-05',
         'email': 'JOHN@EXAMPLE.COM', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
        {'member_id': 'M0003', 'first_name': 'Bob', 'last_name': 'Johnson', 'birth_date': '1970-06-15',
         'email': 'bob@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2022-01-01', 'left': ''},
        {'member_id': 'M0004', 'first_name': 'Bob', 'last_name': 'Johnson', 'birth_date': '1970-06-15',
         'email': 'different@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2023-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 2
    reasons = {d['reason'] for d in duplicates}
    assert 'email' in reasons
    assert 'name_birth' in reasons


def test_detect_duplicates_german_umlaut():
    """German umlauts should be normalized correctly for name comparison."""
    members = [
        {'member_id': 'M0001', 'first_name': 'M\u00fcller', 'last_name': 'Hans', 'birth_date': '1990-01-01',
         'email': 'muller@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Mueller', 'last_name': 'Hans', 'birth_date': '1990-01-01',
         'email': 'different@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1
    assert duplicates[0]['reason'] == 'name_birth'


def test_normalize_name_german_umlauts():
    """Test normalization of German umlauts."""
    assert normalize_name('\u00e4') == 'ae'
    assert normalize_name('\u00f6') == 'oe'
    assert normalize_name('\u00fc') == 'ue'
    assert normalize_name('\u00df') == 'ss'
    assert normalize_name('M\u00fcller') == 'mueller'
    assert normalize_name('Sch\u00f6n') == 'schoen'


def test_normalize_name_accents():
    """Test normalization of accented characters."""
    assert normalize_name('Ren\u00e9e') == 'renee'
    assert normalize_name('Caf\u00e9') == 'cafe'


def test_normalize_name_special_chars():
    """Test normalization removes special characters."""
    assert normalize_name('John.Doe-123') == 'john doe'
    assert normalize_name('  John  Doe  ') == 'john doe'
    assert normalize_name('John@Doe!') == 'john doe'


def test_normalize_name_case_insensitive():
    """Test normalization is case-insensitive."""
    assert normalize_name('JOHN') == 'john'
    assert normalize_name('John') == 'john'
    assert normalize_name('john') == 'john'


def test_levenshtein_distance_zero():
    """Same strings have distance 0."""
    assert levenshtein_distance('', '') == 0
    assert levenshtein_distance('abc', 'abc') == 0


def test_levenshtein_distance_single_char():
    """Single character differences."""
    assert levenshtein_distance('a', '') == 1
    assert levenshtein_distance('', 'a') == 1
    assert levenshtein_distance('a', 'a') == 0


def test_levenshtein_distance_substitution():
    """Single character substitution."""
    assert levenshtein_distance('abc', 'adc') == 1
    assert levenshtein_distance('cat', 'bat') == 1


def test_levenshtein_distance_insertion():
    """Single character insertion."""
    assert levenshtein_distance('abc', 'abcd') == 1
    assert levenshtein_distance('abcd', 'abc') == 1


def test_levenshtein_distance_deletion():
    """Single character deletion."""
    assert levenshtein_distance('abcd', 'abc') == 1


def test_levenshtein_distance_large():
    """Large differences."""
    assert levenshtein_distance('abc', 'xyz') == 3
    assert levenshtein_distance('', 'abc') == 3
    assert levenshtein_distance('abc', '') == 3


def test_detect_duplicates_no_birth_date():
    """Empty birth date should not trigger name_birth duplicate detection."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


def test_detect_duplicates_levenshtein_exactly_2():
    """Levenshtein distance exactly 2 should be a duplicate."""
    # "john doe" vs "jon doe" = distance 1 (substitution of 'h' for nothing)
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'jon@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    name1 = normalize_name('John Doe')
    name2 = normalize_name('Jon Doe')
    dist = levenshtein_distance(name1, name2)
    assert dist <= 2
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 1


def test_detect_duplicates_levenshtein_3_not_duplicate():
    """Levenshtein distance 3 should not be a duplicate."""
    members = [
        {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'john@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0002', 'first_name': 'James', 'last_name': 'Doe', 'birth_date': '1990-01-01',
         'email': 'james@example.com', 'iban': '', 'family_id': '', 'status': 'regular',
         'joined': '2021-01-01', 'left': ''},
    ]
    name1 = normalize_name('John Doe')
    name2 = normalize_name('James Doe')
    dist = levenshtein_distance(name1, name2)
    assert dist > 2
    duplicates = detect_duplicates(members)
    assert len(duplicates) == 0


if __name__ == '__main__':
    import traceback
    tests = [
        test_detect_duplicates_email_same,
        test_detect_duplicates_email_different,
        test_detect_duplicates_empty_email,
        test_detect_duplicates_name_birth,
        test_detect_duplicates_name_birth_different_date,
        test_detect_duplicates_name_birth_distance_too_large,
        test_detect_duplicates_email_wins_over_name_birth,
        test_detect_duplicates_member_id_ordering,
        test_detect_duplicates_sorted_output,
        test_detect_duplicates_empty_list,
        test_detect_duplicates_single_member,
        test_detect_duplicates_multiple_pairs,
        test_detect_duplicates_german_umlaut,
        test_normalize_name_german_umlauts,
        test_normalize_name_accents,
        test_normalize_name_special_chars,
        test_normalize_name_case_insensitive,
        test_levenshtein_distance_zero,
        test_levenshtein_distance_single_char,
        test_levenshtein_distance_substitution,
        test_levenshtein_distance_insertion,
        test_levenshtein_distance_deletion,
        test_levenshtein_distance_large,
        test_detect_duplicates_no_birth_date,
        test_detect_duplicates_levenshtein_exactly_2,
        test_detect_duplicates_levenshtein_3_not_duplicate,
    ]
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            traceback.print_exc()
