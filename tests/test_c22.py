#!/usr/bin/env python3
"""Tests for C22: F-25 Donations output file.

Tests that donations.csv is written correctly with columns:
booking_id, date, amount, sender in processing order (date, then booking_id).
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.matching import _is_donation, _normalise
from club_admin.datatypes import Member, BankLine, OpenItem
import pandas as pd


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


def test_donations_csv_columns():
    """F-25: donations.csv has the correct columns."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test Sender", sender_iban="",
                 reference="Donation for the club", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import write_donations
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    df = pd.read_csv(output_file)
    
    expected_columns = ["booking_id", "date", "amount", "sender"]
    assert list(df.columns) == expected_columns, f"Expected columns {expected_columns}, got {list(df.columns)}"


def test_donations_csv_content():
    """F-25: donations.csv contains correct data."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test Sender", sender_iban="",
                 reference="Donation for the club", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import write_donations
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    df = pd.read_csv(output_file)
    
    assert len(df) == 1
    assert df.iloc[0]["booking_id"] == "B001"
    assert df.iloc[0]["date"] == "2026-01-01"
    assert df.iloc[0]["amount"] == 50.00
    assert df.iloc[0]["sender"] == "Test Sender"


def test_donations_processing_order():
    """F-25: Donations are written in processing order (date, then booking_id)."""
    members = [_make_member("M0042", "John", "Doe")]
    # Bank lines already sorted by date, then booking_id
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=10.0,
                 sender="Sender1", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-01-01", amount=20.0,
                 sender="Sender2", sender_iban="",
                 reference="Spende", is_return=False),
        BankLine(booking_id="B003", date="2026-03-01", amount=30.0,
                 sender="Sender3", sender_iban="",
                 reference="Spende", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import write_donations
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    df = pd.read_csv(output_file)
    
    # Processing order: date ascending, then booking_id ascending
    # B001 (2026-01-01), B002 (2026-01-01), B003 (2026-03-01)
    assert len(df) == 3
    assert df.iloc[0]["booking_id"] == "B001"
    assert df.iloc[0]["date"] == "2026-01-01"
    assert df.iloc[1]["booking_id"] == "B002"
    assert df.iloc[1]["date"] == "2026-01-01"
    assert df.iloc[2]["booking_id"] == "B003"
    assert df.iloc[2]["date"] == "2026-03-01"


def test_donations_amount_format():
    """F-25: Amounts in donations.csv have exactly 2 decimal places."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=100.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-01-02", amount=33.0,
                 sender="Test", sender_iban="",
                 reference="Spende", is_return=False),
        BankLine(booking_id="B003", date="2026-01-03", amount=7.5,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import write_donations
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    
    with open(output_file, "r") as f:
        content = f.read()
    
    # Check that amounts have exactly 2 decimal places
    lines = content.strip().split("\n")
    for line in lines[1:]:  # Skip header
        parts = line.split(",")
        amount_str = parts[2]
        assert "." in amount_str, f"Amount {amount_str} has no decimal point"
        decimal_part = amount_str.split(".")[1]
        assert len(decimal_part) == 2, f"Amount {amount_str} does not have exactly 2 decimal places"


def test_donations_dont_appear_in_unmatched():
    """Donations should not appear in unmatched_payments."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    assert len(data.get("unmatched_payments", [])) == 0


def test_donations_dont_create_allocations():
    """Donations should not create any allocations."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    # Filter out R-47 allocations (from credits) - only count actual payment allocations
    payment_allocations = [a for a in data.get("allocations", []) if a.get("rule") != "R-47"]
    assert len(payment_allocations) == 0


def test_donations_dont_create_credits():
    """Donations should not create credits."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="Donation", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    assert len(data["credits"]) == 0


def test_empty_donations():
    """When there are no donations, an empty CSV with headers should be written."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Test", sender_iban="",
                 reference="M0042", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    from club_admin.payments import write_donations
    write_donations(data)

    output_file = os.path.join(data["output_dirs"]["output_dir"], "donations.csv")
    
    with open(output_file, "r") as f:
        content = f.read()
    
    # Should have header only
    lines = content.strip().split("\n")
    assert len(lines) == 1
    assert lines[0] == "booking_id,date,amount,sender"


def test_donation_with_spende_in_sender():
    """Donations can be detected by 'spende' in the sender field."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=25.0,
                 sender="Spende Verein", sender_iban="",
                 reference="", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    assert data["donations"][0]["booking_id"] == "B001"
    assert data["donations"][0]["amount"] == 25.0
    assert data["donations"][0]["sender"] == "Spende Verein"


def test_donation_with_donation_in_reference():
    """Donations can be detected by 'donation' in the reference field."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=75.0,
                 sender="John Doe", sender_iban="",
                 reference="Monthly donation for club", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    assert data["donations"][0]["booking_id"] == "B001"
    assert data["donations"][0]["amount"] == 75.0


def test_mixed_donations_and_regular_payments():
    """Test that both donations and regular payments are handled correctly."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=50.0,
                 sender="Donor", sender_iban="",
                 reference="Donation", is_return=False),
        BankLine(booking_id="B002", date="2026-01-02", amount=100.0,
                 sender="Member", sender_iban="",
                 reference="M0042", is_return=False),
        BankLine(booking_id="B003", date="2026-01-03", amount=30.0,
                 sender="Another", sender_iban="",
                 reference="Spende", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    # B001 and B003 are donations, B002 is a regular payment
    assert len(data["donations"]) == 2
    donation_ids = {d["booking_id"] for d in data["donations"]}
    assert donation_ids == {"B001", "B003"}
    
    # B002 should have allocations (not matched to member since no open items, but still processed)
    # Actually, with no open items, B002 would become a credit
    assert len(data["credits"]) >= 1


def test_donation_with_member_id_in_reference():
    """A donation with a member ID in reference is still a donation, not matched."""
    members = [_make_member("M0042", "John", "Doe")]
    bank_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=20.0,
                 sender="Werner Marti", sender_iban="",
                 reference="Donation youth team M8042", is_return=False),
    ]
    open_items = []
    config = {"year": 2026, "today": "2026-12-15"}

    data = {
        "bank_lines": bank_lines,
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 1
    assert data["donations"][0]["booking_id"] == "B001"
    assert data["donations"][0]["sender"] == "Werner Marti"
    # No allocations since it's a donation
    payment_allocations = [a for a in data.get("allocations", []) if a.get("rule") != "R-47"]
    assert len(payment_allocations) == 0


def test_negative_amount_not_donation():
    """Negative bank lines (returns) should not be treated as donations."""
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
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 0


def test_camt_return_not_donation():
    """CAMT entries with is_return=True should not be treated as donations."""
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
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }

    from club_admin.matching import match_payments
    match_payments(data)

    assert len(data["donations"]) == 0


if __name__ == "__main__":
    import traceback

    tests = [
        test_donations_csv_columns,
        test_donations_csv_content,
        test_donations_processing_order,
        test_donations_amount_format,
        test_donations_dont_appear_in_unmatched,
        test_donations_dont_create_allocations,
        test_donations_dont_create_credits,
        test_empty_donations,
        test_donation_with_spende_in_sender,
        test_donation_with_donation_in_reference,
        test_mixed_donations_and_regular_payments,
        test_donation_with_member_id_in_reference,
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
