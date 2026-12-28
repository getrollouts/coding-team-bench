"""Tests for ticket T05: Duplicate detection (R-02, R-03, R-11, R-12).

Every test is a module-level function with no required arguments.
Tests call clubadmin.duplicates.find_duplicates() through the interface in DESIGN.md.
Expected results are derived only from CLIENT_SPEC.md.
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clubadmin.duplicates import find_duplicates


def _make_members(rows):
    """Helper to create a members DataFrame from a list of dicts."""
    columns = [
        "member_id", "first_name", "last_name", "birth_date",
        "street", "zip", "city", "email", "iban",
        "family_id", "status", "joined", "left"
    ]
    return pd.DataFrame(rows, columns=columns)


# =============================================================================
# R-11: Normalisation tests
# =============================================================================

def test_r11_normalise_lowercase():
    """R-11: text is lowercased."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "alice", "last_name": "schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r11_umlauts():
    """R-11: ä→ae, ö→oe, ü→ue."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Müller", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Muller", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Müller normalises to muller, Muller normalises to muller -> same
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r11_ess_zett():
    """R-11: ß→ss."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Straße", "last_name": "Meier",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Strasse", "last_name": "Meier",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Straße -> strasse, Strasse -> strasse -> same
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r11_accents():
    """R-11: accents removed (é→e)."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "José", "last_name": "García",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Jose", "last_name": "Garcia",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # José Garcia -> jose garcia, Jose Garcia -> jose garcia -> same
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r11_non_alpha_to_space():
    """R-11: non a-z replaced by space, spaces collapsed."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Jean-Luc", "last_name": "Picard",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Jean Luc", "last_name": "Picard",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "", "status": "regular",
         "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Jean-Luc -> jean luc, Jean Luc -> jean luc -> same
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


# =============================================================================
# R-12: Duplicate detection tests
# =============================================================================

def test_r12_email_duplicate():
    """R-12: same email (case-insensitive, not empty) -> duplicate with reason=email."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "ALICE@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Bob", "last_name": "Meyer",
         "birth_date": "1985-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "email"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_email_empty_ignored():
    """R-12: empty email is not considered."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Bob", "last_name": "Meyer",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Both have empty email AND same birth date but different normalised names
    # Alice Schmid -> alice schmid, Bob Meyer -> bob meyer, Levenshtein > 2
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_name_birth_duplicate():
    """R-12: same birth date and Levenshtein <= 2 between normalised names."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Alice", "last_name": "Schmidt",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # alice schmid vs alice schmidt: Levenshtein = 1
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_name_birth_no_duplicate_leven_gt_2():
    """R-12: same birth date but Levenshtein > 2 -> no duplicate."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Robert", "last_name": "Fischer",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # alice schmid vs robert fischer: Levenshtein > 2
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_email_wins_over_name_birth():
    """R-12: if both email and name_birth match, reason is 'email'."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Alice", "last_name": "Schmidt",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "ALICE@EXAMPLE.CH", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Both email match AND name_birth match -> reason should be 'email'
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "email"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_different_birth_dates():
    """R-12: different birth dates -> no name_birth duplicate even with similar names."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Alice", "last_name": "Schmidt",
         "birth_date": "1991-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_no_duplicates():
    """R-12: no duplicates when all members are distinct."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Bob", "last_name": "Meyer",
         "birth_date": "1985-01-01", "street": "", "zip": "", "city": "",
         "email": "bob@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
        {"member_id": "M0003", "first_name": "Charlie", "last_name": "Fischer",
         "birth_date": "1995-01-01", "street": "", "zip": "", "city": "",
         "email": "charlie@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2022-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)


# =============================================================================
# R-02: Sorting tests
# =============================================================================

def test_r02_sorted_by_member_id_a():
    """R-02: result sorted by member_id_a, then member_id_b."""
    members = _make_members([
        {"member_id": "M0003", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0004", "first_name": "Alice", "last_name": "Schmidt",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
        {"member_id": "M0001", "first_name": "Bob", "last_name": "Meyer",
         "birth_date": "1985-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2022-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Bob", "last_name": "Meier",
         "birth_date": "1985-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2023-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # M0001-M0002 should come before M0003-M0004
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
        {"member_id_a": "M0003", "member_id_b": "M0004", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r02_sorted_by_member_id_b():
    """R-02: for same member_id_a, sorted by member_id_b."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
        {"member_id": "M0003", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2022-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # All three have same name and birth date -> pairs: (M0001,M0002), (M0001,M0003), (M0002,M0003)
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "name_birth"},
        {"member_id_a": "M0001", "member_id_b": "M0003", "reason": "name_birth"},
        {"member_id_a": "M0002", "member_id_b": "M0003", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


# =============================================================================
# R-03: Member ID comparison tests
# =============================================================================

def test_r03_member_id_exact_comparison():
    """R-03: member_id comparisons are exact (M followed by 4 digits)."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0010", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # String comparison: M0001 < M0010, so member_id_a = M0001, member_id_b = M0010
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0010", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r03_member_id_order_string_vs_numeric():
    """R-03: member_id comparisons are exact string comparisons."""
    members = _make_members([
        {"member_id": "M0009", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0010", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # String comparison: M0009 < M0010 (lexicographic)
    expected = pd.DataFrame([
        {"member_id_a": "M0009", "member_id_b": "M0010", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r03_member_id_a_less_than_member_id_b():
    """R-03: member_id_a must be < member_id_b in output."""
    members = _make_members([
        {"member_id": "M0010", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # Even though M0010 was listed first, output should have M0001 < M0010
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0010", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


# =============================================================================
# Combined tests: multiple duplicate reasons
# =============================================================================

def test_r12_multiple_duplicate_pairs():
    """R-12: detect all duplicate pairs in a larger set."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Bob", "last_name": "Meyer",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
        {"member_id": "M0003", "first_name": "Charlie", "last_name": "Fischer",
         "birth_date": "1985-06-15", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2022-01-01", "left": ""},
        {"member_id": "M0004", "first_name": "Charlie", "last_name": "Fischerr",
         "birth_date": "1985-06-15", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2023-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # M0001-M0002: email match (alice@example.ch)
    # M0003-M0004: name_birth match (charlie fischer vs charlie fischerr, Levenshtein = 1)
    expected = pd.DataFrame([
        {"member_id_a": "M0001", "member_id_b": "M0002", "reason": "email"},
        {"member_id_a": "M0003", "member_id_b": "M0004", "reason": "name_birth"},
    ])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_single_member_no_duplicates():
    """R-12: a single member has no duplicates."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "alice@example.ch", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)


def test_r12_empty_input():
    """R-12: empty member list returns empty duplicates."""
    members = _make_members([])
    result = find_duplicates(members)
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)




def test_r12_leven_exactly_3_no_match():
    """R-12: Levenshtein distance 3 should NOT be a duplicate."""
    members = _make_members([
        {"member_id": "M0001", "first_name": "Anna", "last_name": "Schmidt",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2020-01-01", "left": ""},
        {"member_id": "M0002", "first_name": "Anna", "last_name": "Schm",
         "birth_date": "1990-01-01", "street": "", "zip": "", "city": "",
         "email": "", "iban": "", "family_id": "",
         "status": "regular", "joined": "2021-01-01", "left": ""},
    ])
    result = find_duplicates(members)
    # anna schmidt vs anna schm: Levenshtein = 3 (remove 'i', 't', 'd')
    expected = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    pd.testing.assert_frame_equal(result, expected)
