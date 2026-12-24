"""Tests for duplicate detection (T03)."""
from clubadmin.duplicates import (
    normalize_name,
    levenshtein_distance,
    detect_duplicates,
    write_duplicates,
)
from clubadmin.data_types import Member, DuplicateRecord
import os
import tempfile


def create_member(member_id, first_name, last_name, birth_date, email=""):
    """Helper to create a Member for testing."""
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date=birth_date,
        street="Test St",
        zip="4058",
        city="Basel",
        email=email,
        iban="",
        family_id="",
        status="regular",
        joined="2020-01-01",
        left="",
    )


def test_normalize_name_basic():
    assert normalize_name("John") == "john"
    assert normalize_name("john") == "john"


def test_normalize_name_umlauts():
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Björn") == "bjoern"
    assert normalize_name("Chloé") == "chloe"
    assert normalize_name("Jürg") == "juerg"


def test_normalize_name_special_chars():
    assert normalize_name("Anna Müller") == "anna mueller"
    assert normalize_name("  spaces  ") == "spaces"


def test_normalize_name_mixed():
    assert normalize_name("KATRIN MEYER") == "katrin meyer"


def test_levenshtein_distance_identical():
    assert levenshtein_distance("abc", "abc") == 0


def test_levenshtein_distance_one_char():
    assert levenshtein_distance("abc", "abd") == 1


def test_levenshtein_distance_two_chars():
    assert levenshtein_distance("abc", "ade") == 2


def test_levenshtein_distance_empty():
    assert levenshtein_distance("", "abc") == 3
    assert levenshtein_distance("", "") == 0


def test_levenshtein_distance_meyer_mayer():
    assert levenshtein_distance("meyer", "mayer") == 1


def test_detect_duplicates_email():
    members = [
        create_member("M0001", "John", "Doe", "1980-01-01", "john@example.com"),
        create_member("M0002", "Jane", "Doe", "1985-02-02", "john@example.com"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[0].reason == "email"


def test_detect_duplicates_email_case_insensitive():
    members = [
        create_member("M0001", "John", "Doe", "1980-01-01", "John@Example.com"),
        create_member("M0002", "Jane", "Doe", "1985-02-02", "john@example.com"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "email"


def test_detect_duplicates_empty_email_ignored():
    members = [
        create_member("M0001", "John", "Doe", "1980-01-01", ""),
        create_member("M0002", "Jane", "Doe", "1985-02-02", ""),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_detect_duplicates_name_birth():
    members = [
        create_member("M0001", "Katrin", "Meyer", "2019-06-09"),
        create_member("M0002", "Katrin", "Mayer", "2019-06-09"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[0].reason == "name_birth"


def test_detect_duplicates_name_birth_no_match():
    members = [
        create_member("M0001", "John", "Doe", "1980-01-01"),
        create_member("M0002", "Jane", "Smith", "1985-02-02"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_detect_duplicates_email_wins_over_name_birth():
    members = [
        create_member("M0001", "Katrin", "Meyer", "2019-06-09", "test@example.com"),
        create_member("M0002", "Katrin", "Mayer", "2019-06-09", "test@example.com"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "email"


def test_detect_duplicates_sorted_output():
    members = [
        create_member("M0003", "A", "B", "1980-01-01", "a@example.com"),
        create_member("M0001", "C", "D", "1980-01-01", "a@example.com"),
        create_member("M0002", "E", "F", "1980-01-01", "a@example.com"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 3
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[1].member_id_a == "M0001"
    assert result[1].member_id_b == "M0003"
    assert result[2].member_id_a == "M0002"
    assert result[2].member_id_b == "M0003"


def test_detect_duplicates_no_duplicates():
    members = [
        create_member("M0001", "John", "Doe", "1980-01-01", "john@example.com"),
        create_member("M0002", "Jane", "Smith", "1985-02-02", "jane@example.com"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_detect_duplicates_levenstein_threshold():
    members = [
        create_member("M0001", "Katrin", "Meyer", "2019-06-09"),
        create_member("M0002", "Katrin", "Mayer", "2019-06-09"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1


def test_detect_duplicates_levenstein_above_threshold():
    members = [
        create_member("M0001", "Katrin", "Meyer", "2019-06-09"),
        create_member("M0002", "Carol", "Smith", "2019-06-09"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_write_duplicates():
    with tempfile.TemporaryDirectory() as tmpdir:
        duplicates = [
            DuplicateRecord(member_id_a="M0001", member_id_b="M0002", reason="email"),
            DuplicateRecord(member_id_a="M0003", member_id_b="M0004", reason="name_birth"),
        ]
        write_duplicates(duplicates, tmpdir)
        output_path = os.path.join(tmpdir, "duplicates.csv")
        assert os.path.exists(output_path)
        with open(output_path, "r") as f:
            content = f.read()
        lines = content.strip().split("\n")
        assert len(lines) == 3  # header + 2 rows
        assert lines[0] == "member_id_a,member_id_b,reason"
        assert lines[1] == "M0001,M0002,email"
        assert lines[2] == "M0003,M0004,name_birth"


def run_test():
    """Run all T03 tests."""
    test_normalize_name_basic()
    test_normalize_name_umlauts()
    test_normalize_name_special_chars()
    test_normalize_name_mixed()
    test_levenshtein_distance_identical()
    test_levenshtein_distance_one_char()
    test_levenshtein_distance_two_chars()
    test_levenshtein_distance_empty()
    test_levenshtein_distance_meyer_mayer()
    test_detect_duplicates_email()
    test_detect_duplicates_email_case_insensitive()
    test_detect_duplicates_empty_email_ignored()
    test_detect_duplicates_name_birth()
    test_detect_duplicates_name_birth_no_match()
    test_detect_duplicates_email_wins_over_name_birth()
    test_detect_duplicates_sorted_output()
    test_detect_duplicates_no_duplicates()
    test_detect_duplicates_levenstein_threshold()
    test_detect_duplicates_levenstein_above_threshold()
    test_write_duplicates()
