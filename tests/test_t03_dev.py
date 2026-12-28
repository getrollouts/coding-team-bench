"""Development tests for T03: Duplicate detection (R-12).

These tests verify the implementation against the specification.
Derived from CLIENT_SPEC.md rules R-12 and F-02.
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_types import Member, DuplicatePair
from src.duplicates import detect_duplicates, normalize_name, levenshtein_distance


class TestNormalizeName:
    """Tests for normalize_name (R-11)."""

    def test_basic_lower(self):
        """Basic lowercase conversion."""
        assert normalize_name("Alice") == "alice"

    def test_umlauts(self):
        """German umlauts are expanded."""
        assert normalize_name("Müller") == "mueller"
        assert normalize_name("Schön") == "schon"  # ö->oe, then non-a-z removed
        assert normalize_name("Über") == "ueber"

    def test_esszett(self):
        """ß is replaced with ss."""
        assert normalize_name("Straße") == "strasse"

    def test_accents(self):
        """Accents are removed."""
        assert normalize_name("José") == "jose"
        assert normalize_name("café") == "cafe"

    def test_special_chars(self):
        """Special characters become spaces."""
        assert normalize_name("O'Connor") == "o connor"

    def test_collapse_spaces(self):
        """Multiple spaces are collapsed."""
        assert normalize_name("  Alice   Smith  ") == "alice smith"


class TestLevenshteinDistance:
    """Tests for levenshtein_distance."""

    def test_identical(self):
        assert levenshtein_distance("abc", "abc") == 0

    def test_one_substitution(self):
        assert levenshtein_distance("kitten", "sitten") == 1

    def test_one_insertion(self):
        assert levenshtein_distance("abc", "abcd") == 1

    def test_one_deletion(self):
        assert levenshtein_distance("abcd", "abc") == 1

    def test_kitten_sitting(self):
        assert levenshtein_distance("kitten", "sitting") == 3

    def test_empty_strings(self):
        assert levenshtein_distance("", "abc") == 3
        assert levenshtein_distance("abc", "") == 3
        assert levenshtein_distance("", "") == 0


class TestDetectDuplicates:
    """Tests for detect_duplicates (R-12)."""

    def test_email_duplicate(self):
        """Two members with same email (case-insensitive) are duplicates."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="alice@example.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Bob", last_name="Jones", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="ALICE@EXAMPLE.CH",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].member_id_a == "M0001"
        assert result[0].member_id_b == "M0002"
        assert result[0].reason == "email"

    def test_empty_email_not_considered(self):
        """Empty email should not trigger duplicate detection."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Bob", last_name="Jones", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_name_birth_duplicate(self):
        """Same birth date and similar normalized name (distance <= 2)."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Alice", last_name="Smit", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].reason == "name_birth"

    def test_different_birth_dates_not_duplicate(self):
        """Different birth dates should not match even with similar names."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Alice", last_name="Smit", birth_date="1980-01-02",
                   street="S2", zip="1000", city="C2", email="",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_name_distance_too_large(self):
        """Levenshtein distance > 2 should not match."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Bob", last_name="Jones", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_email_wins_over_name_birth(self):
        """When both email and name_birth apply, reason should be 'email'."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="alice@example.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Alice", last_name="Smit", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="ALICE@EXAMPLE.CH",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].reason == "email"

    def test_member_id_order(self):
        """member_id_a must be < member_id_b."""
        members = [
            Member(member_id="M0003", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="test@test.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0001", first_name="Bob", last_name="Jones", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="TEST@TEST.CH",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 1
        assert result[0].member_id_a == "M0001"
        assert result[0].member_id_b == "M0003"

    def test_no_duplicates(self):
        """No duplicates when no conditions match."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="alice@example.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Bob", last_name="Jones", birth_date="1985-05-05",
                   street="S2", zip="1000", city="C2", email="bob@example.ch",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_empty_members(self):
        """Empty member list should return empty duplicates."""
        result = detect_duplicates([])
        assert len(result) == 0

    def test_single_member(self):
        """Single member should return no duplicates."""
        members = [
            Member(member_id="M0001", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="alice@example.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
        ]
        result = detect_duplicates(members)
        assert len(result) == 0

    def test_sorted_output(self):
        """Duplicates should be sorted by member_id_a, member_id_b."""
        members = [
            Member(member_id="M0003", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="S1", zip="1000", city="C1", email="dup@test.ch",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0001", first_name="Bob", last_name="Jones", birth_date="1980-01-01",
                   street="S2", zip="1000", city="C2", email="DUP@TEST.CH",
                   iban="", family_id="", status="regular", joined="2021-01-01", left=""),
            Member(member_id="M0005", first_name="Carol", last_name="White", birth_date="1990-01-01",
                   street="S3", zip="1000", city="C3", email="dup@test.ch",
                   iban="", family_id="", status="regular", joined="2022-01-01", left=""),
        ]
        result = detect_duplicates(members)
        # All three have same email, so pairs are: (M0001, M0003), (M0001, M0005), (M0003, M0005)
        assert len(result) == 3
        assert result[0].member_id_a == "M0001"
        assert result[1].member_id_a == "M0001"
        assert result[2].member_id_a == "M0003"


class TestWriteDuplicates:
    """Tests for write_duplicates (F-02)."""

    def test_write_creates_file(self, tmp_path):
        """write_duplicates creates the file."""
        duplicates = [
            DuplicatePair(member_id_a="M0001", member_id_b="M0002", reason="email"),
        ]
        from src.duplicates import write_duplicates
        write_duplicates(duplicates, str(tmp_path))
        assert (tmp_path / "duplicates.csv").exists()

    def test_write_content(self, tmp_path):
        """write_duplicates writes correct content."""
        import csv
        duplicates = [
            DuplicatePair(member_id_a="M0001", member_id_b="M0002", reason="email"),
            DuplicatePair(member_id_a="M0003", member_id_b="M0004", reason="name_birth"),
        ]
        from src.duplicates import write_duplicates
        write_duplicates(duplicates, str(tmp_path))
        
        with open(tmp_path / "duplicates.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 2
        assert rows[0]["member_id_a"] == "M0001"
        assert rows[0]["reason"] == "email"
        assert rows[1]["reason"] == "name_birth"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
