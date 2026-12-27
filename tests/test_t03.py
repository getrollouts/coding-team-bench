"""Tests for T03: Duplicates detection (F-02)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import detect_duplicates, normalize_name, levenshtein_distance
from clubadmin.data_types import Member, Duplicate


def run_tests():
    """Run all tests for T03."""
    errors = []

    # Test 1: normalize_name - basic umlauts
    try:
        assert normalize_name("Juergen") == "juergen"
        assert normalize_name("Mueller") == "mueller"
        assert normalize_name("Boesch") == "boesch"
        assert normalize_name("  Hello  World  ") == "hello world"
        assert normalize_name("Ü") == "ue"
        assert normalize_name("ö") == "oe"
        assert normalize_name("ä") == "ae"
        assert normalize_name("ß") == "ss"
        assert normalize_name("") == ""
        assert normalize_name("a") == "a"
        assert normalize_name("ÄÖÜß") == "aeoeuess"
    except Exception as e:
        errors.append(f"Test 1 (normalize_name basic): {e}")

    # Test 2: normalize_name - accents
    try:
        assert normalize_name("café") == "cafe"
        assert normalize_name("résumé") == "resume"
        assert normalize_name("naïve") == "naive"
        # Überführung: U-umlaut -> ue, then NFD removes combining diaeresis
        assert normalize_name("Überführung") == "ueberfuehrung"
    except Exception as e:
        errors.append(f"Test 2 (normalize_name accents): {e}")

    # Test 3: normalize_name - special chars
    try:
        # Hübsch@123: u-umlaut->ue, @->space, 123->space, collapse, strip
        assert normalize_name("Hübsch@123") == "huebsch"
        # Müller -> mueller (u-umlaut becomes ue)
        assert normalize_name("Müller & Co.") == "mueller co"
        assert normalize_name("  space  collapse  ") == "space collapse"
        assert normalize_name("  leading and trailing  ") == "leading and trailing"
    except Exception as e:
        errors.append(f"Test 3 (normalize_name special): {e}")

    # Test 4: levenshtein_distance - basic
    try:
        assert levenshtein_distance("", "abc") == 3
        assert levenshtein_distance("abc", "") == 3
        assert levenshtein_distance("abc", "abc") == 0
        assert levenshtein_distance("abc", "abd") == 1
        assert levenshtein_distance("kitten", "sitting") == 3
        assert levenshtein_distance("a", "a") == 0
        assert levenshtein_distance("a", "b") == 1
    except Exception as e:
        errors.append(f"Test 4 (levenshtein basic): {e}")

    # Test 5: detect_duplicates - same email (case-insensitive)
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
                   street="456 Oak Ave", zip="67890", city="Town", email="JOHN@EXAMPLE.COM",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].member_id_a == "M0001"
        assert dups[0].member_id_b == "M0002"
        assert dups[0].reason == "email"
    except Exception as e:
        errors.append(f"Test 5 (email dup): {e}")

    # Test 6: detect_duplicates - email with empty email should not match
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
                   street="456 Oak Ave", zip="67890", city="Town", email="",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 6 (empty email): {e}")

    # Test 7: detect_duplicates - same birth date, Levenshtein <= 2
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jon", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].member_id_a == "M0001"
        assert dups[0].member_id_b == "M0002"
        assert dups[0].reason == "name_birth"
    except Exception as e:
        errors.append(f"Test 7 (name_birth dup): {e}")

    # Test 8: detect_duplicates - same birth date, Levenshtein > 2
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Alice", last_name="Smith", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 8 (no dup): {e}")

    # Test 9: detect_duplicates - email wins over name_birth
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jon", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="JOHN@EXAMPLE.COM",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].reason == "email"
    except Exception as e:
        errors.append(f"Test 9 (email wins): {e}")

    # Test 10: detect_duplicates - member_id_a < member_id_b
    try:
        members = [
            Member(member_id="M0005", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].member_id_a == "M0001"
        assert dups[0].member_id_b == "M0005"
    except Exception as e:
        errors.append(f"Test 10 (id ordering): {e}")

    # Test 11: detect_duplicates - multiple duplicates sorted
    try:
        members = [
            Member(member_id="M0003", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-01-01",
                   street="789 Pine Rd", zip="11111", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2022-01-01", left=""),
            Member(member_id="M0004", first_name="JANE", last_name="SMITH", birth_date="1990-01-01",
                   street="321 Elm St", zip="22222", city="City", email="JANE@EXAMPLE.COM",
                   iban="", family_id="", status="regular", joined="2023-01-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 2
        assert dups[0].member_id_a == "M0001"
        assert dups[0].member_id_b == "M0003"
        assert dups[0].reason == "email"
        assert dups[1].member_id_a == "M0002"
        assert dups[1].member_id_b == "M0004"
        assert dups[1].reason == "email"
    except Exception as e:
        errors.append(f"Test 11 (multiple dups): {e}")

    # Test 12: detect_duplicates - empty member list
    try:
        dups = detect_duplicates([])
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 12 (empty list): {e}")

    # Test 13: detect_duplicates - single member
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 13 (single member): {e}")

    # Test 14: normalize_name with German umlauts
    try:
        assert normalize_name("Müller") == "mueller"
        assert normalize_name("Schäfer") == "schaefer"
        assert normalize_name("Böhm") == "boehm"
        assert normalize_name("Fröhlich") == "froehlich"
    except Exception as e:
        errors.append(f"Test 14 (german umlauts): {e}")

    # Test 15: levenshtein_distance edge cases
    try:
        assert levenshtein_distance("", "") == 0
        assert levenshtein_distance("a", "ab") == 1
        assert levenshtein_distance("ab", "a") == 1
        assert levenshtein_distance("abc", "axc") == 1
        assert levenshtein_distance("abc", "axd") == 2
    except Exception as e:
        errors.append(f"Test 15 (levenshtein edge): {e}")

    # Test 16: detect_duplicates - name_birth with Levenshtein exactly 2
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jonh", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].reason == "name_birth"
    except Exception as e:
        errors.append(f"Test 16 (levenshtein exactly 2): {e}")

    # Test 17: detect_duplicates - name_birth with Levenshtein 1 (should match)
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Johan", last_name="Doe", birth_date="1980-01-01",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 1
        assert dups[0].reason == "name_birth"
    except Exception as e:
        errors.append(f"Test 17 (levenshtein 1): {e}")

    # Test 18: detect_duplicates - name_birth with different birth dates
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jon", last_name="Doe", birth_date="1980-01-02",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 18 (diff birth date): {e}")

    # Test 19: detect_duplicates - name_birth with one empty birth date
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jon", last_name="Doe", birth_date="",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 0
    except Exception as e:
        errors.append(f"Test 19 (empty birth date): {e}")

    # Test 20: detect_duplicates - three members with same email
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="", family_id="", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
                   street="456 Oak Ave", zip="67890", city="Town", email="John@Example.Com",
                   iban="", family_id="", status="regular", joined="2021-06-01", left=""),
            Member(member_id="M0003", first_name="Jim", last_name="Brown", birth_date="1985-07-20",
                   street="789 Pine Rd", zip="11111", city="Town", email="JOHN@EXAMPLE.COM",
                   iban="", family_id="", status="regular", joined="2022-01-01", left=""),
        ]
        dups = detect_duplicates(members)
        assert len(dups) == 3
        assert dups[0].member_id_a == "M0001"
        assert dups[0].member_id_b == "M0002"
        assert dups[0].reason == "email"
        assert dups[1].member_id_a == "M0001"
        assert dups[1].member_id_b == "M0003"
        assert dups[1].reason == "email"
        assert dups[2].member_id_a == "M0002"
        assert dups[2].member_id_b == "M0003"
        assert dups[2].reason == "email"
    except Exception as e:
        errors.append(f"Test 20 (three same email): {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All T03 tests passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
