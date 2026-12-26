#!/usr/bin/env python3
"""Tests for C21: R-39 Donation detection before payment matching."""

import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.matching import (
    match_payments, _normalise, _is_donation,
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


def test_is_donation_spende_in_reference():
    """R-39: 'spende' in normalised reference triggers donation."""
    assert _is_donation("Danke Spende", "") is True
    assert _is_donation("spende", "") is True
    assert _is_donation("SPENDE", "") is True


def test_is_donation_donation_in_reference():
    """R-39: 'donation' in normalised reference triggers donation."""
    assert _is_donation("Donation youth team", "") is True
    assert _is_donation("donation", "") is True
    assert _is_donation("DONATION", "") is True


def test_is_donation_spende_in_sender():
    """R-39: 'spende' in normalised sender triggers donation."""
    assert _is_donation("", "Spende") is True
    assert _is_donation("", "SPENDE") is True


def test_is_donation_donation_in_sender():
    """R-39: 'donation' in normalised sender triggers donation."""
    assert _is_donation("", "Donation") is True
    assert _is_donation("", "donation") is True


def test_is_donation_no_match():
    """R-39: No 'spende' or 'donation' means not a donation."""
    assert _is_donation("Mitgliederbeitrag M0042", "") is False
    assert _is_donation("Beitrag", "John Doe") is False
    assert _is_donation("", "") is False


def test_is_donation_spended_is_not_donation():
    """R-39: 'spended' should not match 'spende' as a word."""
    assert _is_donation("spended", "") is False


def test_is_donation_word_boundary():
    """R-39: 'spende' must be a separate word after normalisation."""
    assert _is_donation("spenden", "") is False


def test_full_donation_detection():
    """Full test: donation payment is tracked in donations, not matched."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-01",
            amount=50.0,
            sender="",
            sender_iban="",
            reference="Donation for the club",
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

    assert len(data["donations"]) == 1
    assert data["donations"][0]["booking_id"] == "B001"
    assert data["donations"][0]["amount"] == 50.0
    assert data["donations"][0]["sender"] == ""
    assert data["donations"][0]["date"] == "2026-01-01"
    assert len(data["allocations"]) == 0
    assert len(data["unmatched_payments"]) == 0
    assert len(data["credits"]) == 0


def test_donation_with_member_id_in_reference():
    """R-39: A donation with a member id in reference is still a donation."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]
    bank_lines = [
        BankLine(
            booking_id="B001",
            date="2026-01-01",
            amount=20.0,
            sender="Werner Marti",
            sender_iban="",
            reference="Donation youth team M8042",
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

    assert len(data["donations"]) == 1
    assert data["donations"][0]["booking_id"] == "B001"
    assert data["donations"][0]["sender"] == "Werner Marti"
    assert len(data["allocations"]) == 0


def test_regular_payment_still_works():
    """Ensure regular payments still match normally."""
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

    assert len(data["donations"]) == 0
    assert len(data["allocations"]) >= 1


def test_donation_before_regular_matching():
    """R-39: Donation check is applied before R-40 matching."""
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
            reference="M0042 Spende",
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

    assert len(data["donations"]) == 1
    assert len(data["allocations"]) == 0


def test_normalise_basic():
    assert _normalise("Hello World") == "hello world"
    assert _normalise("TEST") == "test"
    assert _normalise("") == ""


def test_normalise_umlauts():
    assert _normalise("Müller") == "mueller"
    assert _normalise("Bösch") == "boesch"
    assert _normalise("Keller") == "keller"
    assert _normalise("Straße") == "strasse"


def test_normalise_accents():
    assert _normalise("Chloe") == "chloe"


def test_normalise_special_chars():
    assert _normalise("aeoess") == "aeoess"


def test_normalise_combined():
    assert _normalise("  Hello   World  ") == "hello world"


def test_full_donation_multiple():
    """Test multiple donations in one batch."""
    members = [
        _make_member("M0042", "John", "Doe"),
    ]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=20.0,
                 sender="Werner Marti", sender_iban="",
                 reference="Donation youth team M8042", is_return=False),
        BankLine(booking_id="B002", date="2026-01-02", amount=33.0,
                 sender="Spende", sender_iban="",
                 reference="Danke", is_return=False),
        BankLine(booking_id="B003", date="2026-01-03", amount=100.0,
                 sender="Spende", sender_iban="",
                 reference="Danke", is_return=False),
        BankLine(booking_id="B004", date="2026-01-04", amount=50.0,
                 sender="Olivia Suter", sender_iban="",
                 reference="Donation youth team M8449", is_return=False),
        BankLine(booking_id="B005", date="2026-01-05", amount=60.0,
                 sender="Regular Member", sender_iban="",
                 reference="M0042", is_return=False),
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

    assert len(data["donations"]) == 4
    donation_ids = {d["booking_id"] for d in data["donations"]}
    assert donation_ids == {"B001", "B002", "B003", "B004"}
    assert len(data["unmatched_payments"]) == 0
    assert len(data["allocations"]) >= 1


def test_negative_amount_not_donation():
    """Negative bank lines are not treated as donations."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=-20.0,
                 sender="", sender_iban="",
                 reference="RETURN B002", is_return=False),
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
    assert len(data["donations"]) == 0


def test_camt_return_not_donation():
    """CAMT entries with is_return=True are not treated as donations."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=20.0,
                 sender="Spende", sender_iban="",
                 reference="Donation", is_return=True),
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
    assert len(data["donations"]) == 0


if __name__ == "__main__":
    import traceback

    tests = [
        test_is_donation_spende_in_reference,
        test_is_donation_donation_in_reference,
        test_is_donation_spende_in_sender,
        test_is_donation_donation_in_sender,
        test_is_donation_no_match,
        test_is_donation_spended_is_not_donation,
        test_is_donation_word_boundary,
        test_full_donation_detection,
        test_donation_with_member_id_in_reference,
        test_regular_payment_still_works,
        test_donation_before_regular_matching,
        test_normalise_basic,
        test_normalise_umlauts,
        test_normalise_accents,
        test_normalise_special_chars,
        test_normalise_combined,
        test_full_donation_multiple,
        test_negative_amount_not_donation,
        test_camt_return_not_donation,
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
