"""Tests for T07: Payment matching (R-40 to R-45)."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import BankLine, Member, MatchResult
from clubadmin.matching import (
    match_payments,
    _normalize,
    _extract_member_ids,
    _levenshtein_distance,
    _find_name_match,
)


def make_member(
    member_id, first_name, last_name, birth_date="1990-01-01",
    street="Street", zip_code="1234", city="City",
    email="", iban="", family_id="", status="regular",
    joined="2020-01-01", left=""
):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip_code, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )


def make_bank_line(booking_id, date, amount, sender, sender_iban, reference, is_return=False):
    return BankLine(
        booking_id=booking_id, date=date, amount=amount,
        sender=sender, sender_iban=sender_iban, reference=reference,
        is_return=is_return
    )


class TestNormalize:
    """Tests for _normalize function."""

    def test_basic(self):
        assert _normalize("Hello") == "hello"

    def test_umlauts(self):
        assert _normalize("Müller") == "mueller"
        assert _normalize("Bühler") == "buehler"
        assert _normalize("Schmid") == "schmid"

    def test_accents(self):
        assert _normalize("Chloé") == "chloe"

    def test_non_alpha(self):
        assert _normalize("M0042") == "m"
        assert _normalize("Beitraege M7795 und M4421") == "beitraege m und m"

    def test_spaces(self):
        assert _normalize("  hello  world  ") == "hello world"


class TestExtractMemberIds:
    """Tests for _extract_member_ids function."""

    def test_plain_id(self):
        assert _extract_member_ids("M0042") == ["M0042"]

    def test_space_in_id(self):
        assert _extract_member_ids("M 0042") == ["M0042"]

    def test_dash_in_id(self):
        assert _extract_member_ids("M-0042") == ["M0042"]

    def test_lowercase(self):
        assert _extract_member_ids("m0042") == ["M0042"]

    def test_multiple_ids(self):
        result = _extract_member_ids("Beitraege M7795 und M4421")
        assert result == ["M7795", "M4421"]

    def test_no_match_in_longer_word(self):
        # AM0042 should not match because M is preceded by A
        result = _extract_member_ids("AM0042")
        assert result == []

    def test_id_in_sentence(self):
        result = _extract_member_ids("Mitgliederbeitrag 2026 M 6878")
        assert result == ["M6878"]


class TestLevenshteinDistance:
    """Tests for _levenshtein_distance function."""

    def test_same_string(self):
        assert _levenshtein_distance("hello", "hello") == 0

    def test_empty_string(self):
        assert _levenshtein_distance("", "hello") == 5

    def test_one_char_diff(self):
        assert _levenshtein_distance("cat", "bat") == 1

    def test_two_char_diff(self):
        assert _levenshtein_distance("cat", "dog") == 3


class TestFindNameMatch:
    """Tests for _find_name_match function."""

    def test_exact_match(self):
        assert _find_name_match("john doe", "john doe") is True

    def test_one_char_diff(self):
        assert _find_name_match("john doe", "jonn doe") is True

    def test_two_char_diff(self):
        assert _find_name_match("john doe", "jann dxe") is True

    def test_three_char_diff(self):
        assert _find_name_match("john doe", "jnn dx") is False

    def test_in_sentence(self):
        assert _find_name_match("john doe", "payment from john doe today") is True


class TestR40MemberNumber:
    """Tests for R-40: Member number in reference."""

    def test_single_member_id(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M0042")
        results = match_payments([bl], members)
        assert len(results) == 1
        assert results[0].rule_applied == "R-40"
        assert results[0].matched_member_id == "M0042"

    def test_member_id_with_space(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M 0042")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-40"
        assert results[0].matched_member_id == "M0042"

    def test_member_id_with_dash(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M-0042")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-40"
        assert results[0].matched_member_id == "M0042"

    def test_lowercase_member_id(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "m0042")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-40"

    def test_unknown_member_id(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M9999")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-44"

    def test_multiple_member_ids(self):
        members = [
            make_member("M0042", "John", "Doe"),
            make_member("M0043", "Jane", "Doe"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M0042 M0043")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-45"
        assert results[0].member_ids == ["M0042", "M0043"]


class TestR41Family:
    """Tests for R-41: Family matching."""

    def test_family_keyword_with_last_name(self):
        members = [
            make_member("M0001", "John", "Schmid", family_id="F001"),
            make_member("M0002", "Jane", "Schmid", family_id="F001"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 200.0, "Test", "", "Familie Schmid")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-41"
        # Should match the first member in member_id order
        assert results[0].matched_member_id == "M0001"

    def test_family_keyword_lowercase(self):
        members = [
            make_member("M0001", "John", "Schmid", family_id="F001"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "familie schmid")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-41"

    def test_family_keyword_english(self):
        members = [
            make_member("M0001", "John", "Schmid", family_id="F001"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "family schmid")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-41"

    def test_family_keyword_short(self):
        members = [
            make_member("M0001", "John", "Schmid", family_id="F001"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "fam schmid")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-41"


class TestR42Iban:
    """Tests for R-42: IBAN matching."""

    def test_iban_match(self):
        members = [make_member("M0042", "John", "Doe", iban="CH9300762011623852957")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "CH9300762011623852957", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-42"
        assert results[0].matched_member_id == "M0042"

    def test_iban_with_spaces(self):
        members = [make_member("M0042", "John", "Doe", iban="CH93 0076 2011 6238 5295 7")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "CH93 0076 2011 6238 5295 7", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-42"

    def test_iban_no_match(self):
        members = [make_member("M0042", "John", "Doe", iban="CH9300762011623852957")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "CH0000000000000000000", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-44"


class TestR43Name:
    """Tests for R-43: Name matching."""

    def test_name_match(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "John Doe", "", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-43"
        assert results[0].matched_member_id == "M0042"

    def test_name_match_reverse(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Doe John", "", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-43"

    def test_name_match_with_typo(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "John Do", "", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-43"

    def test_no_name_match(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Unknown Person", "", "")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-44"


class TestR44Unmatched:
    """Tests for R-44: Unmatched payments."""

    def test_no_match(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Unknown", "", "No match here")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-44"
        assert results[0].matched_member_id is None


class TestR45MultipleMembers:
    """Tests for R-45: Several member IDs in reference."""

    def test_two_member_ids(self):
        members = [
            make_member("M0042", "John", "Doe"),
            make_member("M0043", "Jane", "Doe"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 200.0, "Test", "", "M0042 M0043")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-45"
        assert results[0].member_ids == ["M0042", "M0043"]

    def test_multiple_ids_order_preserved(self):
        members = [
            make_member("M0042", "John", "Doe"),
            make_member("M0043", "Jane", "Doe"),
            make_member("M0044", "Bob", "Doe"),
        ]
        bl = make_bank_line("B001", "2026-01-01", 300.0, "Test", "", "M0043 M0042 M0044")
        results = match_payments([bl], members)
        assert results[0].rule_applied == "R-45"
        assert results[0].member_ids == ["M0043", "M0042", "M0044"]


class TestProcessingOrder:
    """Tests for bank line processing order."""

    def test_sorted_by_date_then_booking_id(self):
        members = [make_member("M0042", "John", "Doe")]
        bl1 = make_bank_line("B002", "2026-01-02", 100.0, "Test", "", "M0042")
        bl2 = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M0042")
        bl3 = make_bank_line("B001", "2026-01-02", 100.0, "Test", "", "M0042")
        results = match_payments([bl1, bl2, bl3], members)
        assert results[0].booking_id == "B001"  # 2026-01-01
        assert results[1].booking_id == "B001"  # 2026-01-02
        assert results[2].booking_id == "B002"  # 2026-01-02


class TestReturnsSkipped:
    """Tests that returns are skipped."""

    def test_return_skipped(self):
        members = [make_member("M0042", "John", "Doe")]
        bl_return = make_bank_line("B001", "2026-01-01", -100.0, "Test", "", "RETURN B000")
        results = match_payments([bl_return], members)
        assert len(results) == 0

    def test_is_return_skipped(self):
        members = [make_member("M0042", "John", "Doe")]
        bl = make_bank_line("B001", "2026-01-01", 100.0, "Test", "", "M0042", is_return=True)
        results = match_payments([bl], members)
        assert len(results) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
