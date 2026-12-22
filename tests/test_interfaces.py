"""Interface tests for the Kasse module.

Run with: python tests/test_interfaces.py

Tests that every module can be imported, every public function has the right
signature, and that each function can be called with a tiny example without
raising (it should raise NotImplementedError, which is expected for stubs).
"""

import os
import sys
import importlib

# Ensure the repo root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_models():
    """Test that models can be imported and dataclasses have the right fields."""
    from kasse.models import Member, Payment, FamilyFee, ReminderLetter, SummaryData
    from datetime import date

    # Member
    m = Member(
        member_id="M001", name="Test User", birth_date=date(1990, 1, 1),
        address="123 Test St", email="test@example.com",
        joined=date(2020, 1, 1), family_id=None, status="regular"
    )
    assert m.member_id == "M001"
    assert m.name == "Test User"

    # Payment
    p = Payment(date=date(2026, 1, 1), amount=120.0, sender="Test User", reference="Beitrag")
    assert p.amount == 120.0

    # FamilyFee
    ff = FamilyFee(family_id="F01", total_fee=260.0, members=["M001"])
    assert ff.total_fee == 260.0

    # ReminderLetter
    rl = ReminderLetter(member_id="M001", member_name="Test", amount_owed=50.0,
                        letter_number=1, body="Hello", filename="reminder_M001.txt")
    assert rl.letter_number == 1

    # SummaryData
    sd = SummaryData(income_by_category={"adults": 120.0}, total_paid=120.0,
                     total_outstanding=0.0, unmatched_payments=[])
    assert sd.total_paid == 120.0


def test_init():
    """Test that __init__.py exports the expected names."""
    import kasse
    assert hasattr(kasse, "Member")
    assert hasattr(kasse, "Payment")
    assert hasattr(kasse, "FamilyFee")
    assert hasattr(kasse, "ReminderLetter")
    assert hasattr(kasse, "SummaryData")


def test_storage():
    """Test storage module imports and function signatures."""
    import kasse.storage
    assert callable(kasse.storage.load_members)
    assert callable(kasse.storage.load_payments)
    assert callable(kasse.storage.write_owed_csv)
    assert callable(kasse.storage.write_reminder_letters)
    assert callable(kasse.storage.write_summary_txt)
    # Check that they raise NotImplementedError
    try:
        kasse.storage.load_members("dummy")
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass
    try:
        kasse.storage.load_payments("dummy")
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_fees():
    """Test fees module imports and function signatures."""
    import kasse.fees
    from kasse.models import Member
    from datetime import date

    assert callable(kasse.fees.compute_family_fees)
    assert callable(kasse.fees.compute_member_fees)

    # Call with minimal example
    members = [Member("M001", "Test", date(1990, 1, 1), "addr", "e@e.com",
                      date(2020, 1, 1), None, "regular")]
    try:
        kasse.fees.compute_family_fees(members)
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_matching():
    """Test matching module imports and function signatures."""
    import kasse.matching
    from kasse.models import Member, Payment
    from datetime import date

    assert callable(kasse.matching.match_payments)

    members = [Member("M001", "Test", date(1990, 1, 1), "addr", "e@e.com",
                      date(2020, 1, 1), None, "regular")]
    payments = [Payment(date(2026, 1, 1), 120.0, "Test", "Beitrag")]
    family_fees = {}

    try:
        kasse.matching.match_payments(payments, members, family_fees)
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_reminders():
    """Test reminders module imports and function signatures."""
    import kasse.reminders
    from kasse.models import Member
    from datetime import date

    assert callable(kasse.reminders.generate_reminders)

    members = [Member("M001", "Test", date(1990, 1, 1), "addr", "e@e.com",
                      date(2020, 1, 1), None, "regular")]
    try:
        kasse.reminders.generate_reminders(members, {"M001": 120.0}, {})
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_report():
    """Test report module imports and function signatures."""
    import kasse.report
    from kasse.models import Member, Payment
    from datetime import date

    assert callable(kasse.report.generate_summary)

    members = [Member("M001", "Test", date(1990, 1, 1), "addr", "e@e.com",
                      date(2020, 1, 1), None, "regular")]
    payments = [Payment(date(2026, 1, 1), 120.0, "Test", "Beitrag")]

    try:
        kasse.report.generate_summary(
            members, {"M001": 120.0}, {"M001": 0.0}, {}, payments
        )
        assert False, "Should have raised NotImplementedError"
    except NotImplementedError:
        pass


def test_cli():
    """Test cli module imports and function signature."""
    import kasse.cli
    assert callable(kasse.cli.main)
    # Check that it imports the submodules
    import kasse.storage
    import kasse.fees
    import kasse.matching
    import kasse.reminders
    import kasse.report


if __name__ == "__main__":
    tests = [
        test_models, test_init, test_storage, test_fees,
        test_matching, test_reminders, test_report, test_cli,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print("PASS: " + test.__name__)
            passed += 1
        except Exception as e:
            print("FAIL: " + test.__name__ + ": " + str(e))
            failed += 1
    print("")
    print(str(passed) + " passed, " + str(failed) + " failed")
    if failed > 0:
        sys.exit(1)
    print("All interface tests passed!")
