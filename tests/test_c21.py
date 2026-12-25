"""Tests for C21: Detect donations in payment matching (R-39)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from club_admin.models import (
    Member, OpenItem, BankLine, Config, Donation, Allocation
)
from club_admin.payments import (
    process_payments, round_amount, normalize, is_donation, extract_member_ids
)


def test_r39_donation_basic():
    """Test R-39: A payment with 'spende' or 'donation' in reference is a donation."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0, sender="",
                 sender_iban="", reference="Spende"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # Donation: no allocations created, donation recorded, item not paid
    assert len(allocations) == 0, f"Expected 0 allocations, got {len(allocations)}"
    assert len(donations) == 1, f"Expected 1 donation, got {len(donations)}"
    assert donations[0].booking_id == "B001"
    assert donations[0].amount == 120.0
    assert items[0].amount_open == 120.0, "Donation should not pay items"


def test_r39_donation_with_member_id():
    """Test R-39: A donation with a member ID in reference is still a donation."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=50.0, sender="",
                 sender_iban="", reference="Donation youth team M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # Should be detected as donation, not as R-40 member ID match
    assert len(allocations) == 0, f"Expected 0 allocations, got {len(allocations)}"
    assert len(donations) == 1
    assert donations[0].amount == 50.0
    assert items[0].amount_open == 120.0, "Donation should not pay items"


def test_r39_donation_with_member_name():
    """Test R-39: A donation with a member's name in reference is still a donation."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=30.0,
                 sender="", sender_iban="", reference="Spende fuer John Doe"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # Should be detected as donation, not as R-43 name match
    assert len(allocations) == 0, f"Expected 0 allocations, got {len(allocations)}"
    assert len(donations) == 1
    assert donations[0].amount == 30.0
    assert items[0].amount_open == 120.0, "Donation should not pay items"


def test_r39_donation_in_sender():
    """Test R-39: A donation detected by sender name."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=100.0,
                 sender="Spende", sender_iban="", reference=""),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    assert len(allocations) == 0
    assert len(donations) == 1
    assert donations[0].sender == "Spende"


def test_r39_donation_before_matching_rules():
    """Test R-39: Donation check happens before R-40, R-41, R-42, R-43."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main", zip="1234",
               city="City", email="john@test.com", iban="CH9300762011623852957",
               family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    # This payment has member ID (R-40), IBAN (R-42), and "donation" keyword
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0,
                 sender="John Doe", sender_iban="CH93 00762 01162 38529 57",
                 reference="M0001 Donation"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # Should be donation, not R-40 or R-42
    assert len(allocations) == 0, f"Expected 0 allocations, got {len(allocations)}"
    assert len(donations) == 1
    assert items[0].amount_open == 120.0, "Donation should not pay items"


def test_r39_normal_payment_not_donation():
    """Test R-39: Normal payment without donation keyword is not a donation."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=120.0,
                 sender="John Doe", sender_iban="", reference="M0001"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # Should be R-40, not a donation
    assert len(allocations) == 1
    assert allocations[0].rule == "R-40"
    assert len(donations) == 0
    assert items[0].amount_open == 0.0


def test_r39_is_donation_function():
    """Test is_donation function directly."""
    # German "Spende" as word
    assert is_donation("Spende", "") == True
    assert is_donation("", "Spende") == True
    assert is_donation("Meine Spende", "") == True
    assert is_donation("", "Vielen Dank Spende") == True

    # English "donation" as word
    assert is_donation("Donation", "") == True
    assert is_donation("", "Donation") == True
    assert is_donation("My Donation", "") == True
    assert is_donation("", "Thank you Donation") == True

    # Not a word boundary
    assert is_donation("M0001 Spender", "") == False  # 'spende' not a word in 'spende'
    assert is_donation("M0001 Spenden", "") == False  # 'spende' not a word in 'spenden'

    # Not a donation
    assert is_donation("M0001 M0002", "Beitrag") == False
    assert is_donation("Beitrag", "") == False
    assert is_donation("", "Mitgliedsbeitrag") == False


def test_r39_multiple_donations():
    """Test R-39: Multiple donations in processing order."""
    members = [Member(
        member_id="M0001", first_name="John", last_name="Doe", birth_date="1990-01-01",
        street="123 Main", zip="1234", city="City", email="john@test.com",
        iban="", family_id="", status="regular", joined="2020-01-01", left="")
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=20.0, sender="",
                 sender_iban="", reference="Spende"),
        BankLine(booking_id="B002", date="2026-02-15", amount=30.0, sender="",
                 sender_iban="", reference="Donation"),
        BankLine(booking_id="B003", date="2026-03-15", amount=50.0, sender="",
                 sender_iban="", reference="Spende"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    assert len(allocations) == 0
    assert len(donations) == 3
    # Check processing order (by date, then booking_id)
    assert donations[0].booking_id == "B001"
    assert donations[0].amount == 20.0
    assert donations[1].booking_id == "B002"
    assert donations[1].amount == 30.0
    assert donations[2].booking_id == "B003"
    assert donations[2].amount == 50.0
    assert items[0].amount_open == 120.0


def test_r39_mixed_donations_and_payments():
    """Test R-39: Mixed donations and regular payments."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main", zip="1234",
               city="City", email="john@test.com", iban="", family_id="",
               status="regular", joined="2020-01-01", left=""),
    ]
    items = [
        OpenItem(member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                 amount_original=120.0, amount_open=120.0),
    ]
    lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=20.0, sender="",
                 sender_iban="", reference="Spende"),
        BankLine(booking_id="B002", date="2026-02-15", amount=120.0, sender="",
                 sender_iban="", reference="M0001"),
        BankLine(booking_id="B003", date="2026-03-15", amount=50.0, sender="",
                 sender_iban="", reference="Donation"),
    ]
    config = Config(
        year=2026, today="2026-12-15",
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80,
              "honorary": 0, "passive": 0},
        family_cap=260, due_date="2026-03-31", collection_date="2027-01-15",
        creditor={"name": "SC", "iban": "CH", "creditor_id": "CH"},
        return_fee=5, reminder_fees={"1": 0, "2": 10, "3": 20}
    )

    allocations, unmatched, donations, all_donations = process_payments(
        lines, items, members, config
    )

    # B001 is donation (20.0), B002 is R-40 (120.0), B003 is donation (50.0)
    assert len(allocations) == 1
    assert allocations[0].rule == "R-40"
    assert allocations[0].amount == 120.0
    assert len(donations) == 2
    assert donations[0].booking_id == "B001"
    assert donations[0].amount == 20.0
    assert donations[1].booking_id == "B003"
    assert donations[1].amount == 50.0
    assert items[0].amount_open == 0.0  # Fee fully paid by B002


def run_test():
    """Run all tests and return (success, reason)."""
    test_r39_donation_basic()
    test_r39_donation_with_member_id()
    test_r39_donation_with_member_name()
    test_r39_donation_in_sender()
    test_r39_donation_before_matching_rules()
    test_r39_normal_payment_not_donation()
    test_r39_is_donation_function()
    test_r39_multiple_donations()
    test_r39_mixed_donations_and_payments()
    return True, "9 tests passed"


if __name__ == "__main__":
    success, reason = run_test()
    print(f"{reason}")
    sys.exit(0 if success else 1)
