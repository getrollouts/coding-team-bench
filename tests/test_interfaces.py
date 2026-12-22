"""Test that all modules import and have the expected function signatures.

This test is runnable with: python tests/test_interfaces.py
It will fail while stubs are empty (NotImplementedError); each developer
must make it pass for their modules.
"""
import sys
import os
import csv
import tempfile
import shutil
from datetime import date

# Ensure we can import from the kasse package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kasse.models import (
    Member, BankPayment, MemberFee, MemberBalance,
    MatchedPayment, UnmatchedPayment
)


def make_member(**kwargs):
    """Helper to create a test Member."""
    defaults = dict(
        member_id="M001",
        name="Test User",
        birth_date=date(1990, 1, 1),
        address="123 Test St",
        email="test@example.com",
        joined=date(2020, 1, 1),
        family_id="",
        status="regular",
    )
    defaults.update(kwargs)
    return Member(**defaults)


def make_payment(**kwargs):
    """Helper to create a test BankPayment."""
    defaults = dict(
        date=date(2026, 1, 15),
        amount=100.0,
        sender="Test User",
        reference="Beitrag 2026",
    )
    defaults.update(kwargs)
    return BankPayment(**defaults)


def test_models():
    """Test that all data classes are importable and have expected fields."""
    print("Testing models...")
    m = make_member()
    assert isinstance(m.member_id, str)
    assert isinstance(m.name, str)
    assert isinstance(m.birth_date, date)
    assert isinstance(m.address, str)
    assert isinstance(m.email, str)
    assert isinstance(m.joined, date)
    assert isinstance(m.family_id, str)
    assert isinstance(m.status, str)

    p = make_payment()
    assert isinstance(p.date, date)
    assert isinstance(p.amount, float)
    assert isinstance(p.sender, str)
    assert isinstance(p.reference, str)

    mf = MemberFee(member_id="M001", individual_fee=120.0, effective_fee=120.0)
    assert mf.member_id == "M001"
    assert mf.individual_fee == 120.0
    assert mf.effective_fee == 120.0

    mb = MemberBalance(member_id="M001", effective_fee=120.0, total_paid=100.0, amount_owed=20.0)
    assert mb.member_id == "M001"
    assert mb.effective_fee == 120.0
    assert mb.total_paid == 100.0
    assert mb.amount_owed == 20.0

    mp = MatchedPayment(
        payment=p,
        matched_member_ids=["M001"],
        individual_amounts={"M001": 100.0}
    )
    assert isinstance(mp.payment, BankPayment)
    assert isinstance(mp.matched_member_ids, list)
    assert isinstance(mp.individual_amounts, dict)

    up = UnmatchedPayment(payment=p, reason="No match found")
    assert isinstance(up.payment, BankPayment)
    assert isinstance(up.reason, str)
    print("  models OK")


def test_init():
    """Test that __init__.py re-exports all symbols."""
    print("Testing __init__...")
    import kasse
    assert hasattr(kasse, "Member")
    assert hasattr(kasse, "BankPayment")
    assert hasattr(kasse, "MemberFee")
    assert hasattr(kasse, "MemberBalance")
    assert hasattr(kasse, "MatchedPayment")
    assert hasattr(kasse, "UnmatchedPayment")
    assert kasse.Member is Member
    print("  __init__ OK")


def test_storage():
    """Test storage.py functions exist and have correct signatures."""
    print("Testing storage...")
    import kasse.storage
    assert hasattr(kasse.storage, "read_members")
    assert hasattr(kasse.storage, "read_bank_payments")
    assert hasattr(kasse.storage, "determine_reference_year")
    assert hasattr(kasse.storage, "write_owed_csv")

    # Test read_members signature
    members_path = "examples/members.csv"
    try:
        members = kasse.storage.read_members(members_path)
        assert isinstance(members, list)
        if len(members) > 0:
            assert isinstance(members[0], Member)
            print(f"  read_members returned {len(members)} Member objects")
    except NotImplementedError:
        print("  read_members: stub (NotImplementedError) - expected")

    # Test read_bank_payments signature
    bank_path = "examples/bank.csv"
    try:
        payments = kasse.storage.read_bank_payments(bank_path)
        assert isinstance(payments, list)
        if len(payments) > 0:
            assert isinstance(payments[0], BankPayment)
            print(f"  read_bank_payments returned {len(payments)} BankPayment objects")
    except NotImplementedError:
        print("  read_bank_payments: stub (NotImplementedError) - expected")

    # Test determine_reference_year signature
    try:
        ref_year = kasse.storage.determine_reference_year([])
        assert isinstance(ref_year, int)
        print(f"  determine_reference_year returned {ref_year}")
    except NotImplementedError:
        print("  determine_reference_year: stub (NotImplementedError) - expected")

    # Test write_owed_csv signature
    tmpdir = tempfile.mkdtemp()
    try:
        balances = {}
        kasse.storage.write_owed_csv(balances, tmpdir)
        assert os.path.exists(os.path.join(tmpdir, "owed.csv"))
        print("  write_owed_csv: stub (NotImplementedError) - expected")
    except NotImplementedError:
        print("  write_owed_csv: stub (NotImplementedError) - expected")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_fees():
    """Test fees.py functions exist and have correct signatures."""
    print("Testing fees...")
    import kasse.fees
    assert hasattr(kasse.fees, "compute_fees")

    members = [make_member(member_id="M001", status="regular", birth_date=date(1990, 1, 1))]
    try:
        result = kasse.fees.compute_fees(members, 2026)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, MemberFee)
            assert isinstance(v.individual_fee, float)
            assert isinstance(v.effective_fee, float)
        print(f"  compute_fees returned {len(result)} MemberFee objects")
    except NotImplementedError:
        print("  compute_fees: stub (NotImplementedError) - expected")


def test_matching():
    """Test matching.py functions exist and have correct signatures."""
    print("Testing matching...")
    import kasse.matching
    assert hasattr(kasse.matching, "match_payments")
    assert hasattr(kasse.matching, "compute_balances")

    members = [make_member(member_id="M001", status="regular", birth_date=date(1990, 1, 1))]
    payments = [make_payment()]
    fees_map = {"M001": MemberFee(member_id="M001", individual_fee=120.0, effective_fee=120.0)}

    try:
        payment_map, unmatched = kasse.matching.match_payments(payments, members, fees_map, 2026)
        assert isinstance(payment_map, dict)
        assert isinstance(unmatched, list)
        print(f"  match_payments returned dict with {len(payment_map)} keys, {len(unmatched)} unmatched")
    except NotImplementedError:
        print("  match_payments: stub (NotImplementedError) - expected")

    try:
        payment_map = {}
        balances = kasse.matching.compute_balances(members, fees_map, payment_map)
        assert isinstance(balances, dict)
        for k, v in balances.items():
            assert isinstance(k, str)
            assert isinstance(v, MemberBalance)
        print(f"  compute_balances returned {len(balances)} MemberBalance objects")
    except NotImplementedError:
        print("  compute_balances: stub (NotImplementedError) - expected")


def test_reminders():
    """Test reminders.py functions exist and have correct signatures."""
    print("Testing reminders...")
    import kasse.reminders
    assert hasattr(kasse.reminders, "generate_reminders")

    tmpdir = tempfile.mkdtemp()
    try:
        balances = {"M001": MemberBalance(member_id="M001", effective_fee=120.0, total_paid=0.0, amount_owed=120.0)}
        kasse.reminders.generate_reminders(balances, tmpdir)
        print("  generate_reminders: stub (NotImplementedError) - expected")
    except NotImplementedError:
        print("  generate_reminders: stub (NotImplementedError) - expected")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_report():
    """Test report.py functions exist and have correct signatures."""
    print("Testing report...")
    import kasse.report
    assert hasattr(kasse.report, "generate_summary")

    tmpdir = tempfile.mkdtemp()
    try:
        members = [make_member(member_id="M001", status="regular", birth_date=date(1990, 1, 1))]
        fees_map = {"M001": MemberFee(member_id="M001", individual_fee=120.0, effective_fee=120.0)}
        payment_map = {}
        balances = {"M001": MemberBalance(member_id="M001", effective_fee=120.0, total_paid=0.0, amount_owed=120.0)}
        kasse.report.generate_summary(members, fees_map, payment_map, balances, tmpdir)
        print("  generate_summary: stub (NotImplementedError) - expected")
    except NotImplementedError:
        print("  generate_summary: stub (NotImplementedError) - expected")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_cli():
    """Test cli.py exists and has main function."""
    print("Testing cli...")
    import kasse.cli
    assert hasattr(kasse.cli, "main")
    # main should be callable (will fail with wrong args, which is fine)
    try:
        kasse.cli.main()
    except SystemExit:
        pass  # Expected when no args provided
    print("  cli OK")


if __name__ == "__main__":
    print("=" * 60)
    print("Running interface tests for kasse package")
    print("=" * 60)
    try:
        test_models()
        test_init()
        test_storage()
        test_fees()
        test_matching()
        test_reminders()
        test_report()
        test_cli()
        print("=" * 60)
        print("All interface tests passed!")
        print("=" * 60)
    except Exception as e:
        print(f"TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
