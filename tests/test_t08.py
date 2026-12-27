"""Tests for T08: Payment matching (R-40 to R-45)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import dataclass
from clubadmin.payments import (
    normalize_name, levenshtein_distance,
    _extract_member_ids_from_reference,
    _find_r41_match, _find_r42_match,
    _find_r43_match,
    set_members_for_matching
)


@dataclass
class _BankLine:
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str


def _make_member(member_id, first_name, last_name, birth_date="2000-01-01",
                 street="Test St", zip="5400", city="Baden",
                 email="test@example.ch", iban="",
                 family_id="", status="regular", joined="2020-01-01", left=""):
    return {
        "member_id": member_id,
        "first_name": first_name,
        "last_name": last_name,
        "birth_date": birth_date,
        "street": street,
        "zip": zip,
        "city": city,
        "email": email,
        "iban": iban,
        "family_id": family_id,
        "status": status,
        "joined": joined,
        "left": left,
    }


def _make_bankline(booking_id, date, amount, sender, sender_iban, reference):
    return _BankLine(booking_id, date, amount, sender, sender_iban, reference)


def test_normalize_name():
    assert normalize_name("Stefan Keller") == "stefan keller"
    assert normalize_name("M-2131") == "m"
    assert normalize_name("M 2131") == "m"
    print("PASS test_normalize_name")


def test_levenshtein_distance():
    assert levenshtein_distance("keller", "keller") == 0
    assert levenshtein_distance("keller", "kelller") == 1
    assert levenshtein_distance("keller", "kellerr") == 1
    assert levenshtein_distance("abc", "def") == 3
    print("PASS test_levenshtein_distance")


def test_extract_member_ids_from_reference():
    assert _extract_member_ids_from_reference("M-2131") == ["M2131"]
    assert _extract_member_ids_from_reference("M 8373") == ["M8373"]
    assert _extract_member_ids_from_reference("m6637") == ["M6637"]
    assert _extract_member_ids_from_reference("M7433") == ["M7433"]
    assert _extract_member_ids_from_reference("Beitraege M9894 und M5552") == ["M9894", "M5552"]
    assert _extract_member_ids_from_reference("M-2131 und M-8373") == ["M2131", "M8373"]
    assert _extract_member_ids_from_reference("M12345") == []
    assert _extract_member_ids_from_reference("Beitrag") == []
    print("PASS test_extract_member_ids_from_reference")


def test_r40_single_member_id():
    members = [
        _make_member("M0001", "Peter", "Muster"),
        _make_member("M0002", "Anna", "Schmidt"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "E-Banking", "", "M-0001 Beitrag")
    set_members_for_matching(members)
    mids = _extract_member_ids_from_reference(bl.reference)
    assert mids == ["M0001"], f"Expected [M0001], got {mids}"
    print("PASS test_r40_single_member_id")


def test_r40_no_match():
    members = [
        _make_member("M0001", "Peter", "Muster"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "E-Banking", "", "Beitrag")
    set_members_for_matching(members)
    mids = _extract_member_ids_from_reference(bl.reference)
    assert mids == [], f"Expected [], got {mids}"
    print("PASS test_r40_no_match")


def test_r40_multiple_member_ids():
    members = [
        _make_member("M0001", "Peter", "Muster"),
        _make_member("M0002", "Anna", "Schmidt"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 160.0, "E-Banking", "", "M-0001 und M-0002")
    set_members_for_matching(members)
    mids = _extract_member_ids_from_reference(bl.reference)
    assert len(mids) == 2, f"Expected 2 IDs, got {mids}"
    print("PASS test_r40_multiple_member_ids")


def test_r42_iban_match():
    members = [
        _make_member("M0001", "Peter", "Muster", iban="CH123456789012345678"),
        _make_member("M0002", "Anna", "Schmidt", iban="CH987654321098765432"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "Bank", "CH123456789012345678", "Beitrag")
    set_members_for_matching(members)
    result = _find_r42_match(bl, members)
    assert result is not None
    assert result["member_ids"] == ["M0001"]
    print("PASS test_r42_iban_match")


def test_r42_no_match():
    members = [
        _make_member("M0001", "Peter", "Muster", iban="CH123456789012345678"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "Bank", "CH999999999999999999", "Beitrag")
    set_members_for_matching(members)
    result = _find_r42_match(bl, members)
    assert result is None
    print("PASS test_r42_no_match")


def test_r41_family_keyword():
    members = [
        _make_member("M0001", "Peter", "Muster", family_id="F001"),
        _make_member("M0002", "Anna", "Muster", family_id="F001"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 160.0, "E-Banking", "", "Familie Muster")
    set_members_for_matching(members)
    result = _find_r41_match(bl, members)
    assert result is not None
    assert result["family_id"] == "F001"
    assert set(result["member_ids"]) == {"M0001", "M0002"}
    print("PASS test_r41_family_keyword")


def test_r41_single_family_member():
    members = [
        _make_member("M0001", "Peter", "Muster", family_id="F001"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "E-Banking", "", "Familie Muster")
    set_members_for_matching(members)
    result = _find_r41_match(bl, members)
    assert result is not None
    assert result["member_ids"] == ["M0001"]
    print("PASS test_r41_single_family_member")


def test_r43_levenshtein_match():
    members = [
        _make_member("M0001", "Peter", "Muster"),
        _make_member("M0002", "Hans", "Schmidt"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "Peter Muster", "", "Beitrag Peter Muster")
    set_members_for_matching(members)
    result = _find_r43_match(bl, members)
    assert result is not None
    assert result["member_ids"] == ["M0001"]
    print("PASS test_r43_levenshtein_match")


def test_r43_no_match():
    members = [
        _make_member("M0001", "Peter", "Muster"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "Someone Else", "", "Beitrag Someone Else")
    set_members_for_matching(members)
    result = _find_r43_match(bl, members)
    assert result is None
    print("PASS test_r43_no_match")


def test_r45_multiple_member_ids():
    members = [
        _make_member("M0001", "Peter", "Muster"),
        _make_member("M0002", "Anna", "Schmidt"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 160.0, "E-Banking", "", "M-0001 und M-0002")
    set_members_for_matching(members)
    mids = _extract_member_ids_from_reference(bl.reference)
    assert set(mids) == {"M0001", "M0002"}
    print("PASS test_r45_multiple_member_ids")


def test_r40_reference_contains_member_id():
    members = [
        _make_member("M0001", "Peter", "Muster"),
    ]
    bl = _make_bankline("B001", "2026-01-15", 80.0, "E-Banking", "", "Beitrag 2026 M-0001")
    set_members_for_matching(members)
    mids = _extract_member_ids_from_reference(bl.reference)
    assert mids == ["M0001"], f"Expected [M0001], got {mids}"
    print("PASS test_r40_reference_contains_member_id")


def run_tests():
    test_normalize_name()
    test_levenshtein_distance()
    test_extract_member_ids_from_reference()
    test_r40_single_member_id()
    test_r40_no_match()
    test_r40_multiple_member_ids()
    test_r42_iban_match()
    test_r42_no_match()
    test_r41_family_keyword()
    test_r41_single_family_member()
    test_r43_levenshtein_match()
    test_r43_no_match()
    test_r45_multiple_member_ids()
    test_r40_reference_contains_member_id()
    return True
