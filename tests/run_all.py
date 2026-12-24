#!/usr/bin/env python3
"""Test runner: runs all tests/test_*.py files.

Prints one line per test (PASS/FAIL with reason) and as LAST line
RESULT passed=<n> failed=<m>. Exit code 1 if anything failed.
"""
import importlib.util
import os
import sys
import glob


def run_test_file(test_path: str) -> tuple[str, bool, str]:
    """Run a single test file and return (test_name, passed, reason)."""
    test_name = os.path.basename(test_path)
    try:
        spec = importlib.util.spec_from_file_location(test_name[:-3], test_path)
        if spec is None or spec.loader is None:
            return (test_name, False, "Could not load module spec")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        # Check for a run() function
        if hasattr(module, "run"):
            module.run()
            return (test_name, True, "")
        else:
            return (test_name, False, "No run() function found")
    except Exception as e:
        return (test_name, False, str(e))


def main():
    """Run all tests and report results."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))

    passed = 0
    failed = 0

    for test_file in test_files:
        name, ok, reason = run_test_file(test_file)
        if ok:
            passed += 1
            print(f"PASS {name}")
        else:
            failed += 1
            print(f"FAIL {name}: {reason}")

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
