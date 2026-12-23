"""Interface tests for all kasse modules. Run with: python tests/test_interfaces.py"""

import sys
import os
from datetime import date

# Ensure we can import kasse from the repository root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all modules and public functions
from kasse.models import Member, BankPayment, MemberOwe, MatchResult, ReminderLetter
from kasse.storage import read_members, read_bank
from kasse.fees import compute_member_fee, compute_family_cap, compute_all_fees
from kasse.matching import match_payment, process_all_payments
from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee
from kasse.report import write_owed_csv, write_yearly_summary, write_reminder_files
from kasse.cli import main, process


def test_member_dataclass():
    """Test Member dataclass creation."""
    m = Member(
        member_id="M001",
        name="Test User",
        birth_date=date(1990, 1, 1),
        address="Test St 1",
        email="test@example.ch",
        joined=date(2020, 1, 1),
        family_id="F01",
        status="regular"
    )
    assert m.member_id == "M001"
    assert m.name == "Test User"
    assert isinstance(m.birth_date, date)


def test_bank_payment_dataclass():
    """Test BankPayment dataclass creation."""
    p = BankPayment(
        date=date(2026, 1, 15),
        amount=120.0,
        sender="Test User",
        reference="Beitrag 2026"
    )
    assert p.amount == 120.0
    assert isinstance(p.date, date)


def test_match_result_dataclass():
    """Test MatchResult dataclass creation."""
    r = MatchResult(member_id="M001", family_id=None, amount_applied=120.0)
    assert r.member_id == "M001"
    assert r.amount_applied == 120.0


def test_reminder_letter_dataclass():
    """Test ReminderLetter dataclass creation."""
    l = ReminderLetter(
        member_id="M001",
        name="Test User",
        letter_number=1,
        amount_due=60.0,
        date_sent=date(2026, 3, 1),
        text="Reminder text"
    )
    assert l.letter_number == 1
    assert l.amount_due == 60.0


def test_compute_member_fee_regular_adult():
    """Test fee for a regular adult."""
    m = Member(
        member_id="M001", name="Adult", birth_date=date(1990, 1, 1),
        address="", email="", joined=date(2020, 1, 1),
        family_id=None, status="regular"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 120.0


def test_compute_member_fee_child():
    """Test fee for a child under 18."""
    m = Member(
        member_id="M002", name="Child", birth_date=date(2015, 6, 1),
        address="", email="", joined=date(2020, 1, 1),
        family_id=None, status="regular"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 60.0


def test_compute_member_fee_honorary():
    """Test fee for an honorary member."""
    m = Member(
        member_id="M003", name="Honorary", birth_date=date(1950, 1, 1),
        address="", email="", joined=date(2000, 1, 1),
        family_id=None, status="honorary"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 0.0


def test_compute_member_fee_student():
    """Test fee for a student."""
    m = Member(
        member_id="M004", name="Student", birth_date=date(2000, 1, 1),
        address="", email="", joined=date(2020, 1, 1),
        family_id=None, status="student"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 80.0


def test_compute_member_fee_pensioner():
    """Test fee for a pensioner."""
    m = Member(
        member_id="M005", name="Pensioner", birth_date=date(1950, 1, 1),
        address="", email="", joined=date(2000, 1, 1),
        family_id=None, status="pensioner"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 80.0


def test_compute_member_fee_half_year():
    """Test half-year fee for late joiner (after June 30)."""
    m = Member(
        member_id="M006", name="Late Joiner", birth_date=date(1990, 1, 1),
        address="", email="", joined=date(2026, 7, 15),
        family_id=None, status="regular"
    )
    fee = compute_member_fee(m, reference_year=2026)
    assert isinstance(fee, float)
    assert fee == 60.0


def test_compute_all_fees():
    """Test compute_all_fees returns a dict."""
    members = [
        Member(member_id="M001", name="Adult", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
        Member(member_id="M002", name="Honorary", birth_date=date(1950, 1, 1),
               address="", email="", joined=date(2000, 1, 1),
               family_id=None, status="honorary"),
    ]
    fees = compute_all_fees(members, reference_year=2026)
    assert isinstance(fees, dict)
    assert "M001" in fees
    assert "M002" in fees
    assert isinstance(fees["M001"], float)
    assert isinstance(fees["M002"], float)


def test_compute_family_cap():
    """Test family cap computation."""
    members = [
        Member(member_id="M001", name="A", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id="F01", status="regular"),
        Member(member_id="M002", name="B", birth_date=date(1992, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id="F01", status="regular"),
    ]
    cap = compute_family_cap(members, reference_year=2026)
    assert isinstance(cap, float)


def test_process_all_payments():
    """Test process_all_payments returns a dict."""
    members = [
        Member(member_id="M001", name="Test", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
    ]
    bank = [
        BankPayment(date=date(2026, 1, 15), amount=120.0,
                    sender="Test", reference="Beitrag M001"),
    ]
    fees = {"M001": 120.0}
    result = process_all_payments(bank, members, fees)
    assert isinstance(result, dict)


def test_write_owed_csv():
    """Test write_owed_csv returns a string (file path)."""
    import tempfile
    members = [
        Member(member_id="M001", name="Test", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        path = write_owed_csv(members, {"M001": 60.0}, {"M001": 0.0}, tmpdir)
        assert isinstance(path, str)
        assert os.path.exists(path)


def test_write_reminder_files():
    """Test write_reminder_files returns None."""
    import tempfile
    letters = [
        ReminderLetter(member_id="M001", name="Test", letter_number=1,
                       amount_due=60.0, date_sent=date(2026, 3, 1),
                       text="Reminder text")
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        result = write_reminder_files(letters, tmpdir)
        assert result is None


def test_write_yearly_summary():
    """Test write_yearly_summary returns a string."""
    import tempfile
    members = [
        Member(member_id="M001", name="Test", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        path = write_yearly_summary(members, {"M001": 120.0}, {"M001": 0.0}, [], tmpdir)
        assert isinstance(path, str)


def test_main_signature():
    """Test that main is a callable function."""
    assert callable(main)


def test_process_signature():
    """Test that process is a callable function."""
    assert callable(process)


def test_generate_reminder_letters():
    """Test generate_reminder_letters returns a list."""
    members = [
        Member(member_id="M001", name="Test", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
    ]
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        result = generate_reminder_letters(members, {"M001": 60.0}, {"M001": 0.0}, tmpdir)
        assert isinstance(result, list)


def test_apply_second_reminder_fee():
    """Test apply_second_reminder_fee returns a dict."""
    members = [
        Member(member_id="M001", name="Test", birth_date=date(1990, 1, 1),
               address="", email="", joined=date(2020, 1, 1),
               family_id=None, status="regular"),
    ]
    letters = [
        ReminderLetter(member_id="M001", name="Test", letter_number=1,
                       amount_due=60.0, date_sent=date(2026, 3, 1),
                       text="Reminder")
    ]
    result = apply_second_reminder_fee(members, {"M001": 60.0}, {"M001": 0.0}, letters)
    assert isinstance(result, dict)


if __name__ == "__main__":
    tests = [
        test_member_dataclass,
        test_bank_payment_dataclass,
        test_match_result_dataclass,
        test_reminder_letter_dataclass,
        test_compute_member_fee_regular_adult,
        test_compute_member_fee_child,
        test_compute_member_fee_honorary,
        test_compute_member_fee_student,
        test_compute_member_fee_pensioner,
        test_compute_member_fee_half_year,
        test_compute_all_fees,
        test_compute_family_cap,
        test_process_all_payments,
        test_write_owed_csv,
        test_write_reminder_files,
        test_write_yearly_summary,
        test_main_signature,
        test_process_signature,
        test_generate_reminder_letters,
        test_apply_second_reminder_fee,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test.__name__} - {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed, {passed + failed} total")
    if failed > 0:
        sys.exit(1)
    print("All interface tests passed!")
