#!/usr/bin/env python3
"""Test runner for the Sports Club Fee Manager.

This script runs all tests and reports results.
Tests are in individual .py files in the tests/ directory.
"""

import os
import sys
import importlib.util
import subprocess
from pathlib import Path

TESTS_DIR = Path(__file__).parent


def load_and_run_test_file(test_file):
    """Load and run a test file, returning (passed, failed, errors)."""
    passed = 0
    failed = 0
    errors = []

    spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
    module = importlib.util.module_from_spec(spec)

    try:
        spec.loader.exec_module(module)
        # Run all functions that start with 'test_'
        for name in dir(module):
            if name.startswith('test_'):
                func = getattr(module, name)
                try:
                    func()
                    passed += 1
                    print(f"  PASS: {name}")
                except AssertionError as e:
                    failed += 1
                    errors.append((name, str(e)))
                    print(f"  FAIL: {name} - {e}")
                except Exception as e:
                    failed += 1
                    errors.append((name, f"Error: {e}"))
                    print(f"  ERROR: {name} - {e}")
    except Exception as e:
        print(f"  ERROR loading {test_file}: {e}")
        errors.append(("load", str(e)))

    return passed, failed, errors


def run_sh_test():
    """Run run.sh on example files and check the output."""
    passed = 0
    failed = 0
    errors = []

    try:
        # Run run.sh
        result = subprocess.run(
            ['bash', 'run.sh', 'examples/members.csv', 'examples/bank.csv', '/tmp/test_output'],
            capture_output=True, text=True, timeout=30
        )

        if result.returncode != 0:
            failed += 1
            errors.append(("run.sh execution", f"Exit code {result.returncode}: {result.stderr[:500]}"))
            print(f"  FAIL: run.sh execution - Exit code {result.returncode}: {result.stderr[:500]}")
        else:
            passed += 1
            print(f"  PASS: run.sh execution")

            # Check that owed.csv exists
            owed_path = Path('/tmp/test_output/owed.csv')
            if not owed_path.exists():
                failed += 1
                errors.append(("owed.csv exists", "owed.csv not found"))
                print(f"  FAIL: owed.csv exists - not found")
            else:
                passed += 1
                print(f"  PASS: owed.csv exists")

                # Check the content of owed.csv
                content = owed_path.read_text()
                expected = """member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
"""
                if content == expected:
                    passed += 1
                    print(f"  PASS: owed.csv content")
                else:
                    failed += 1
                    errors.append(("owed.csv content", f"Expected:\n{expected}\nGot:\n{content}"))
                    print(f"  FAIL: owed.csv content")
                    print(f"    Expected:\n{expected}")
                    print(f"    Got:\n{content}")

    except Exception as e:
        failed += 1
        errors.append(("run.sh test", f"Error: {e}"))
        print(f"  ERROR: run.sh test - {e}")

    return passed, failed, errors


def main():
    total_passed = 0
    total_failed = 0
    total_errors = []

    print("=" * 60)
    print("Sports Club Fee Manager - Test Suite")
    print("=" * 60)

    # First run run.sh to generate outputs
    print("\n--- Running run.sh on example files ---")
    sh_passed, sh_failed, sh_errors = run_sh_test()
    total_passed += sh_passed
    total_failed += sh_failed
    total_errors.extend(sh_errors)

    # Find all test files (excluding run_all.py itself)
    test_files = sorted([f for f in TESTS_DIR.glob('test_*.py') if f.name != 'run_all.py'])

    for test_file in test_files:
        print(f"\n--- Testing {test_file.stem} ---")
        passed, failed, errors = load_and_run_test_file(test_file)
        total_passed += passed
        total_failed += failed
        total_errors.extend(errors)

    # Summary
    print("\n" + "=" * 60)
    print(f"SUMMARY: {total_passed} passed, {total_failed} failed")
    print("=" * 60)

    if total_errors:
        print("\n--- Failed Tests ---")
        for name, error in total_errors:
            print(f"  {name}: {error}")

    return total_failed


if __name__ == '__main__':
    num_failed = main()
    sys.exit(0 if num_failed == 0 else 1)
