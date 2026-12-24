"""QA Tests for payment matching rules (R-40 to R-45) not covered by existing tests."""
import os
import sys
import tempfile
import csv

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.data_types import Member, Config, BankLine, OpenItem
from clubadmin.payments import (
    normalize_reference,
    extract_member_ids_from_reference,
    _match_payment_to_member_with_rule,
)


def create_config(year=2026, today="2026-12-15", family_cap=260.0):
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=family_cap,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(member_id, first_name, last_name, birth_date="1990-01-01", email="", iban="", family_id="", status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street="Test St 1", zip="4000", city="Basel",
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left,
    )


class TestR40MemberNumber:
    """Tests for R-40: Member number matching."""

    def test_r40_exact_member_id(self):
        members = [create_member("M0001", "Alice", "Test", email="alice@example.ch")]
        config = create_config()
        bank_line = BankLine("B001", "2026-01-15", 100.0, "", "", "M0001", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-40"

    def test_r40_member_id_with_space(self):
        members = [create_member("M0042", "Bob", "Test")]
        config = create_config()
        bank_line = BankLine("B002", "2026-01-15", 50.0, "", "", "M 0042", False)
        open_items = [OpenItem("M0042", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0042"
        assert rule == "R-40"

    def test_r40_member_id_with_dash(self):
        members = [create_member("M0042", "Bob", "Test")]
        config = create_config()
        bank_line = BankLine("B003", "2026-01-15", 50.0, "", "", "m-0042", False)
        open_items = [OpenItem("M0042", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0042"
        assert rule == "R-40"

    def test_r40_case_insensitive(self):
        members = [create_member("M0001", "Alice", "Test")]
        config = create_config()
        bank_line = BankLine("B004", "2026-01-15", 50.0, "", "", "m0001", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-40"

    def test_r40_member_id_not_in_longer_word(self):
        members = [create_member("M0001", "Alice", "Test")]
        config = create_config()
        bank_line = BankLine("B005", "2026-01-15", 50.0, "", "", "M0001X", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        # Should NOT match via R-40 since M0001X is not a valid member id
        if result is not None:
            member_id, rule, _ = result
            assert rule != "R-40" or member_id != "M0001"

    def test_r40_multiple_member_ids(self):
        members = [
            create_member("M0001", "Alice", "Test"),
            create_member("M0002", "Bob", "Test"),
        ]
        config = create_config()
        bank_line = BankLine("B006", "2026-01-15", 200.0, "", "", "M0001 M0002", False)
        open_items = [
            OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0),
            OpenItem("M0002", 2026, "fee", "2026-01-01", 120.0, 120.0),
        ]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        # Multiple member ids should trigger R-45, not R-40
        if result is not None:
            member_id, rule, _ = result
            assert rule != "R-40"


class TestR41Family:
    """Tests for R-41: Family matching."""

    def test_r41_family_payment(self):
        members = [create_member("M0001", "Hans", "Mueller", family_id="F001", email="")]
        config = create_config()
        bank_line = BankLine("B010", "2026-01-15", 200.0, "", "", "familie mueller", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-41"

    def test_r41_family_payment_english(self):
        members = [create_member("M0001", "Hans", "Meyer", family_id="F001", email="")]
        config = create_config()
        bank_line = BankLine("B011", "2026-01-15", 200.0, "", "", "family meyer", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-41"

    def test_r41_family_payment_fam(self):
        members = [create_member("M0001", "Hans", "Schmidt", family_id="F001", email="")]
        config = create_config()
        bank_line = BankLine("B012", "2026-01-15", 200.0, "", "", "fam schmidt", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-41"


class TestR42IBAN:
    """Tests for R-42: IBAN matching."""

    def test_r42_iban_match(self):
        members = [create_member("M0001", "Alice", "Test", iban="CH9300762011623852957")]
        config = create_config()
        bank_line = BankLine("B020", "2026-01-15", 100.0, "Alice", "CH9300762011623852957", "", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-42"

    def test_r42_iban_no_match(self):
        members = [create_member("M0001", "Alice", "Test", iban="CH1234567890")]
        config = create_config()
        bank_line = BankLine("B021", "2026-01-15", 100.0, "Alice", "CH0000000000000000000", "", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is None


class TestR43Name:
    """Tests for R-43: Name matching."""

    def test_r43_name_match(self):
        members = [create_member("M0001", "Hans", "Meyer")]
        config = create_config()
        bank_line = BankLine("B030", "2026-01-15", 100.0, "Hans Meyer", "", "", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert member_id == "M0001"
        assert rule == "R-43"


class TestR44Unmatched:
    """Tests for R-44: Unmatched payments."""

    def test_r44_no_match(self):
        members = [create_member("M0001", "Alice", "Test")]
        config = create_config()
        bank_line = BankLine("B040", "2026-01-15", 100.0, "Unknown", "", "random reference", False)
        open_items = [OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0)]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is None


class TestR45SeveralMembers:
    """Tests for R-45: Several member ids in reference."""

    def test_r45_multiple_ids(self):
        members = [
            create_member("M0001", "Alice", "Test"),
            create_member("M0002", "Bob", "Test"),
        ]
        config = create_config()
        bank_line = BankLine("B050", "2026-01-15", 200.0, "", "", "M0001 M0002", False)
        open_items = [
            OpenItem("M0001", 2026, "fee", "2026-01-01", 120.0, 120.0),
            OpenItem("M0002", 2026, "fee", "2026-01-01", 120.0, 120.0),
        ]
        result = _match_payment_to_member_with_rule(bank_line, members, open_items, config)
        assert result is not None
        member_id, rule, _ = result
        assert rule == "R-45"


class TestNormalizeReference:
    """Tests for normalize_reference function."""

    def test_normalize_reference_basic(self):
        ref = normalize_reference("Hello World!")
        assert "hello" in ref
        assert "world" in ref
        assert "!" not in ref

    def test_normalize_reference_umlauts(self):
        ref = normalize_reference("Muller")
        assert "mueller" in ref

    def test_normalize_reference_spaces(self):
        ref = normalize_reference("  hello   world  ")
        assert ref == "hello world"


class TestExtractMemberIds:
    """Tests for extract_member_ids_from_reference."""

    def test_extract_single_id(self):
        ids = extract_member_ids_from_reference("M0001")
        assert ids == ["M0001"]

    def test_extract_multiple_ids(self):
        ids = extract_member_ids_from_reference("M0001 M0002")
        assert "M0001" in ids
        assert "M0002" in ids

    def test_extract_with_spaces(self):
        ids = extract_member_ids_from_reference("M 0001")
        assert "M0001" in ids

    def test_extract_with_dashes(self):
        ids = extract_member_ids_from_reference("m-0001")
        assert "M0001" in ids


def run_test():
    """Run all QA tests for payment matching."""
    test_classes = [
        TestR40MemberNumber,
        TestR41Family,
        TestR42IBAN,
        TestR43Name,
        TestR44Unmatched,
        TestR45SeveralMembers,
        TestNormalizeReference,
        TestExtractMemberIds,
    ]
    
    passed = 0
    failed = 0
    for cls in test_classes:
        instance = cls()
        for name in dir(instance):
            if name.startswith("test_"):
                try:
                    getattr(instance, name)()
                    print(f"PASS: {cls.__name__}.{name}")
                    passed += 1
                except Exception as e:
                    print(f"FAIL: {cls.__name__}.{name} - {e}")
                    failed += 1
    
    print(f"\nRESULT passed={passed} failed={failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
