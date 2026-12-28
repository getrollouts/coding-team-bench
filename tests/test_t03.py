"""Tests for ticket T03: Duplicate detection (R-12).

Derived from CLIENT_SPEC.md section 3 (Members), rule R-12.
Tests cover all aspects of duplicate detection.
"""
import csv
import os
import tempfile
from src.duplicates import detect_duplicates, write_duplicates
from src.data_types import Member, DuplicatePair
from src.members import normalize_name, levenshtein_distance


# Helper to build a Member from a dict
def make_member(**kwargs):
    """Create a Member from keyword arguments."""
    return Member(
        member_id=kwargs.get("member_id", ""),
        first_name=kwargs.get("first_name", ""),
        last_name=kwargs.get("last_name", ""),
        birth_date=kwargs.get("birth_date", ""),
        street=kwargs.get("street", ""),
        zip=kwargs.get("zip", ""),
        city=kwargs.get("city", ""),
        email=kwargs.get("email", ""),
        iban=kwargs.get("iban", ""),
        family_id=kwargs.get("family_id", ""),
        status=kwargs.get("status", "regular"),
        joined=kwargs.get("joined", ""),
        left=kwargs.get("left", ""),
    )


# ========== R-12: Duplicate detection tests ==========

# R-12 (a): Email-based duplicate detection

def test_r12_same_email_case_insensitive():
    """Two members with same email (different case) are duplicates with reason 'email'."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@example.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1985-05-05", email="ALICE@EXAMPLE.CH"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[0].reason == "email"


def test_r12_same_email_lowercase():
    """Two members with same email in lowercase are duplicates."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="test@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1985-05-05", email="test@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "email"


def test_r12_empty_email_not_duplicate():
    """Empty email should not trigger duplicate detection (R-12 says 'not empty')."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email=""),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email=""),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_r12_one_empty_email_no_duplicate():
    """If one member has empty email, they cannot be email-duplicates."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email=""),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email="bob@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_r12_different_emails_no_duplicate():
    """Members with different emails are not email-duplicates."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email="bob@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


# R-12 (b): Name+birth date duplicate detection

def test_r12_same_birth_same_name():
    """Same birth date and identical normalised name are duplicates (distance 0)."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01"),
        make_member(member_id="M0002", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[0].reason == "name_birth"


def test_r12_same_birth_leven_distance_1():
    """Same birth date and normalised name with Levenshtein distance 1 are duplicates."""
    # "alice smith" vs "alice smit" -> distance 1
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01"),
        make_member(member_id="M0002", first_name="Alice", last_name="Smit",
                    birth_date="1980-01-01"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_r12_same_birth_leven_distance_2():
    """Same birth date and normalised name with Levenshtein distance 2 are duplicates."""
    # "alice smith" vs "alice s" -> distance 2 (remove 'm', 'i', 't' = 3, but let's find distance 2)
    # "alice smith" vs "alice shith" -> distance 2 (m->h, t->h? no)
    # "alice smith" vs "alicesmith" -> distance 2 (remove space + one char? no)
    # Let's use: "alice smith" vs "alice smth" -> distance 2 (remove i, t? no that's 2)
    # Actually: "alice smith" = 11 chars, "alice smth" = 10 chars
    # Let me compute: alice smith vs alice smth
    # a-a, l-l, i-i, c-c, e-e, space-s, m-m, i-t, t-h, h-?, ?-? 
    # Better example: "john doe" vs "john doe" -> 0
    # "john doe" vs "joh doe" -> 1
    # "john doe" vs "joh doe" -> 1, "john doe" vs "joh doe" -> 1
    # "john doe" vs "joh doe" -> 1
    # "john doe" vs "jhn doe" -> 1
    # "john doe" vs "jhn do" -> 2 (remove e, remove o... let me think differently)
    # Let's use simple: "abc" vs "ab" -> 1, "abc" vs "a" -> 2
    members = [
        make_member(member_id="M0001", first_name="John", last_name="Doe",
                    birth_date="1990-06-15"),
        make_member(member_id="M0002", first_name="Jo", last_name="Do",
                    birth_date="1990-06-15"),
    ]
    # normalize_name("John Doe") -> "john doe"
    # normalize_name("Jo Do") -> "jo do"
    # Levenshtein("john doe", "jo do") = 2 (remove 'h', remove 'e')
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_r12_same_birth_leven_distance_3_no_duplicate():
    """Same birth date but Levenshtein distance > 2 are NOT duplicates."""
    members = [
        make_member(member_id="M0001", first_name="John", last_name="Doe",
                    birth_date="1990-06-15"),
        make_member(member_id="M0002", first_name="Jane", last_name="Doe",
                    birth_date="1990-06-15"),
    ]
    # "john doe" vs "jane doe" -> distance 3 (h->a, o->n, ... let me check)
    # Actually "john doe" vs "jane doe": j=j, o->a, h->n, n->e, space=space, d=d, o=o, e=e -> 3 changes
    # Wait, Levenshtein is edit distance. "john doe" (8) vs "jane doe" (8)
    # j=j, o!=a, h!=n, n!=e, space=space, d=d, o=o, e=e -> 3 substitutions = 3
    result = detect_duplicates(members)
    assert len(result) == 0


def test_r12_different_birth_no_duplicate_even_same_name():
    """Different birth dates: not duplicates even with same name."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01"),
        make_member(member_id="M0002", first_name="Alice", last_name="Smith",
                    birth_date="1985-05-05"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


# Email wins over name_birth when both apply

def test_r12_email_wins_over_name_birth():
    """If both email and name_birth conditions match, reason should be 'email'."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
        make_member(member_id="M0002", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="ALICE@TEST.CH"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "email"


# Sorting: member_id_a < member_id_b, sorted by member_id_a then member_id_b

def test_r12_member_id_ordering():
    """member_id_a should always be less than member_id_b."""
    members = [
        make_member(member_id="M0002", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="test@test.ch"),
        make_member(member_id="M0001", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email="TEST@TEST.CH"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"


def test_r12_sorted_output():
    """Results should be sorted by member_id_a, then member_id_b."""
    members = [
        make_member(member_id="M0003", first_name="Carol", last_name="White",
                    birth_date="1990-01-01", email="carol@test.ch"),
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email="ALICE@TEST.CH"),
        make_member(member_id="M0004", first_name="Diana", last_name="Brown",
                    birth_date="1990-01-01", email="carol@test.ch"),
    ]
    result = detect_duplicates(members)
    # M0001-M0002 (email), M0003-M0004 (email)
    assert len(result) == 2
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"
    assert result[1].member_id_a == "M0003"
    assert result[1].member_id_b == "M0004"


# Multiple duplicates with same email

def test_r12_multiple_members_same_email():
    """Three members with the same email produce all pairs."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1985-05-05", email="ALICE@TEST.CH"),
        make_member(member_id="M0003", first_name="Carol", last_name="White",
                    birth_date="1990-03-03", email="alice@test.ch"),
    ]
    result = detect_duplicates(members)
    # Pairs: (M0001, M0002), (M0001, M0003), (M0002, M0003)
    assert len(result) == 3
    reasons = [r.reason for r in result]
    assert all(r == "email" for r in reasons)


# No duplicates

def test_r12_no_duplicates():
    """When no members are duplicates, return empty list."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1985-05-05", email="bob@test.ch"),
        make_member(member_id="M0003", first_name="Carol", last_name="White",
                    birth_date="1990-03-03", email="carol@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_r12_single_member():
    """A single member cannot have duplicates."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 0


def test_r12_empty_list():
    """Empty member list returns no duplicates."""
    result = detect_duplicates([])
    assert len(result) == 0


# R-12 (b) with special characters (R-11 normalization)

def test_r12_umlaut_normalization():
    """Names with umlauts should normalize correctly (ä->ae, ö->oe, ü->ue)."""
    members = [
        make_member(member_id="M0001", first_name="Müller", last_name="Schön",
                    birth_date="1980-01-01"),
        make_member(member_id="M0002", first_name="Mueller", last_name="Schoen",
                    birth_date="1980-01-01"),
    ]
    # normalize_name("Müller Schön") -> "mueller schoen"
    # normalize_name("Mueller Schoen") -> "mueller schoen"
    # distance = 0
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_r12_ess_normalization():
    """Names with 'ss' (ess-zett) should normalize to 'ss'."""
    members = [
        make_member(member_id="M0001", first_name="Straße", last_name="Test",
                    birth_date="1980-01-01"),
        make_member(member_id="M0002", first_name="Strasse", last_name="Test",
                    birth_date="1980-01-01"),
    ]
    # normalize_name("Straße Test") -> "strasse test"
    # normalize_name("Strasse Test") -> "strasse test"
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


# Write duplicates test

def test_write_duplicates():
    """Test that write_duplicates writes the correct CSV."""
    duplicates = [
        DuplicatePair(member_id_a="M0001", member_id_b="M0002", reason="email"),
        DuplicatePair(member_id_a="M0003", member_id_b="M0004", reason="name_birth"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_duplicates(duplicates, tmpdir)
        output_path = os.path.join(tmpdir, "duplicates.csv")
        assert os.path.exists(output_path)
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 2
            assert rows[0]["member_id_a"] == "M0001"
            assert rows[0]["member_id_b"] == "M0002"
            assert rows[0]["reason"] == "email"
            assert rows[1]["member_id_a"] == "M0003"
            assert rows[1]["member_id_b"] == "M0004"
            assert rows[1]["reason"] == "name_birth"


def test_write_duplicates_empty():
    """Test that write_duplicates writes correct CSV with no duplicates."""
    with tempfile.TemporaryDirectory() as tmpdir:
        write_duplicates([], tmpdir)
        output_path = os.path.join(tmpdir, "duplicates.csv")
        assert os.path.exists(output_path)
        with open(output_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 0


def test_r12_member_id_comparison_lexicographic():
    """Member IDs are compared lexicographically (M0001 < M0002 etc.)."""
    members = [
        make_member(member_id="M0010", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="test@test.ch"),
        make_member(member_id="M0002", first_name="Bob", last_name="Jones",
                    birth_date="1980-01-01", email="TEST@TEST.CH"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    # M0002 < M0010 lexicographically
    assert result[0].member_id_a == "M0002"
    assert result[0].member_id_b == "M0010"


def test_r12_name_birth_different_emails():
    """Two members with same birth date and similar name but different emails are name_birth duplicates."""
    members = [
        make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                    birth_date="1980-01-01", email="alice1@test.ch"),
        make_member(member_id="M0002", first_name="Alice", last_name="Smit",
                    birth_date="1980-01-01", email="alice2@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_r12_three_way_duplicate():
    """Three members all sharing the same email: all pairs should be reported."""
    members = [
        make_member(member_id="M0001", first_name="A", last_name="B",
                    birth_date="1980-01-01", email="dup@test.ch"),
        make_member(member_id="M0002", first_name="C", last_name="D",
                    birth_date="1985-05-05", email="DUP@TEST.CH"),
        make_member(member_id="M0003", first_name="E", last_name="F",
                    birth_date="1990-03-03", email="dup@test.ch"),
    ]
    result = detect_duplicates(members)
    assert len(result) == 3
    # All pairs: (M0001,M0002), (M0001,M0003), (M0002,M0003)
    pairs = [(r.member_id_a, r.member_id_b) for r in result]
    assert ("M0001", "M0002") in pairs
    assert ("M0001", "M0003") in pairs
    assert ("M0002", "M0003") in pairs
    assert all(r.reason == "email" for r in result)


def test_r12_same_birth_distance_exactly_two():
    """Edge case: Levenshtein distance exactly 2 should be a duplicate."""
    # "john doe" vs "joh doe" -> distance 1
    # "john doe" vs "joh do" -> distance 2 (remove 'n', remove 'e' -> 2 deletions)
    members = [
        make_member(member_id="M0001", first_name="John", last_name="Doe",
                    birth_date="1990-01-01"),
        make_member(member_id="M0002", first_name="Joh", last_name="Do",
                    birth_date="1990-01-01"),
    ]
    # normalize_name("John Doe") = "john doe"
    # normalize_name("Joh Do") = "joh do"
    # Levenshtein("john doe", "joh do") = 2 (delete 'n', delete 'e')
    result = detect_duplicates(members)
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_r12_same_birth_distance_three_no_match():
    """Edge case: Levenshtein distance 3 should NOT be a duplicate."""
    # "john doe" vs "joh d" -> distance 3 (delete n, e, o)
    members = [
        make_member(member_id="M0001", first_name="John", last_name="Doe",
                    birth_date="1990-01-01"),
        make_member(member_id="M0002", first_name="Joh", last_name="D",
                    birth_date="1990-01-01"),
    ]
    # normalize_name("John Doe") = "john doe"
    # normalize_name("Joh D") = "joh d"
    # Levenshtein("john doe", "joh d") = 3 (delete n, e, o)
    result = detect_duplicates(members)
    assert len(result) == 0
