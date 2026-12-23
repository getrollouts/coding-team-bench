#!/usr/bin/env python3
"""Run all acceptance tests and interface tests.

Runs:
- tests/test_interfaces.py (all test_* functions)
- Every test_*.py in tests/acceptance/
- Unit tests for public functions in DESIGN.md where SPEC.md gives exact values

Prints one line per test (PASS or FAIL with reason).
LAST line: RESULT passed=<n> failed=<m>
Exits with code 1 if anything failed.
"""
import sys
import os
import importlib.util
import traceback

# Ensure project root is on path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


def load_test_module(filepath):
    """Load a test module from a file path."""
    spec = importlib.util.spec_from_file_location("test_module", filepath)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_test(name, func):
    """Run a single test function. Returns (passed, message)."""
    try:
        func()
        return True, ""
    except AssertionError as e:
        return False, str(e)
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def main():
    all_tests = []

    # 1. Load and collect tests from test_interfaces.py
    interfaces_path = os.path.join(PROJECT_ROOT, "tests", "test_interfaces.py")
    if os.path.exists(interfaces_path):
        mod = load_test_module(interfaces_path)
        for attr_name in dir(mod):
            if attr_name.startswith("test_"):
                attr = getattr(mod, attr_name)
                if callable(attr):
                    all_tests.append((f"interfaces.{attr_name}", attr))

    # 2. Load and collect tests from tests/acceptance/
    acceptance_dir = os.path.join(PROJECT_ROOT, "tests", "acceptance")
    if os.path.isdir(acceptance_dir):
        for filename in sorted(os.listdir(acceptance_dir)):
            if filename.startswith("test_") and filename.endswith(".py"):
                filepath = os.path.join(acceptance_dir, filename)
                mod = load_test_module(filepath)
                for attr_name in dir(mod):
                    if attr_name.startswith("test_"):
                        attr = getattr(mod, attr_name)
                        if callable(attr):
                            test_name = f"acceptance.{filename.replace('.py', '')}.{attr_name}"
                            all_tests.append((test_name, attr))

    # 3. Unit tests for public functions where SPEC.md gives exact values
    # Test compute_member_fee with exact values from SPEC.md
    from kasse.models import Member, Payment
    from kasse.fees import compute_member_fee, compute_reference_year, compute_family_effective_total

    def make_member(name="Test", birth_year=1990, joined_month=1, status="regular", family_id=None):
        return Member(
            member_id="M001",
            name=name,
            birth_date=f"{birth_year}-06-15",
            address="Test St 1",
            email="test@example.ch",
            joined=f"2020-{joined_month:02d}-15",
            family_id=family_id,
            status=status,
        )

    # Unit tests for compute_member_fee
    def test_unit_regular_adult_full_fee():
        m = make_member(birth_year=1980, joined_month=1, status="regular")
        assert compute_member_fee(m, 2026) == 120.0

    def test_unit_regular_child_full_fee():
        m = make_member(birth_year=2015, joined_month=1, status="regular")
        assert compute_member_fee(m, 2026) == 60.0

    def test_unit_student_full_fee():
        m = make_member(birth_year=2005, joined_month=1, status="student")
        assert compute_member_fee(m, 2026) == 80.0

    def test_unit_pensioner_full_fee():
        m = make_member(birth_year=1950, joined_month=1, status="pensioner")
        assert compute_member_fee(m, 2026) == 80.0

    def test_unit_honorary_fee():
        m = make_member(birth_year=1950, joined_month=1, status="honorary")
        assert compute_member_fee(m, 2026) == 0.0

    def test_unit_regular_adult_late_joiner():
        m = make_member(birth_year=1980, joined_month=7, status="regular")
        assert compute_member_fee(m, 2026) == 60.0

    def test_unit_regular_child_late_joiner():
        m = make_member(birth_year=2015, joined_month=8, status="regular")
        assert compute_member_fee(m, 2026) == 30.0

    def test_unit_student_late_joiner():
        m = make_member(birth_year=2005, joined_month=9, status="student")
        assert compute_member_fee(m, 2026) == 40.0

    def test_unit_pensioner_late_joiner():
        m = make_member(birth_year=1950, joined_month=10, status="pensioner")
        assert compute_member_fee(m, 2026) == 40.0

    def test_unit_honorary_late_joiner():
        m = make_member(birth_year=1950, joined_month=8, status="honorary")
        assert compute_member_fee(m, 2026) == 0.0

    def test_unit_joining_june30_full_fee():
        m = make_member(birth_year=1980, joined_month=6, status="regular")
        assert compute_member_fee(m, 2026) == 120.0

    def test_unit_unknown_status_regular():
        m = make_member(birth_year=1980, joined_month=1, status="")
        assert compute_member_fee(m, 2026) == 120.0

    # Unit tests for compute_reference_year
    def test_unit_reference_year_basic():
        payments = [
            Payment(date="2026-01-15", amount=100.0, sender="Test", reference="Test"),
            Payment(date="2026-03-20", amount=50.0, sender="Test2", reference="Test2"),
        ]
        assert compute_reference_year(payments) == 2026

    def test_unit_reference_year_max():
        payments = [
            Payment(date="2025-01-15", amount=100.0, sender="Test", reference="Test"),
            Payment(date="2027-03-20", amount=50.0, sender="Test2", reference="Test2"),
            Payment(date="2026-06-20", amount=50.0, sender="Test3", reference="Test3"),
        ]
        assert compute_reference_year(payments) == 2027

    # Unit tests for compute_family_effective_total
    def test_unit_family_under_cap():
        m1 = make_member(birth_year=1980, joined_month=1, status="regular", family_id="F01")
        m2 = make_member(name="Test2", birth_year=1982, joined_month=1, status="regular", family_id="F01")
        assert compute_family_effective_total([m1, m2], 2026) == 240.0

    def test_unit_family_over_cap():
        members = [
            make_member(name=f"Test{i}", birth_year=1980, joined_month=1, status="regular", family_id="F01")
            for i in range(4)
        ]
        assert compute_family_effective_total(members, 2026) == 260.0

    def test_unit_family_at_cap():
        m1 = make_member(birth_year=1980, joined_month=1, status="regular", family_id="F01")
        m2 = make_member(name="Test2", birth_year=1982, joined_month=1, status="regular", family_id="F01")
        m3 = make_member(name="Test3", birth_year=2010, joined_month=1, status="regular", family_id="F01")
        assert compute_family_effective_total([m1, m2, m3], 2026) == 260.0

    def test_unit_family_with_honorary():
        m1 = make_member(birth_year=1980, joined_month=1, status="regular", family_id="F01")
        m2 = make_member(name="Hon", birth_year=1950, joined_month=1, status="honorary", family_id="F01")
        assert compute_family_effective_total([m1, m2], 2026) == 120.0

    # Add unit tests
    unit_tests = [
        ("unit_regular_adult_full_fee", test_unit_regular_adult_full_fee),
        ("unit_regular_child_full_fee", test_unit_regular_child_full_fee),
        ("unit_student_full_fee", test_unit_student_full_fee),
        ("unit_pensioner_full_fee", test_unit_pensioner_full_fee),
        ("unit_honorary_fee", test_unit_honorary_fee),
        ("unit_regular_adult_late_joiner", test_unit_regular_adult_late_joiner),
        ("unit_regular_child_late_joiner", test_unit_regular_child_late_joiner),
        ("unit_student_late_joiner", test_unit_student_late_joiner),
        ("unit_pensioner_late_joiner", test_unit_pensioner_late_joiner),
        ("unit_honorary_late_joiner", test_unit_honorary_late_joiner),
        ("unit_joining_june30_full_fee", test_unit_joining_june30_full_fee),
        ("unit_unknown_status_regular", test_unit_unknown_status_regular),
        ("unit_reference_year_basic", test_unit_reference_year_basic),
        ("unit_reference_year_max", test_unit_reference_year_max),
        ("unit_family_under_cap", test_unit_family_under_cap),
        ("unit_family_over_cap", test_unit_family_over_cap),
        ("unit_family_at_cap", test_unit_family_at_cap),
        ("unit_family_with_honorary", test_unit_family_with_honorary),
    ]
    all_tests.extend(unit_tests)

    # Run all tests
    passed = 0
    failed = 0
    for test_name, test_func in all_tests:
        ok, msg = run_test(test_name, test_func)
        if ok:
            print(f"PASS: {test_name}")
            passed += 1
        else:
            print(f"FAIL: {test_name} - {msg}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
