#!/usr/bin/env python3
"""Tests for T04: Detect duplicate members (R-12) and produce duplicates.csv (F-02).

Implements R-11, R-12.
"""
import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import detect_duplicates
from clubadmin.data_types import normalize_text, levenshtein_distance


class TestDetectDuplicates(unittest.TestCase):
    """Tests for detect_duplicates function."""

    def test_email_duplicates(self):
        """Two members with same email (case-insensitive) are duplicates."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': 'ALICE@EXAMPLE.CH',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['member_id_a'], 'M0001')
        self.assertEqual(duplicates[0]['member_id_b'], 'M0002')
        self.assertEqual(duplicates[0]['reason'], 'email')

    def test_email_duplicates_order(self):
        """member_id_a < member_id_b."""
        members = [
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': 'alice@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'Alice@Example.Ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['member_id_a'], 'M0001')
        self.assertEqual(duplicates[0]['member_id_b'], 'M0002')

    def test_empty_email_not_matched(self):
        """Empty emails are not matched."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': '',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': '',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 0)

    def test_name_birth_duplicates(self):
        """Same birth date and Levenshtein distance <= 2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'john@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'jon@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['member_id_a'], 'M0001')
        self.assertEqual(duplicates[0]['member_id_b'], 'M0002')
        self.assertEqual(duplicates[0]['reason'], 'name_birth')

    def test_name_birth_no_match_distance_too_large(self):
        """Same birth date but Levenshtein distance > 2."""
        members = [
            {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'john@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Robert', 'last_name': 'Johnson',
             'birth_date': '1990-01-01', 'email': 'robert@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 0)

    def test_different_birth_dates_no_match(self):
        """Different birth dates - no name_birth match."""
        members = [
            {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'john@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Smith',
             'birth_date': '1990-01-02', 'email': 'jon@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 0)

    def test_email_wins_over_name_birth(self):
        """If both email and name_birth match, reason is 'email'."""
        members = [
            {'member_id': 'M0001', 'first_name': 'John', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'john@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'JOHN@EXAMPLE.CH',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['reason'], 'email')

    def test_no_duplicates(self):
        """No duplicates found."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': 'bob@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 0)

    def test_multiple_duplicates(self):
        """Multiple duplicate pairs."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': 'ALICE@EXAMPLE.CH',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'email': 'carol@example.ch',
             'street': 'Main 3', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2022-09-01', 'left': ''},
            {'member_id': 'M0004', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'email': 'carol2@example.ch',
             'street': 'Main 4', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2023-01-01', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 2)
        # Check sorting
        self.assertLess(duplicates[0]['member_id_a'], duplicates[0]['member_id_b'])
        self.assertLess(duplicates[1]['member_id_a'], duplicates[1]['member_id_b'])
        # Verify sorted order
        self.assertLessEqual(duplicates[0]['member_id_a'], duplicates[1]['member_id_a'])

    def test_three_members_same_email(self):
        """Three members with same email should produce 3 pairs."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Bob', 'last_name': 'Jones',
             'birth_date': '1985-06-15', 'email': 'Alice@Example.Ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
            {'member_id': 'M0003', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'email': 'ALICE@EXAMPLE.CH',
             'street': 'Main 3', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2022-09-01', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 3)
        # All should have reason 'email'
        for d in duplicates:
            self.assertEqual(d['reason'], 'email')

    def test_umlaut_normalization(self):
        """Test that umlauts are properly normalized for Levenshtein."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Müller', 'last_name': 'Schmid',
             'birth_date': '1990-01-01', 'email': 'muller@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Mueller', 'last_name': 'Schmid',
             'birth_date': '1990-01-01', 'email': 'mueller@example.ch',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['reason'], 'name_birth')

    def test_single_member(self):
        """Single member - no duplicates."""
        members = [
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        self.assertEqual(len(duplicates), 0)

    def test_empty_list(self):
        """Empty list - no duplicates."""
        duplicates = detect_duplicates([])
        self.assertEqual(len(duplicates), 0)

    def test_sorting_output(self):
        """Output is sorted by member_id_a then member_id_b."""
        members = [
            {'member_id': 'M0003', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'email': 'carol@example.ch',
             'street': 'Main 3', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2022-09-01', 'left': ''},
            {'member_id': 'M0004', 'first_name': 'Carol', 'last_name': 'White',
             'birth_date': '1970-12-25', 'email': 'CAROL@EXAMPLE.CH',
             'street': 'Main 4', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2023-01-01', 'left': ''},
            {'member_id': 'M0001', 'first_name': 'Alice', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'alice@example.ch',
             'street': 'Main 1', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2020-01-01', 'left': ''},
            {'member_id': 'M0002', 'first_name': 'Jon', 'last_name': 'Smith',
             'birth_date': '1990-01-01', 'email': 'ALICE@EXAMPLE.CH',
             'street': 'Main 2', 'zip': '1234', 'city': 'City',
             'iban': '', 'family_id': '', 'status': 'regular',
             'joined': '2021-03-15', 'left': ''},
        ]
        duplicates = detect_duplicates(members)
        # Should be sorted by member_id_a
        self.assertEqual(len(duplicates), 2)
        self.assertEqual(duplicates[0]['member_id_a'], 'M0001')
        self.assertEqual(duplicates[1]['member_id_a'], 'M0003')

    def test_normalized_name_comparison(self):
        """Test that normalization works correctly for comparison."""
        # "müller" -> "mueller", "mueller" -> "mueller" => distance 0
        norm_muller = normalize_text("Müller")
        norm_mueller = normalize_text("Mueller")
        self.assertEqual(norm_muller, norm_mueller)
        # Test with full name
        norm_name1 = normalize_text("Müller Schmid")
        norm_name2 = normalize_text("Mueller Schmid")
        dist = levenshtein_distance(norm_name1, norm_name2)
        self.assertEqual(dist, 0)

    def test_esszet_normalization(self):
        """Test that ß is normalized to ss."""
        # "Straße" -> "strasse"
        norm = normalize_text("Straße")
        self.assertEqual(norm, 'strasse')

    def test_accents_removed(self):
        """Test that accents are removed."""
        norm = normalize_text("Café")
        self.assertEqual(norm, 'cafe')

    def test_non_alpha_replaced_by_space(self):
        """Test that non a-z characters are replaced by space."""
        norm = normalize_text("John-Doe!")
        self.assertEqual(norm, 'john doe')


if __name__ == '__main__':
    unittest.main()
