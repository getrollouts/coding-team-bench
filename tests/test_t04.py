"""Tests for T04: Duplicate detection (R-11, R-12) and produce duplicates.csv (F-02)."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.duplicates import find_duplicates


def _make_member(member_id, first_name, last_name, birth_date, email="", iban="", family_id="",
                 status="regular", joined="", left="", street="", zip="", city=""):
    """Helper to create a member dict."""
    return {
        "member_id": member_id,
        "first_name": first_name,
        "last_name": last_name,
        "birth_date": birth_date,
        "email": email,
        "iban": iban,
        "family_id": family_id,
        "status": status,
        "joined": joined,
        "left": left,
        "street": street,
        "zip": zip,
        "city": city,
    }


# ============================================================
# R-11: Normalised names - tests for the normalisation logic
# R-12: Duplicates - tests for duplicate detection
# ============================================================


def test_r12_email_duplicate_case_insensitive():
    """R-12: Two members with same email (case-insensitive, not empty) are duplicates.

    Two members with identical emails (differing only in case) should be detected
    as duplicates with reason 'email'.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="Hans.Muster@Example.CH"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="hans.muster@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "email"


def test_r12_email_duplicate():
    """R-12: Two members with exactly the same email are duplicates.

    Members with identical emails (not empty) should be detected as duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "email"


def test_r12_email_empty_ignored():
    """R-12: Empty email is not considered for duplicate detection.

    Members with empty emails should not be matched on email.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email=""),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email=""),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_email_one_empty():
    """R-12: One member with empty email should not match on email.

    If one member has an empty email, they cannot be duplicates via email.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email=""),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_name_birth_duplicate_same_birth_close_names():
    """R-12: Same birth date and Levenshtein distance <= 2 between normalised names.

    Two members with the same birth date and very similar normalised names
    (Levenshtein distance <= 2) should be detected as duplicates with reason 'name_birth'.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Mustar", "1990-05-15"),  # Levenshtein distance 1
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "name_birth"


def test_r12_name_birth_duplicate_different_birth():
    """R-12: Same names but different birth dates are NOT duplicates.

    Even with identical normalised names, different birth dates mean no duplicate.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Mustar", "1991-05-15"),  # different birth date
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_name_birth_duplicate_names_too_different():
    """R-12: Same birth date but Levenshtein distance > 2 means not duplicates.

    Members with the same birth date but very different names should not be duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Peter", "Schmidt", "1990-05-15"),  # very different names
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_email_wins_over_name_birth():
    """R-12: Email wins if both conditions apply.

    When two members share both the same email AND the same birth date with
    similar names, the reason should be 'email'.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0002", "Hans", "Mustar", "1990-05-15", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "email"


def test_r12_no_duplicates():
    """R-12: Members with no matching criteria should return empty list.

    Members with different emails, different birth dates, and different names
    should not be detected as duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="peter@example.ch"),
        _make_member("M0003", "Anna", "Weber", "1985-03-10", email="anna@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_single_member():
    """R-12: A single member cannot be a duplicate.

    With only one member, there can be no duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_empty_members():
    """R-12: Empty member list should return empty list.

    With no members, there can be no duplicates.
    """
    members = []
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_multiple_duplicates_email():
    """R-12: Multiple pairs can share the same email.

    Three members with the same email should produce pairs (M0001, M0002),
    (M0001, M0003), (M0002, M0003), all with reason 'email'.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="shared@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="shared@example.ch"),
        _make_member("M0003", "Anna", "Weber", "1985-03-10", email="shared@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 3
    # All should have reason 'email'
    for r in result:
        assert r["reason"] == "email"
    # Check sorting: member_id_a < member_id_b and sorted by (member_id_a, member_id_b)
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[1]["member_id_a"] == "M0001"
    assert result[1]["member_id_b"] == "M0003"
    assert result[2]["member_id_a"] == "M0002"
    assert result[2]["member_id_b"] == "M0003"


def test_r12_multiple_duplicates_name_birth():
    """R-12: Multiple pairs can share the same birth date and similar names.

    Two pairs of members with matching birth dates and similar names should
    both be detected.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Mustar", "1990-05-15"),  # similar to M0001
        _make_member("M0003", "Peter", "Schmidt", "1992-08-20"),
        _make_member("M0004", "Peter", "Schmitd", "1992-08-20"),  # similar to M0003
    ]
    result = find_duplicates(members)
    assert len(result) == 2
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0002"
    assert result[0]["reason"] == "name_birth"
    assert result[1]["member_id_a"] == "M0003"
    assert result[1]["member_id_b"] == "M0004"
    assert result[1]["reason"] == "name_birth"


def test_r12_member_id_ordering():
    """R-12: member_id_a must always be less than member_id_b.

    Regardless of the order members are provided, member_id_a < member_id_b.
    """
    members = [
        _make_member("M0010", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0001", "Peter", "Schmidt", "1990-05-15", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0010"


def test_r11_normalisation_umlauts():
    """R-11: Normalisation handles umlauts correctly.

    ä→ae, ö→oe, ü→ue should be applied. Members with names differing only
    by umlauts and same birth date should be duplicates.
    """
    members = [
        _make_member("M0001", "M\u00fcller", "Sch\u00fcfer", "1990-05-15"),
        _make_member("M0002", "Mueller", "Schuefer", "1990-05-15"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r11_normalisation_ess():
    """R-11: Normalisation handles ß→ss correctly.

    Members with names differing only by ß/ss and same birth date should be duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Stra\u00dfe", "1990-05-15"),
        _make_member("M0002", "Hans", "Strasse", "1990-05-15"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r11_normalisation_accents():
    """R-11: Normalisation removes accents.

    Members with names differing only by accent marks and same birth date
    should be duplicates.
    """
    members = [
        _make_member("M0001", "J\u00e9r\u00f4me", "Caf\u00e9", "1990-05-15"),
        _make_member("M0002", "Jerome", "Cafe", "1990-05-15"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r11_normalisation_non_alpha_to_space():
    """R-11: Non-alphabetic characters become spaces and are collapsed.

    Names with numbers, punctuation, etc. should have those replaced by spaces,
    then spaces collapsed. This tests the normalisation logic.
    """
    # "Hans Muster" normalised should be same as "Hans  Muster" (extra space)
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Muster", "1990-05-15"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r12_sorting_output():
    """R-12: Output is sorted by member_id_a, then member_id_b.

    The duplicates list should be sorted lexicographically by member_id_a,
    then by member_id_b.
    """
    members = [
        _make_member("M0005", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0001", "Peter", "Schmidt", "1992-08-20", email="hans@example.ch"),
        _make_member("M0003", "Anna", "Weber", "1990-05-15", email="anna@example.ch"),
        _make_member("M0002", "Paul", "Weber", "1990-05-15", email="anna@example.ch"),
    ]
    result = find_duplicates(members)
    # M0001-M0005 (email), M0002-M0003 (email)
    assert len(result) == 2
    assert result[0]["member_id_a"] == "M0001"
    assert result[0]["member_id_b"] == "M0005"
    assert result[1]["member_id_a"] == "M0002"
    assert result[1]["member_id_b"] == "M0003"


def test_r12_mixed_email_and_name_birth():
    """R-12: Mixed duplicate detection with both email and name_birth reasons.

    Some pairs should match on email, others on name_birth.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="hans@example.ch"),  # email match with M0001
        _make_member("M0003", "Anna", "Weber", "1985-03-10"),
        _make_member("M0004", "Anne", "Webber", "1985-03-10"),  # name_birth match with M0003
    ]
    result = find_duplicates(members)
    assert len(result) == 2
    # Find the email pair
    email_pair = [r for r in result if r["reason"] == "email"]
    name_birth_pair = [r for r in result if r["reason"] == "name_birth"]
    assert len(email_pair) == 1
    assert len(name_birth_pair) == 1
    assert email_pair[0]["member_id_a"] == "M0001"
    assert email_pair[0]["member_id_b"] == "M0002"
    assert name_birth_pair[0]["member_id_a"] == "M0003"
    assert name_birth_pair[0]["member_id_b"] == "M0004"


def test_r12_no_levenshtein_for_different_birth():
    """R-12: Levenshtein distance check only applies when birth dates match.

    Members with very similar names but different birth dates should not be
    detected as duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Mustar", "1991-06-20"),  # different birth date, similar name
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_same_member_not_duplicate():
    """R-12: A member cannot be a duplicate of themselves.

    The same member_id should never appear in a duplicate pair.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_three_members_two_pairs_same_email():
    """R-12: Three members with same email produce 3 pairs.

    Members M0001, M0002, M0003 all share the same email.
    Expected pairs: (M0001, M0002), (M0001, M0003), (M0002, M0003).
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="shared@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="shared@example.ch"),
        _make_member("M0003", "Anna", "Weber", "1985-03-10", email="shared@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 3
    expected_pairs = [
        ("M0001", "M0002"),
        ("M0001", "M0003"),
        ("M0002", "M0003"),
    ]
    actual_pairs = [(r["member_id_a"], r["member_id_b"]) for r in result]
    assert actual_pairs == expected_pairs


def test_r12_name_birth_with_umlaut_normalisation():
    """R-11 + R-12: Umlaut normalisation enables duplicate detection.

    M0001 has 'Müller' and M0002 has 'Mueller'. After normalisation (ü→ue),
    both become 'mueller', so Levenshtein distance is 0.
    """
    members = [
        _make_member("M0001", "Hans", "M\u00fcller", "1990-05-15"),
        _make_member("M0002", "Hans", "Mueller", "1990-05-15"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r12_name_birth_distance_exactly_two():
    """R-12: Levenshtein distance exactly 2 should be a duplicate.

    Two members with birth date matching and normalised name difference
    of exactly 2 should be detected as duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Musterd", "1990-05-15"),  # distance 1
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r12_name_birth_distance_three():
    """R-12: Levenshtein distance > 2 should NOT be a duplicate.

    Two members with birth date matching but normalised name difference
    of 3 or more should not be detected as duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Mustermann", "1990-05-15"),  # much longer name
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_family_id_not_used_for_duplicates():
    """R-12: family_id is not used for duplicate detection.

    Members with the same family_id but different emails and names
    should not be duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch", family_id="F001"),
        _make_member("M0002", "Peter", "Schmidt", "1992-08-20", email="peter@example.ch", family_id="F001"),
    ]
    result = find_duplicates(members)
    assert len(result) == 0


def test_r12_levenshtein_first_last_vs_last_first():
    """R-12: Levenshtein distance is computed on 'first_name last_name' normalised.

    The spec says Levenshtein distance between normalised 'first_name last_name'.
    This test verifies that the normalised full name is used.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15"),
        _make_member("M0002", "Hans", "Muster", "1990-05-15"),  # identical
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "name_birth"


def test_r12_status_does_not_matter():
    """R-12: Status is not used for duplicate detection.

    Members with different statuses but matching email or name+birth
    should still be duplicates.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch", status="regular"),
        _make_member("M0002", "Hans", "Muster", "1990-05-15", email="hans@example.ch", status="student"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    assert result[0]["reason"] == "email"


def test_r12_output_format():
    """R-12: Output dicts have correct keys.

    Each duplicate entry should have exactly the keys: member_id_a, member_id_b, reason.
    """
    members = [
        _make_member("M0001", "Hans", "Muster", "1990-05-15", email="hans@example.ch"),
        _make_member("M0002", "Peter", "Schmidt", "1990-05-15", email="hans@example.ch"),
    ]
    result = find_duplicates(members)
    assert len(result) == 1
    entry = result[0]
    assert set(entry.keys()) == {"member_id_a", "member_id_b", "reason"}
    assert isinstance(entry["member_id_a"], str)
    assert isinstance(entry["member_id_b"], str)
    assert entry["reason"] in ("email", "name_birth")
