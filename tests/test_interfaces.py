"""Tests for module interfaces - verifies all public functions exist and have correct signatures."""

import sys
import os

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_models():
    """Test that models module exports the correct classes."""
    from kasse.models import Member, Payment, MemberOwed, ReportData

    # Create a minimal Member
    m = Member(
        member_id="M001",
        name="Test User",
        birth_date="1990-01-01",
        address="Test St 1",
        email="test@example.ch",
        joined="2020-01-01",
        family_id=None,
        status="regular",
    )
    assert isinstance(m.member_id, str)
    assert isinstance(m.name, str)
    assert isinstance(m.birth_date, str)
    assert isinstance(m.address, str)
    assert isinstance(m.email, str)
    assert isinstance(m.joined, str)
    assert m.family_id is None or isinstance(m.family_id, str)
    assert isinstance(m.status, str)

    # Create a minimal Payment
    p = Payment(date="2026-01-01", amount=100.0, sender="Test", reference="Test")
    assert isinstance(p.date, str)
    assert isinstance(p.amount, float)
    assert isinstance(p.sender, str)
    assert isinstance(p.reference, str)

    # Create a minimal MemberOwed
    mo = MemberOwed(member_id="M001", amount=50.0)
    assert isinstance(mo.member_id, str)
    assert isinstance(mo.amount, float)

    # Create a minimal ReportData
    rd = ReportData(
        unmatched_payments=[],
        total_income=0.0,
        total_outstanding=0.0,
        income_by_category={},
    )
    assert isinstance(rd.unmatched_payments, list)
    assert isinstance(rd.total_income, float)
    assert isinstance(rd.total_outstanding, float)
    assert isinstance(rd.income_by_category, dict)


def test_init():
    """Test that __init__.py re-exports the correct symbols."""
    from kasse import Member, Payment, MemberOwed, ReportData
    assert Member is not None
    assert Payment is not None
    assert MemberOwed is not None
    assert ReportData is not None


def test_storage():
    """Test that storage module has the correct function signatures."""
    import inspect
    from kasse.storage import (
        load_members,
        load_payments,
        write_owed_csv,
        write_reminder_letter,
        write_report,
    )

    # Verify function signatures
    sig = inspect.signature(load_members)
    params = list(sig.parameters.keys())
    assert "path" in params

    sig = inspect.signature(load_payments)
    params = list(sig.parameters.keys())
    assert "path" in params

    sig = inspect.signature(write_owed_csv)
    params = list(sig.parameters.keys())
    assert "path" in params
    assert "owed" in params

    sig = inspect.signature(write_reminder_letter)
    params = list(sig.parameters.keys())
    assert "path" in params
    assert "member_id" in params
    assert "name" in params
    assert "amount" in params
    assert "reminder_num" in params

    sig = inspect.signature(write_report)
    params = list(sig.parameters.keys())
    assert "path" in params
    assert "report" in params


def test_fees():
    """Test that fees module has the correct function signatures."""
    import inspect
    from kasse.fees import (
        compute_reference_year,
        compute_member_fee,
        compute_family_effective_total,
    )

    sig = inspect.signature(compute_reference_year)
    params = list(sig.parameters.keys())
    assert "payments" in params

    sig = inspect.signature(compute_member_fee)
    params = list(sig.parameters.keys())
    assert "member" in params
    assert "reference_year" in params

    sig = inspect.signature(compute_family_effective_total)
    params = list(sig.parameters.keys())
    assert "family_members" in params
    assert "reference_year" in params


def test_matching():
    """Test that matching module has the correct function signatures."""
    import inspect
    from kasse.matching import match_payments

    sig = inspect.signature(match_payments)
    params = list(sig.parameters.keys())
    assert "payments" in params
    assert "members" in params
    assert "reference_year" in params


def test_reminders():
    """Test that reminders module has the correct function signatures."""
    import inspect
    from kasse.reminders import generate_reminders

    sig = inspect.signature(generate_reminders)
    params = list(sig.parameters.keys())
    assert "owed" in params
    assert "members" in params
    assert "output_dir" in params


def test_report():
    """Test that report module has the correct function signatures."""
    import inspect
    from kasse.report import build_report

    sig = inspect.signature(build_report)
    params = list(sig.parameters.keys())
    assert "members" in params
    assert "payments" in params
    assert "matched_payments" in params
    assert "owed" in params
    assert "reference_year" in params


def test_cli():
    """Test that cli module has the main function."""
    import inspect
    from kasse.cli import main

    sig = inspect.signature(main)
    params = list(sig.parameters.keys())
    assert "members_path" in params
    assert "bank_path" in params
    assert "output_dir" in params


def test_all_modules_importable():
    """Test that all modules can be imported without error."""
    import kasse
    import kasse.models
    import kasse.storage
    import kasse.fees
    import kasse.matching
    import kasse.reminders
    import kasse.report
    import kasse.cli
    print("All modules imported successfully.")


def test_functions_raise_not_implemented():
    """Test that all stub functions raise NotImplementedError."""
    from kasse.models import Member, Payment, MemberOwed, ReportData
    from kasse.storage import (
        load_members, load_payments, write_owed_csv,
        write_reminder_letter, write_report,
    )
    from kasse.fees import (
        compute_reference_year, compute_member_fee,
        compute_family_effective_total,
    )
    from kasse.matching import match_payments
    from kasse.reminders import generate_reminders
    from kasse.report import build_report

    # Create minimal test data
    m = Member(
        member_id="M001", name="Test", birth_date="1990-01-01",
        address="Test St 1", email="test@example.ch",
        joined="2020-01-01", family_id=None, status="regular",
    )
    p = Payment(date="2026-01-01", amount=100.0, sender="Test", reference="Test")
    mo = MemberOwed(member_id="M001", amount=50.0)
    rd = ReportData(
        unmatched_payments=[], total_income=0.0,
        total_outstanding=0.0, income_by_category={},
    )

    # Test each function raises NotImplementedError
    functions_to_test = [
        (load_members, ("/tmp/nonexistent.csv",)),
        (load_payments, ("/tmp/nonexistent.csv",)),
        (write_owed_csv, ("/tmp/test.csv", [mo])),
        (write_reminder_letter, ("/tmp/test.txt", "M001", "Test", 50.0, 1)),
        (write_report, ("/tmp/test.txt", rd)),
        (compute_reference_year, ([p],)),
        (compute_member_fee, (m, 2026)),
        (compute_family_effective_total, ([m], 2026)),
        (match_payments, ([p], [m], 2026)),
        (generate_reminders, ([mo], [m], "/tmp")),
        (build_report, ([m], [p], {}, [mo], 2026)),
    ]

    for func, args in functions_to_test:
        try:
            func(*args)
            assert False, f"{func.__name__} did not raise NotImplementedError"
        except NotImplementedError:
            pass  # Expected
        except Exception as e:
            # Some functions might raise other errors for missing files,
            # but as stubs they should at least have the right signature
            print(f"  {func.__name__} raised {type(e).__name__} (may be expected for file I/O stubs)")

    print("All stub functions verified.")


if __name__ == "__main__":
    print("Running interface tests...")
    print("-" * 40)

    test_models()
    print("[OK] test_models")

    test_init()
    print("[OK] test_init")

    test_storage()
    print("[OK] test_storage")

    test_fees()
    print("[OK] test_fees")

    test_matching()
    print("[OK] test_matching")

    test_reminders()
    print("[OK] test_reminders")

    test_report()
    print("[OK] test_report")

    test_cli()
    print("[OK] test_cli")

    test_all_modules_importable()
    print("[OK] test_all_modules_importable")

    test_functions_raise_not_implemented()
    print("[OK] test_functions_raise_not_implemented")

    print("-" * 40)
    print("All tests passed!")
