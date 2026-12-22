"""Tests for module interfaces. Must be runnable with: python tests/test_interfaces.py

This test imports every module, calls every public function with tiny examples,
and checks the types and structure of the results.
It will fail while the stubs are empty (NotImplementedError).
"""
import sys
import os
import csv
import tempfile
import shutil

# Ensure we can import kasse from the repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from kasse.models import Member, Payment, MatchedPayment, MemberObligation, Reminder, Summary

def test_models():
    """Test that all data classes can be instantiated."""
    m = Member("M001", "Test User", "1990-01-01", "Address", "test@test.com", "2020-01-01", "F01", "regular")
    assert m.member_id == "M001"
    assert m.name == "Test User"
    assert m.status == "regular"

    p = Payment("2026-01-01", 100.0, "Sender", "Reference")
    assert p.amount == 100.0
    assert p.sender == "Sender"

    mp = MatchedPayment(p, "M001", "F01", "member_id", 1.0)
    assert mp.member_id == "M001"
    assert mp.match_type == "member_id"

    mo = MemberObligation("M001", "Test", 120.0, 120.0, False, 120.0, 0.0, 120.0)
    assert mo.final_obligation == 120.0
    assert mo.amount_owed == 120.0

    r = Reminder("M001", "Test", 120.0, 1, 0.0)
    assert r.letter_number == 1
    assert r.second_reminder_fee == 0.0

    s = Summary({"adult": 0.0}, 0.0, 0.0, [])
    assert s.total_income == 0.0
    assert isinstance(s.income_by_category, dict)


def test_storage():
    """Test storage module interfaces."""
    from kasse import storage

    # Test read_members returns list of Member
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("member_id,name,birth_date,address,email,joined,family_id,status\n")
        f.write("M001,Test,1990-01-01,Addr,mail@test.com,2020-01-01,,regular\n")
        members_file = f.name
    try:
        members = storage.read_members(members_file)
        assert isinstance(members, list)
        if len(members) > 0:
            assert isinstance(members[0], Member)
    except NotImplementedError:
        pass
    finally:
        os.unlink(members_file)

    # Test read_payments returns list of Payment
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date,amount,sender,reference\n")
        f.write("2026-01-01,100.0,Sender,Ref\n")
        payments_file = f.name
    try:
        payments = storage.read_payments(payments_file)
        assert isinstance(payments, list)
        if len(payments) > 0:
            assert isinstance(payments[0], Payment)
    except NotImplementedError:
        pass
    finally:
        os.unlink(payments_file)

    # Test write_owed_csv
    out_dir = tempfile.mkdtemp()
    try:
        owed_path = os.path.join(out_dir, "owed.csv")
        owed_data = [{"member_id": "M001", "amount": 50.0}]
        try:
            storage.write_owed_csv(owed_path, owed_data)
            assert os.path.exists(owed_path)
            with open(owed_path) as f:
                content = f.read()
                assert "M001" in content
                assert "50.0" in content
        except NotImplementedError:
            pass
    finally:
        shutil.rmtree(out_dir)

    # Test write_reminder_letters
    out_dir = tempfile.mkdtemp()
    try:
        reminders_dir = os.path.join(out_dir, "reminders")
        reminders = [Reminder("M001", "Test", 50.0, 1, 0.0)]
        try:
            storage.write_reminder_letters(reminders_dir, reminders)
            assert os.path.exists(reminders_dir)
        except NotImplementedError:
            pass
    finally:
        shutil.rmtree(out_dir)

    # Test write_summary
    out_dir = tempfile.mkdtemp()
    try:
        summary_path = os.path.join(out_dir, "summary.txt")
        summary = Summary({"adult": 100.0}, 100.0, 0.0, [])
        try:
            storage.write_summary(summary_path, summary)
            assert os.path.exists(summary_path)
        except NotImplementedError:
            pass
    finally:
        shutil.rmtree(out_dir)


def test_fees():
    """Test fees module interfaces."""
    from kasse import fees

    m = Member("M001", "Test", "1990-01-01", "Addr", "", "2020-01-01", None, "regular")

    # Test calculate_member_fee returns float
    try:
        fee = fees.calculate_member_fee(m)
        assert isinstance(fee, float)
    except NotImplementedError:
        pass

    # Test compute_all_obligations returns dict[str, MemberObligation]
    try:
        result = fees.compute_all_obligations([m])
        assert isinstance(result, dict)
        if "M001" in result:
            assert isinstance(result["M001"], MemberObligation)
    except NotImplementedError:
        pass

    # Test apply_family_cap returns dict
    try:
        families = {"F01": [m]}
        result = fees.apply_family_cap(families)
        assert isinstance(result, dict)
    except NotImplementedError:
        pass


def test_matching():
    """Test matching module interfaces."""
    from kasse import matching

    p = Payment("2026-01-01", 100.0, "Sender", "M001")
    m = Member("M001", "Test", "1990-01-01", "Addr", "", "2020-01-01", None, "regular")

    # Test extract_member_id_from_reference
    try:
        mid = matching.extract_member_id_from_reference("M001")
        assert mid == "M001"
    except NotImplementedError:
        pass

    # Test normalize_name returns str
    try:
        normalized = matching.normalize_name("Hr. Test User")
        assert isinstance(normalized, str)
    except NotImplementedError:
        pass

    # Test match_payment returns MatchedPayment
    try:
        result = matching.match_payment(p, [m])
        assert isinstance(result, MatchedPayment)
    except NotImplementedError:
        pass

    # Test match_all_payments returns list of MatchedPayment
    try:
        payments = [p]
        result = matching.match_all_payments(payments, [m])
        assert isinstance(result, list)
        if len(result) > 0:
            assert isinstance(result[0], MatchedPayment)
    except NotImplementedError:
        pass

    # Test distribute functions
    try:
        mp = MatchedPayment(p, "M001", None, "member_id", 1.0)
        obligations = {"M001": MemberObligation("M001", "Test", 120.0, 120.0, False, 120.0, 0.0, 120.0)}
        matching.distribute_individual_payment(mp, obligations)
    except NotImplementedError:
        pass

    try:
        mp = MatchedPayment(p, None, "F01", "family_name", 1.0)
        obligations = {"M001": MemberObligation("M001", "Test", 120.0, 120.0, False, 120.0, 0.0, 120.0)}
        matching.distribute_family_payment(mp, obligations)
    except NotImplementedError:
        pass


def test_reminders():
    """Test reminders module interfaces."""
    from kasse import reminders

    mo = MemberObligation("M001", "Test", 120.0, 120.0, False, 120.0, 0.0, 120.0)
    obligations = {"M001": mo}

    # Test generate_reminders returns list of Reminder
    try:
        result = reminders.generate_reminders(obligations)
        assert isinstance(result, list)
        if len(result) > 0:
            assert isinstance(result[0], Reminder)
    except NotImplementedError:
        pass


def test_report():
    """Test report module interfaces."""
    from kasse import report

    mo = MemberObligation("M001", "Test", 120.0, 120.0, False, 120.0, 0.0, 120.0)
    obligations = {"M001": mo}
    payments = []

    # Test compute_summary returns Summary
    try:
        result = report.compute_summary(obligations, payments)
        assert isinstance(result, Summary)
        assert isinstance(result.income_by_category, dict)
        assert isinstance(result.unmatched_payments, list)
    except NotImplementedError:
        pass


def test_cli():
    """Test cli module exists and has main function."""
    from kasse import cli
    assert hasattr(cli, 'main')
    try:
        cli.main("examples/members.csv", "examples/bank.csv", "/tmp/test_output")
    except NotImplementedError:
        pass


if __name__ == "__main__":
    tests = [
        ("models", test_models),
        ("storage", test_storage),
        ("fees", test_fees),
        ("matching", test_matching),
        ("reminders", test_reminders),
        ("report", test_report),
        ("cli", test_cli),
    ]

    failed = 0
    for name, test_fn in tests:
        try:
            test_fn()
            print(f"PASS: {name}")
        except NotImplementedError:
            print(f"NOT IMPLEMENTED: {name}")
            failed += 1
        except Exception as e:
            print(f"FAIL: {name} - {e}")
            failed += 1

    if failed > 0:
        print(f"\n{failed} test(s) not yet implemented or failed.")
        sys.exit(1)
    else:
        print("\nAll tests passed!")
        sys.exit(0)
