"""Tests for C21: Detect donations in bank payments (R-39, F-25)."""
import os
import sys
import csv
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import dataclass
from clubadmin.payments import _is_donation, normalize_name


def _make_bankline(booking_id, date, amount, sender, sender_iban, reference, is_return=False):
    return BankLine(booking_id, date, amount, sender, sender_iban, reference, is_return)


@dataclass
class BankLine:
    booking_id: str
    date: str
    amount: float
    sender: str
    sender_iban: str
    reference: str
    is_return: bool = False


def test_is_donation_spende_in_reference():
    """Test that reference containing 'spende' is detected as donation."""
    bl = _make_bankline('B001', '2026-01-15', 50.0, 'Someone', '', 'Danke Spende')
    assert _is_donation(bl), "Reference containing 'spende' should be a donation"
    print("PASS test_is_donation_spende_in_reference")


def test_is_donation_donation_in_reference():
    """Test that reference containing 'donation' is detected as donation."""
    bl = _make_bankline('B002', '2026-01-15', 100.0, 'Someone', '', 'Donation for club')
    assert _is_donation(bl), "Reference containing 'donation' should be a donation"
    print("PASS test_is_donation_donation_in_reference")


def test_is_donation_spende_in_sender():
    """Test that sender containing 'spende' is detected as donation."""
    bl = _make_bankline('B003', '2026-01-15', 33.0, 'Spende', '', 'Danke')
    assert _is_donation(bl), "Sender containing 'spende' should be a donation"
    print("PASS test_is_donation_spende_in_sender")


def test_is_donation_donation_in_sender():
    """Test that sender containing 'donation' is detected as donation."""
    bl = _make_bankline('B004', '2026-01-15', 50.0, 'Donation', '', 'Thank you')
    assert _is_donation(bl), "Sender containing 'donation' should be a donation"
    print("PASS test_is_donation_donation_in_sender")


def test_is_donation_not_donation():
    """Test that normal payments are not detected as donations."""
    bl = _make_bankline('B005', '2026-01-15', 120.0, 'John Doe', '', 'Beitrag 2026')
    assert not _is_donation(bl), "Normal payment should not be a donation"
    print("PASS test_is_donation_not_donation")


def test_is_donation_case_insensitive():
    """Test that donation detection is case-insensitive."""
    bl1 = _make_bankline('B006', '2026-01-15', 50.0, 'SPENDE', '', 'DANKE')
    assert _is_donation(bl1), "Uppercase 'SPENDE' should be a donation"
    bl2 = _make_bankline('B007', '2026-01-15', 50.0, 'Spende', '', 'DankEs')
    assert _is_donation(bl2), "Mixed case 'Spende' should be a donation"
    bl3 = _make_bankline('B008', '2026-01-15', 50.0, 'John', '', 'donATION')
    assert _is_donation(bl3), "Mixed case 'donATION' should be a donation"
    print("PASS test_is_donation_case_insensitive")


def test_is_donation_positive_amount_only():
    """Test that only positive amounts are considered donations."""
    bl = _make_bankline('B009', '2026-01-15', -50.0, 'Spende', '', 'Refund')
    assert not _is_donation(bl), "Negative amount should not be a donation"
    print("PASS test_is_donation_positive_amount_only")


def test_is_donation_reference_contains_spende():
    """Test reference with 'spende' as part of a word."""
    bl = _make_bankline('B010', '2026-01-15', 50.0, 'Someone', '', 'spende club')
    assert _is_donation(bl), "Reference containing 'spende' should be a donation"
    print("PASS test_is_donation_reference_contains_spende")


def test_is_donation_reference_contains_donation():
    """Test reference with 'donation' as part of a word."""
    bl = _make_bankline('B011', '2026-01-15', 50.0, 'Someone', '', 'donation club')
    assert _is_donation(bl), "Reference containing 'donation' should be a donation"
    print("PASS test_is_donation_reference_contains_donation")


def test_is_donation_zero_amount():
    """Test that zero amount is not a donation."""
    bl = _make_bankline('B012', '2026-01-15', 0.0, 'Spende', '', 'Zero')
    assert not _is_donation(bl), "Zero amount should not be a donation"
    print("PASS test_is_donation_zero_amount")


def test_is_donation_return_not_donation():
    """Test that returns are not considered donations even with spende."""
    bl = _make_bankline('B013', '2026-01-15', -50.0, 'Spende', '', 'Refund', is_return=True)
    assert not _is_donation(bl), "Return should not be a donation"
    print("PASS test_is_donation_return_not_donation")


def run_tests():
    test_is_donation_spende_in_reference()
    test_is_donation_donation_in_reference()
    test_is_donation_spende_in_sender()
    test_is_donation_donation_in_sender()
    test_is_donation_not_donation()
    test_is_donation_case_insensitive()
    test_is_donation_positive_amount_only()
    test_is_donation_reference_contains_spende()
    test_is_donation_reference_contains_donation()
    test_is_donation_zero_amount()
    test_is_donation_return_not_donation()
    return True


if __name__ == "__main__":
    run_tests()
