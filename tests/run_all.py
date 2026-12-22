#!/usr/bin/env python3
"""Run all acceptance and interface tests.

This script runs every test in tests/acceptance/ and tests/test_interfaces.py.
It prints one line per test (PASS or FAIL with the reason),
and its LAST line is exactly: RESULT passed=<n> failed=<m>
It exits with code 1 if anything failed.
"""
import os
import sys
import importlib.util
import glob


def run_test_file(test_path):
    """Run a single test file and return list of (name, passed, reason)."""
    results = []
    module_name = os.path.splitext(os.path.basename(test_path))[0]
    spec = importlib.util.spec_from_file_location(module_name, test_path)
    if spec is None or spec.loader is None:
        results.append((module_name, False, "Could not load module"))
        return results

    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        results.append((module_name, False, str(e)[:200]))
        return results

    # Find all test functions in the module
    for attr_name in sorted(dir(mod)):
        if attr_name.startswith("test_"):
            func = getattr(mod, attr_name)
            if callable(func):
                try:
                    func()
                    results.append((attr_name, True, ""))
                except Exception as e:
                    reason = str(e)[:200]
                    results.append((attr_name, False, reason))
    return results


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    acceptance_dir = os.path.join(base_dir, "acceptance")

    all_results = []

    # Run acceptance tests
    acceptance_files = sorted(glob.glob(os.path.join(acceptance_dir, "test_*.py")))
    for f in acceptance_files:
        fname = os.path.basename(f)
        results = run_test_file(f)
        for name, passed, reason in results:
            if passed:
                print(f"PASS: {fname}::{name}")
            else:
                print(f"FAIL: {fname}::{name} - {reason}")
            all_results.append((fname, name, passed, reason))

    # Run test_interfaces.py
    interfaces_path = os.path.join(base_dir, "test_interfaces.py")
    if os.path.exists(interfaces_path):
        results = run_test_file(interfaces_path)
        for name, passed, reason in results:
            if passed:
                print(f"PASS: test_interfaces.py::{name}")
            else:
                print(f"FAIL: test_interfaces.py::{name} - {reason}")
            all_results.append(("test_interfaces.py", name, passed, reason))

    # Count
    passed = sum(1 for _, _, p, _ in all_results if p)
    failed = sum(1 for _, _, p, _ in all_results if not p)
    print(f"RESULT passed={passed} failed={failed}")

    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
