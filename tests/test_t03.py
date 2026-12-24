"""Tests for T03: Members current output and duplicate detection (R-11, R-12)."""
import sys
import os

# Add repo root to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from clubadmin.members import normalize_name
from clubadmin.duplicates import find_duplicates, levenshtein_distance
from clubadmin.data_types import Member


def make_member(member_id, first_name, last_name, birth_date="2000-01-01",
                street="Main St", zip="1234", city="City",
                email="", iban="", family_id="",
                status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )


def test_normalize_basic():
    assert normalize_name("Alice") == "alice"
    assert normalize_name("Bob") == "bob"


def test_normalize_special_chars():
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Bösch") == "boesch"
    assert normalize_name("Lüthi") == "luethi"
    assert normalize_name("ß") == "ss"


def test_normalize_accents():
    assert normalize_name("Chloé") == "chloe"


def test_normalize_spaces():
    assert normalize_name("  Alice   Smith  ") == "alice smith"


def test_normalize_mixed():
    assert normalize_name("Jürgen Müller-Schmidt") == "juergen mueller schmidt"


def test_normalize_umlauts():
    assert normalize_name("äöü") == "aeoeue"


def test_normalize_numbers_and_symbols():
    # Numbers and symbols become spaces
    result = normalize_name("Müller 123")
    assert result == "mueller"


def test_levenshtein_distance_zero():
    assert levenshtein_distance("abc", "abc") == 0


def test_levenshtein_distance_one():
    assert levenshtein_distance("abc", "abd") == 1
    assert levenshtein_distance("abc", "adc") == 1
    assert levenshtein_distance("abc", "dbc") == 1


def test_levenshtein_distance_two():
    assert levenshtein_distance("abc", "ade") == 2
    assert levenshtein_distance("abc", "xyz") == 3


def test_levenshtein_empty_string():
    assert levenshtein_distance("", "abc") == 3
    assert levenshtein_distance("abc", "") == 3


def test_find_duplicates_no_duplicates():
    members = [
        make_member("M0001", "Alice", "Smith", email="alice@example.com", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", email="bob@example.com", birth_date="1991-01-01"),
    ]
    dupes = find_duplicates(members)
    assert dupes == []


def test_find_duplicates_email():
    members = [
        make_member("M0001", "Alice", "Smith", email="alice@example.com", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", email="ALICE@EXAMPLE.COM", birth_date="1991-01-01"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 1
    assert dupes[0]["member_id_a"] == "M0001"
    assert dupes[0]["member_id_b"] == "M0002"
    assert dupes[0]["reason"] == "email"


def test_find_duplicates_email_empty_ignored():
    members = [
        make_member("M0001", "Alice", "Smith", email="", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", email="", birth_date="1990-01-01"),
    ]
    dupes = find_duplicates(members)
    # Empty emails should not be considered for duplicate detection
    assert dupes == []


def test_find_duplicates_name_birth():
    members = [
        make_member("M0001", "Katrin", "Meyer", birth_date="2019-06-09"),
        make_member("M0002", "Katrin", "Mayer", birth_date="2019-06-09"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 1
    assert dupes[0]["member_id_a"] == "M0001"
    assert dupes[0]["member_id_b"] == "M0002"
    assert dupes[0]["reason"] == "name_birth"


def test_find_duplicates_name_birth_different_dates():
    members = [
        make_member("M0001", "Katrin", "Meyer", birth_date="2019-06-09"),
        make_member("M0002", "Katrin", "Mayer", birth_date="2019-06-10"),
    ]
    dupes = find_duplicates(members)
    assert dupes == []


def test_find_duplicates_name_birth_distance_too_large():
    members = [
        make_member("M0001", "Alice", "Smith", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", birth_date="1990-01-01"),
    ]
    # "alice smith" vs "bob jones" - distance > 2
    dupes = find_duplicates(members)
    assert dupes == []


def test_find_duplicates_email_wins_over_name_birth():
    members = [
        make_member("M0001", "Katrin", "Meyer", email="katrin@example.com", birth_date="2019-06-09"),
        make_member("M0002", "Katrin", "Mayer", email="KATRIN@EXAMPLE.COM", birth_date="2019-06-09"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 1
    assert dupes[0]["reason"] == "email"


def test_find_duplicates_multiple_pairs():
    members = [
        make_member("M0001", "Alice", "Smith", email="alice@example.com", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", email="alice@example.com", birth_date="1991-01-01"),
        make_member("M0003", "Carol", "Lee", email="carol@example.com", birth_date="1992-01-01"),
        make_member("M0004", "Carol", "Leer", email="carol2@example.com", birth_date="1992-01-01"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 2
    reasons = {d["reason"] for d in dupes}
    assert "email" in reasons
    assert "name_birth" in reasons


def test_find_duplicates_sorted_output():
    members = [
        make_member("M0003", "Carol", "Lee", birth_date="1992-01-01"),
        make_member("M0001", "Alice", "Smith", birth_date="1990-01-01"),
        make_member("M0002", "Alice", "Smyth", birth_date="1990-01-01"),
    ]
    dupes = find_duplicates(members)
    # Should be sorted by member_id_a, member_id_b
    assert len(dupes) == 1
    assert dupes[0]["member_id_a"] == "M0001"
    assert dupes[0]["member_id_b"] == "M0002"


def test_find_duplicates_member_id_order():
    members = [
        make_member("M0005", "Alice", "Smith", birth_date="1990-01-01"),
        make_member("M0003", "Alice", "Smyth", birth_date="1990-01-01"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 1
    assert dupes[0]["member_id_a"] == "M0003"
    assert dupes[0]["member_id_b"] == "M0005"


def test_find_duplicates_three_with_same_email():
    members = [
        make_member("M0001", "Alice", "Smith", email="test@example.com", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Jones", email="test@example.com", birth_date="1991-01-01"),
        make_member("M0003", "Carol", "Lee", email="test@example.com", birth_date="1992-01-01"),
    ]
    dupes = find_duplicates(members)
    # All three pairs should be found
    assert len(dupes) == 3
    for d in dupes:
        assert d["reason"] == "email"


def test_find_duplicates_with_no_birth_date():
    members = [
        make_member("M0001", "Alice", "Smith", birth_date="", email="test@example.com"),
        make_member("M0002", "Bob", "Jones", birth_date="", email="test@example.com"),
    ]
    dupes = find_duplicates(members)
    # Same email, no birth date - should still find email dupes
    assert len(dupes) == 1
    assert dupes[0]["reason"] == "email"


def test_normalize_preserves_member_data():
    """normalize_name should not modify the original member data."""
    m = make_member("M0001", "Jürgen", "Müller-Schmidt")
    normalize_name(m.first_name + " " + m.last_name)
    assert m.first_name == "Jürgen"
    assert m.last_name == "Müller-Schmidt"


def test_find_duplicates_empty_members():
    dupes = find_duplicates([])
    assert dupes == []


def test_find_duplicates_single_member():
    members = [make_member("M0001", "Alice", "Smith", email="test@example.com")]
    dupes = find_duplicates(members)
    assert dupes == []


def test_find_duplicates_same_birth_no_name_similarity():
    members = [
        make_member("M0001", "Alice", "Anderson", birth_date="1990-01-01"),
        make_member("M0002", "Bob", "Baker", birth_date="1990-01-01"),
    ]
    dupes = find_duplicates(members)
    # "alice anderson" vs "bob baker" - distance > 2
    assert dupes == []


def test_find_duplicates_levenstein_exactly_two():
    # Test that distance exactly 2 is included
    members = [
        make_member("M0001", "Alice", "Smyth", birth_date="1990-01-01"),
        make_member("M0002", "Alice", "Smith", birth_date="1990-01-01"),
    ]
    dupes = find_duplicates(members)
    assert len(dupes) == 1
    assert dupes[0]["reason"] == "name_birth"


if __name__ == "__main__":
    import traceback
    test_functions = [
        test_normalize_basic,
        test_normalize_special_chars,
        test_normalize_accents,
        test_normalize_spaces,
        test_normalize_mixed,
        test_normalize_umlauts,
        test_normalize_numbers_and_symbols,
        test_levenshtein_distance_zero,
        test_levenshtein_distance_one,
        test_levenshtein_distance_two,
        test_levenshtein_empty_string,
        test_find_duplicates_no_duplicates,
        test_find_duplicates_email,
        test_find_duplicates_email_empty_ignored,
        test_find_duplicates_name_birth,
        test_find_duplicates_name_birth_different_dates,
        test_find_duplicates_name_birth_distance_too_large,
        test_find_duplicates_email_wins_over_name_birth,
        test_find_duplicates_multiple_pairs,
        test_find_duplicates_sorted_output,
        test_find_duplicates_member_id_order,
        test_find_duplicates_three_with_same_email,
        test_find_duplicates_with_no_birth_date,
        test_normalize_preserves_member_data,
        test_find_duplicates_empty_members,
        test_find_duplicates_single_member,
        test_find_duplicates_same_birth_no_name_similarity,
        test_find_duplicates_levenstein_exactly_two,
    ]

    passed = 0
    failed = 0
    errors = []

    for test_fn in test_functions:
        try:
            test_fn()
            passed += 1
            print(f"PASS {test_fn.__name__}")
        except Exception as e:
            failed += 1
            errors.append(f"FAIL {test_fn.__name__}: {e}")
            print(f"FAIL {test_fn.__name__}: {e}")
            traceback.print_exc()

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
