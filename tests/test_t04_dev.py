"""Developer tests for T04: Duplicate detection (R-11, R-12)."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.duplicates import find_duplicates, normalize_name, levenshtein_distance


def test_normalize_name_basic():
    """Test basic name normalization (R-11)."""
    assert normalize_name("Hans Muster") == "hans muster"
    assert normalize_name("chloe boesch") == "chloe boesch"


def test_normalize_name_german_chars():
    """Test German special characters (R-11)."""
    assert normalize_name("Jürg") == "juerg"
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Björn") == "bjoern"
    assert normalize_name("Bühler") == "buehler"
    assert normalize_name("Kälin") == "kaelin"


def test_normalize_name_accents():
    """Test accent removal (R-11)."""
    assert normalize_name("Chloé") == "chloe"


def test_normalize_name_uppercase():
    """Test lowercase conversion (R-11)."""
    assert normalize_name("HANS") == "hans"


def test_normalize_name_spaces():
    """Test space collapsing (R-11)."""
    assert normalize_name("  Hans   Muster  ") == "hans muster"


def test_normalize_name_special_chars():
    """Test non-alpha replacement (R-11)."""
    # Müller-Bösch: ü->ue, ö->oe, - becomes space
    assert normalize_name("Müller-Bösch") == "mueller boesch"


def test_levenshtein_distance():
    """Test Levenshtein distance calculation."""
    assert levenshtein_distance("abc", "abc") == 0
    assert levenshtein_distance("abc", "abd") == 1
    assert levenshtein_distance("abc", "abcd") == 1
    assert levenshtein_distance("", "abc") == 3


def test_duplicate_same_email():
    """Test duplicate detection by email (R-12a)."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "Peter", "last_name": "Schmidt", "birth_date": "1992-05-05", "email": "HANS@EXAMPLE.CH", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "email"


def test_duplicate_same_birth_date_and_name():
    """Test duplicate detection by birth date and name (R-12b)."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "Hans", "last_name": "Muste", "birth_date": "1990-01-01", "email": "peter@example.ch", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "name_birth"


def test_duplicate_email_wins_over_name_birth():
    """Test that email wins if both conditions apply (R-12)."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "Hans", "last_name": "Muste", "birth_date": "1990-01-01", "email": "HANS@EXAMPLE.CH", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "email"


def test_no_duplicates():
    """Test no duplicates found."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "Peter", "last_name": "Schmidt", "birth_date": "1992-05-05", "email": "peter@example.ch", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert result == []


def test_empty_email_ignored():
    """Test that empty emails are ignored (R-12a requires not empty)."""
    members = [
        {"member_id": "M0001", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "Peter", "last_name": "Schmidt", "birth_date": "1990-01-01", "email": "", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    # No email duplicates since both are empty
    assert all(r["reason"] != "email" for r in result)


def test_member_id_order():
    """Test that member_id_a < member_id_b."""
    members = [
        {"member_id": "M0002", "first_name": "Hans", "last_name": "Muster", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0001", "first_name": "Peter", "last_name": "Schmidt", "birth_date": "1990-01-01", "email": "hans@example.ch", "family_id": "", "status": "regular", "joined": "2021-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"


def test_sorting():
    """Test that results are sorted by member_id_a, member_id_b."""
    # Members with different emails and different birth dates - no name_birth matches
    members = [
        {"member_id": "M0003", "first_name": "A", "last_name": "A", "birth_date": "1990-01-01", "email": "a3@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0004", "first_name": "B", "last_name": "B", "birth_date": "1990-01-01", "email": "a3@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0001", "first_name": "C", "last_name": "C", "birth_date": "1991-01-01", "email": "c1@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
        {"member_id": "M0002", "first_name": "D", "last_name": "D", "birth_date": "1991-01-01", "email": "c1@example.ch", "family_id": "", "status": "regular", "joined": "2020-01-01", "left": "", "street": "", "zip": "", "city": "", "iban": ""},
    ]
    result = find_duplicates(members)
    assert len(result) == 2
    # M0001-M0002 should come first (email duplicate)
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "email"
    # M0003-M0004 should come second (email duplicate)
    assert result[1]["member_id_a"] == "M0003"
    assert result[1]["member_id_b"] == "M0004"
    assert result[1]["reason"] == "email"


def test_empty_members():
    """Test with empty member list."""
    result = find_duplicates([])
    assert result == []


if __name__ == "__main__":
    import traceback
    tests = [
        test_normalize_name_basic,
        test_normalize_name_german_chars,
        test_normalize_name_accents,
        test_normalize_name_uppercase,
        test_normalize_name_spaces,
        test_normalize_name_special_chars,
        test_levenshtein_distance,
        test_duplicate_same_email,
        test_duplicate_same_birth_date_and_name,
        test_duplicate_email_wins_over_name_birth,
        test_no_duplicates,
        test_empty_email_ignored,
        test_member_id_order,
        test_sorting,
        test_empty_members,
    ]
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
        except Exception as e:
            print(f"FAIL: {test.__name__}: {e}")
            traceback.print_exc()
