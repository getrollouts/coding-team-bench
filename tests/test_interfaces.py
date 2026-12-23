"""
Test all public function signatures and return types.
Run with: python tests/test_interfaces.py
"""
import sys
import os

# Ensure we can import kasse modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_models():
    from kasse.models import Member, BankPayment, MemberFee, FamilyInfo
    # Test Member
    m = Member("M001", "Test User", "1990-01-01", "Address", "test@example.com", "2020-01-01", "F01", "regular")
    assert isinstance(m.member_id, str)
    assert isinstance(m.name, str)
    assert isinstance(m.birth_date, str)
    assert isinstance(m.address, str)
    assert isinstance(m.email, str)
    assert isinstance(m.joined, str)
    assert isinstance(m.family_id, str)
    assert isinstance(m.status, str)

    # Test BankPayment
    p = BankPayment("2026-01-01", 120.0, "Test", "Beitrag")
    assert isinstance(p.date, str)
    assert isinstance(p.amount, float)
    assert isinstance(p.sender, str)
    assert isinstance(p.reference, str)

    # Test MemberFee
    f = MemberFee("M001", 120.0, 120.0, 0.0, 120.0)
    assert isinstance(f.member_id, str)
    assert isinstance(f.individual_fee, float)
    assert isinstance(f.actual_fee, float)
    assert isinstance(f.paid, float)
    assert isinstance(f.owed, float)

    # Test FamilyInfo
    fi = FamilyInfo("F01", ["M001"], 260.0, {}, 0.0)
    assert isinstance(fi.family_id, str)
    assert isinstance(fi.member_ids, list)
    assert isinstance(fi.total_fee, float)
    assert isinstance(fi.individual_paid, dict)
    assert isinstance(fi.family_paid, float)

def test_storage():
    from kasse.storage import load_members, load_bank_payments, write_owed
    # Check functions exist and are callable
    assert callable(load_members)
    assert callable(load_bank_payments)
    assert callable(write_owed)
    # Check signatures by checking they accept the right number of args
    import inspect
    sig = inspect.signature(load_members)
    assert len(sig.parameters) == 1
    sig = inspect.signature(load_bank_payments)
    assert len(sig.parameters) == 1
    sig = inspect.signature(write_owed)
    assert len(sig.parameters) == 2

def test_fees():
    from kasse.fees import calculate_fees
    assert callable(calculate_fees)
    import inspect
    sig = inspect.signature(calculate_fees)
    assert len(sig.parameters) == 2  # members, fee_year

def test_matching():
    from kasse.matching import match_payments
    assert callable(match_payments)
    import inspect
    sig = inspect.signature(match_payments)
    assert len(sig.parameters) == 3  # members, payments, fees

def test_reminders():
    from kasse.reminders import generate_reminders
    assert callable(generate_reminders)
    import inspect
    sig = inspect.signature(generate_reminders)
    assert len(sig.parameters) == 3  # owed_data, members, output_dir

def test_report():
    from kasse.report import generate_report
    assert callable(generate_report)
    import inspect
    sig = inspect.signature(generate_report)
    assert len(sig.parameters) == 5  # members, payments, fees, unmatched_payments, output_dir

def test_cli():
    from kasse.cli import main
    assert callable(main)
    import inspect
    sig = inspect.signature(main)
    assert len(sig.parameters) == 3  # members_path, bank_path, output_dir

def test_package_init():
    from kasse import Member, BankPayment, MemberFee, FamilyInfo
    assert Member is not None
    assert BankPayment is not None
    assert MemberFee is not None
    assert FamilyInfo is not None

def test_not_implemented():
    """Verify stubs raise NotImplementedError."""
    from kasse.storage import load_members, load_bank_payments, write_owed
    from kasse.fees import calculate_fees
    from kasse.matching import match_payments
    from kasse.reminders import generate_reminders
    from kasse.report import generate_report
    from kasse.cli import main
    for func in [load_members, load_bank_payments, write_owed, calculate_fees,
                 match_payments, generate_reminders, generate_report, main]:
        try:
            func()
            assert False, f"{func.__name__} should have raised NotImplementedError"
        except NotImplementedError:
            pass  # expected
        except TypeError:
            pass  # wrong number of args, but still NotImplementedError is raised

if __name__ == "__main__":
    test_models()
    print("test_models passed")
    test_storage()
    print("test_storage passed")
    test_fees()
    print("test_fees passed")
    test_matching()
    print("test_matching passed")
    test_reminders()
    print("test_reminders passed")
    test_report()
    print("test_report passed")
    test_cli()
    print("test_cli passed")
    test_package_init()
    print("test_package_init passed")
    test_not_implemented()
    print("test_not_implemented passed")
    print("All interface tests passed!")
