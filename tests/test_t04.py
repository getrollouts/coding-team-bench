"""Tests for ticket T04: Duplicate detection (R-11, R-12) and produce duplicates.csv (F-02)."""
import pytest
import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.data_types import Member, Duplicate
from club_admin.members import detect_duplicates, levenshtein_distance
from club_admin.config import normalize_name


class TestNormalizeName:
    """Tests for R-11 name normalization."""

    def test_basic_normalization(self):
        """Test basic lowercase and space handling."""
        assert normalize_name("John Doe") == "john doe"

    def test_umlauts(self):
        """Test umlaut conversion: ae/oe/ue/ss."""
        assert normalize_name("Mueller") == "muller"
        assert normalize_name("Boesch") == "boesch"
        assert normalize_name("Juerg") == "juerg"
        assert normalize_name("Strasse") == "strasse"

    def test_umlauts_in_name(self):
        """Test umlauts in first and last name."""
        assert normalize_name("Chloe Mueller") == "chloe muller"
        assert normalize_name("Bjorn Meyer") == "bjorn meyer"

    def test_accents_removed(self):
        """Test accent removal."""
        assert normalize_name("Chloe") == "chloe"
        assert normalize_name("Jose") == "jose"

    def test_special_chars_replaced_by_spaces(self):
        """Test that non a-z characters are replaced by spaces."""
        assert normalize_name("John O Brien") == "john o brien"
        assert normalize_name("John O Brien") == "john o brien"

    def test_spaces_collapsed(self):
        """Test that spaces are collapsed."""
        assert normalize_name("John   Doe") == "john doe"
        assert normalize_name("  John  Doe  ") == "john doe"

    def test_empty_string(self):
        """Test empty string."""
        assert normalize_name("") == ""

    def test_already_normalized(self):
        """Test already normalized string."""
        assert normalize_name("john doe") == "john doe"


class TestLevenshteinDistance:
    """Tests for the Levenshtein distance function."""

    def test_identical_strings(self):
        """Identical strings have distance 0."""
        assert levenshtein_distance("abc", "abc") == 0

    def test_completely_different(self):
        """Completely different strings."""
        assert levenshtein_distance("abc", "xyz") == 3

    def test_empty_string(self):
        """Distance to empty string is length of other string."""
        assert levenshtein_distance("", "abc") == 3
        assert levenshtein_distance("abc", "") == 3

    def test_single_edit(self):
        """Single character edit."""
        assert levenshtein_distance("cat", "bat") == 1
        assert levenshtein_distance("cat", "car") == 1

    def test_two_edits(self):
        """Two character edits."""
        assert levenshtein_distance("cat", "dog") == 3


class TestDetectDuplicatesEmail:
    """Tests for email-based duplicate detection (R-12a)."""

    def test_same_email_case_insensitive(self):
        """Test that emails are compared case-insensitively."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='John@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].member_id_a == 'M0001'
        assert result[0].member_id_b == 'M0002'
        assert result[0].reason == 'email'

    def test_empty_email_not_duplicate(self):
        """Test that empty emails don't match."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_one_empty_email_not_duplicate(self):
        """Test that one empty email means no match."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_multiple_email_duplicates(self):
        """Test multiple members with the same email."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='JOHN@EXAMPLE.COM', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            ),
            Member(
                member_id='M0003', first_name='Bob', last_name='Jones',
                birth_date='1985-08-20', street='Third Ave', zip='11111',
                city='Third City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2015-03-15', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 3
        reasons = {d.reason for d in result}
        assert reasons == {'email'}


class TestDetectDuplicatesNameBirth:
    """Tests for name+birth date duplicate detection (R-12b)."""

    def test_same_birth_same_name(self):
        """Test that same birth date and same name are duplicates."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john1@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Other St', zip='67890',
                city='Other City', email='john2@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].reason == 'name_birth'

    def test_same_birth_similar_name(self):
        """Test that same birth date and similar name (distance <= 2) are duplicates."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john1@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jon', last_name='Doe',
                birth_date='1990-01-01', street='Other St', zip='67890',
                city='Other City', email='john2@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].reason == 'name_birth'

    def test_same_birth_different_name(self):
        """Test that same birth date but different name are not duplicates."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john1@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1990-01-01', street='Other St', zip='67890',
                city='Other City', email='john2@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_different_birth_same_name(self):
        """Test that different birth dates are not duplicates even with same name."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john1@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='John', last_name='Doe',
                birth_date='1991-01-01', street='Other St', zip='67890',
                city='Other City', email='john2@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 0


class TestDetectDuplicatesEmailWins:
    """Tests that email reason wins when both conditions apply."""

    def test_email_wins_over_name_birth(self):
        """Test that email reason is used when both email and name+birth match."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Other St', zip='67890',
                city='Other City', email='JOHN@EXAMPLE.COM', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].reason == 'email'


class TestDuplicatesSorting:
    """Tests for proper sorting of duplicates output."""

    def test_sorted_by_member_id_a_then_b(self):
        """Test that duplicates are sorted by member_id_a, then member_id_b."""
        members = [
            Member(
                member_id='M0003', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0001', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Bob', last_name='Jones',
                birth_date='1985-08-20', street='Third Ave', zip='11111',
                city='Third City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2015-03-15', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].member_id_a == 'M0001'
        assert result[0].member_id_b == 'M0003'

    def test_member_id_ordering(self):
        """Test that member_id_a < member_id_b."""
        members = [
            Member(
                member_id='M0002', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0001', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].member_id_a == 'M0001'
        assert result[0].member_id_b == 'M0002'


class TestDuplicatesEmptyCases:
    """Tests for edge cases with empty inputs."""

    def test_empty_members_list(self):
        """Test with empty members list."""
        result = detect_duplicates([])
        assert result == []

    def test_single_member(self):
        """Test with a single member."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            )
        ]
        result = detect_duplicates(members)
        assert result == []


class TestDuplicatesIntegration:
    """Integration tests for duplicates.csv output."""

    def test_duplicates_csv_output(self):
        """Test that duplicates are written correctly to CSV."""
        from club_admin.main import _write_duplicates

        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='john@example.com', iban='',
                family_id='', status='regular', joined='2021-06-01', left=''
            )
        ]
        duplicates = detect_duplicates(members)

        with tempfile.TemporaryDirectory() as tmpdir:
            _write_duplicates(tmpdir, duplicates)
            output_file = os.path.join(tmpdir, 'duplicates.csv')
            with open(output_file, 'r') as f:
                reader = csv.reader(f)
                header = next(reader)
                rows = list(reader)

            assert header == ['member_id_a', 'member_id_b', 'reason']
            assert len(rows) == 1
            assert rows[0] == ['M0001', 'M0002', 'email']

    def test_duplicates_csv_empty(self):
        """Test writing empty duplicates list."""
        from club_admin.main import _write_duplicates

        with tempfile.TemporaryDirectory() as tmpdir:
            _write_duplicates(tmpdir, [])
            output_file = os.path.join(tmpdir, 'duplicates.csv')
            with open(output_file, 'r') as f:
                content = f.read()

            lines = content.strip().split('\n')
            assert len(lines) == 1
            assert lines[0] == 'member_id_a,member_id_b,reason'

    def test_duplicates_csv_none(self):
        """Test writing None duplicates."""
        from club_admin.main import _write_duplicates

        with tempfile.TemporaryDirectory() as tmpdir:
            _write_duplicates(tmpdir, None)
            output_file = os.path.join(tmpdir, 'duplicates.csv')
            with open(output_file, 'r') as f:
                content = f.read()

            lines = content.strip().split('\n')
            assert len(lines) == 1
            assert lines[0] == 'member_id_a,member_id_b,reason'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
