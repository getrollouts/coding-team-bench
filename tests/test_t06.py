#!/usr/bin/env python3
"""Tests for T06: Payment matching: R-40 to R-45 member identification."""

import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.matching import (
    match_payments, _normalise, _levenshtein, _find_member_ids_in_reference,
    _match_r40, _match_r41, _match_r42_with_sender_iban, _match_r43, _match_r45,
)
from club_admin.datatypes import Member, BankLine, OpenItem


def _make_member(member_id, first_name, last_name, iban="", family_id="", status="regular"):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date="1990-01-01",
        street="Street 1",
        zip="1234",
        city="City",
        email="",
        iban=iban,
        family_id=family_id,
        status=status,
        joined="2020-01-01",
        left="",
    )


def test_normalise_basic():
    """Test basic normalisation."""
    assert _normalise("Hello World") == "hello world"
    assert _normalise("TEST") == "test"
    assert _normalise("") == ""


def test_normalise_umlauts():
    """Test umlaut handling per R-11."""
    # ü -> ue, so Müller -> mueller
    assert _normalise("Müller") == "mueller"
    assert _normalise("Bösch") == "boesch"
    assert _normalise("Keller") == "keller"
    # ß -> ss
    assert _normalise("Straße") == "strasse"


def test_normalise_accents():
    """Test accent removal."""
    assert _normalise("Chloé") == "chloe"


def test_normalise_special_chars():
    """Test special character handling."""
    assert _normalise("äöüß") == "aeoeuess"


def test_normalise_combined():
    """Test combined normalisation."""
    assert _normalise("  Hello   World  ") == "hello world"


def test_levenshtein_basic():
    """Test basic Levenshtein distance."""
    assert _levenshtein("abc", "abc") == 0
    assert _levenshtein("abc", "abd") == 1
    assert _levenshtein("abc", "def") == 3


def test_levenshtein_edge():
    """Test edge cases for Levenshtein."""
    assert _levenshtein("", "abc") == 3
    assert _levenshtein("abc", "") == 3


def test_r40_single_member_id():
    """R-40: Single member id in reference."""
    members = [
        _make_member("M0042", "John", "Doe"),
        _make_member("M0043", "Jane", "Doe"),
    ]

    # Direct match
    result = _match_r40("M0042", members)
    assert len(result) == 1
    assert result[0].member_id == "M0042"

    # With space
    result = _match_r40("M 0042", members)
    assert len(result) == 1
    assert result[0].member_id == "M0042"

    # With dash
    result = _match_r40("M-0042", members)
    assert len(result) == 1
    assert result[0].member_id == "M0042"

    # Case insensitive
    result = _match_r40("m0042", members)
    assert len(result) == 1
    assert result[0].member_id == "M0042"

    # m-0042
    result = _match_r40("m-0042", members)
    assert len(result) == 1
    assert result[0].member_id == "M0042"


def test_r40_not_part_of_longer():
    """R-40: Member id should not be part of a longer word."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]

    # M00421 should not match M0042
    result = _match_r40("M00421", members)
    assert len(result) == 0

    # 1M0042 should not match
    result = _match_r40("1M0042", members)
    assert len(result) == 0


def test_r40_no_match():
    """R-40: No member id in reference."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]

    result = _match_r40("No member here", members)
    assert len(result) == 0


def test_r41_family_matching():
    """R-41: Family matching with familie/family/fam."""
    members = [
        _make_member("M0001", "John", "Keller", family_id="F001"),
        _make_member("M0002", "Jane", "Keller", family_id="F001"),
        _make_member("M0003", "Bob", "Smith", family_id="F002"),
    ]

    # "familie Keller" should match F001 members
    result = _match_r41("familie Keller Beitrag", "", members)
    assert len(result) == 2
    member_ids = {m.member_id for m in result}
    assert "M0001" in member_ids
    assert "M0002" in member_ids


def test_r41_family_variant():
    """R-41: Family matching with 'family' variant."""
    members = [
        _make_member("M0001", "John", "Keller", family_id="F001"),
    ]

    result = _match_r41("family Keller payment", "", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r41_fam_variant():
    """R-41: Family matching with 'fam' variant."""
    members = [
        _make_member("M0001", "John", "Keller", family_id="F001"),
    ]

    result = _match_r41("fam Keller", "", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r42_iban_matching():
    """R-42: IBAN matching."""
    members = [
        _make_member("M0001", "John", "Doe", iban="CH1234567890"),
        _make_member("M0002", "Jane", "Doe", iban="CH0987654321"),
    ]

    result = _match_r42_with_sender_iban("CH1234567890", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r42_iban_case_insensitive():
    """R-42: IBAN matching is case insensitive."""
    members = [
        _make_member("M0001", "John", "Doe", iban="CH1234567890"),
    ]

    result = _match_r42_with_sender_iban("ch1234567890", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r42_iban_spaces():
    """R-42: IBAN matching ignores spaces."""
    members = [
        _make_member("M0001", "John", "Doe", iban="CH1234567890"),
    ]

    result = _match_r42_with_sender_iban("CH 12 34 56 78 90", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r42_no_match():
    """R-42: No matching IBAN."""
    members = [
        _make_member("M0001", "John", "Doe", iban="CH1234567890"),
    ]

    result = _match_r42_with_sender_iban("CH9999999999", members)
    assert len(result) == 0


def test_r43_name_matching():
    """R-43: Name matching with Levenshtein distance."""
    members = [
        _make_member("M0001", "John", "Doe"),
    ]

    # "john doe" should match exactly
    result = _match_r43("john doe", "", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r43_name_matching_levenshtein():
    """R-43: Name matching with Levenshtein distance <= 2."""
    members = [
        _make_member("M0001", "John", "Doe"),
    ]

    # "john doo" has distance 1 from "john doe"
    result = _match_r43("john doo", "", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r43_name_reverse_order():
    """R-43: Name matching with reversed order."""
    members = [
        _make_member("M0001", "John", "Doe"),
    ]

    # "doe john" should also match
    result = _match_r43("doe john", "", members)
    assert len(result) == 1
    assert result[0].member_id == "M0001"


def test_r43_no_match():
    """R-43: No matching name."""
    members = [
        _make_member("M0001", "John", "Doe"),
    ]

    # "xyz abc" is too far from "john doe"
    result = _match_r43("xyz abc", "", members)
    assert len(result) == 0


def test_r43_multiple_matches():
    """R-43: Multiple members match - no result."""
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "John", "Doe"),
    ]

    result = _match_r43("john doe", "", members)
    assert len(result) == 0


def test_r45_multiple_member_ids():
    """R-45: Multiple member ids in reference."""
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "Jane", "Smith"),
    ]

    result = _match_r45("M0001 M0002", members)
    assert len(result) == 2
    assert result[0].member_id == "M0001"
    assert result[1].member_id == "M0002"


def test_r45_order_preserved():
    """R-45: Member order preserved from reference."""
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "Jane", "Smith"),
        _make_member("M0003", "Bob", "Jones"),
    ]

    # M0003 appears first in reference
    result = _match_r45("M0003 M0001", members)
    assert len(result) == 2
    assert result[0].member_id == "M0003"
    assert result[1].member_id == "M0001"


def test_find_member_ids_basic():
    """Test finding member ids in reference."""
    members = [
        _make_member("M0042", "John", "Doe"),
        _make_member("M0043", "Jane", "Doe"),
    ]

    ids = _find_member_ids_in_reference("M0042", [m.member_id for m in members])
    assert ids == ["M0042"]

    ids = _find_member_ids_in_reference("M0042 M0043", [m.member_id for m in members])
    assert ids == ["M0042", "M0043"]


def test_full_match_r40():
    """Full test: R-40 matching in match_payments."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-01",
            amount=100.0,
            sender="",
            sender_iban="",
            reference="M0042",
            is_return=False,
        )
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    result = match_payments(data)

    # Should have matched M0042
    assert len(data["allocations"]) >= 1


def test_full_match_r44():
    """Full test: R-44 unmatched payment."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-01",
            amount=100.0,
            sender="Unknown",
            sender_iban="",
            reference="No member here",
            is_return=False,
        )
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
    }

    result = match_payments(data)

    # Should have an unmatched payment
    assert len(data["unmatched_payments"]) >= 1
    assert data["unmatched_payments"][0]["reason"] == "no_match"


if __name__ == "__main__":
    import traceback

    tests = [
        test_normalise_basic,
        test_normalise_umlauts,
        test_normalise_accents,
        test_normalise_special_chars,
        test_normalise_combined,
        test_levenshtein_basic,
        test_levenshtein_edge,
        test_r40_single_member_id,
        test_r40_not_part_of_longer,
        test_r40_no_match,
        test_r41_family_matching,
        test_r41_family_variant,
        test_r41_fam_variant,
        test_r42_iban_matching,
        test_r42_iban_case_insensitive,
        test_r42_iban_spaces,
        test_r42_no_match,
        test_r43_name_matching,
        test_r43_name_matching_levenshtein,
        test_r43_name_reverse_order,
        test_r43_no_match,
        test_r43_multiple_matches,
        test_r45_multiple_member_ids,
        test_r45_order_preserved,
        test_find_member_ids_basic,
        test_full_match_r40,
        test_full_match_r44,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
