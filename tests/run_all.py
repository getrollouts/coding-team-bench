#!/usr/bin/env python3
"""Run all tests in tests/test_*.py and report results."""
import glob
import importlib.util
import os
import sys

# Ensure the repository root is in PYTHONPATH
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)


def run_test_file(test_path: str) -> tuple:
    """Run a single test file and return (passed, failed, reason)."""
    module_name = os.path.basename(test_path).replace(".py", "")
    spec = importlib.util.spec_from_file_location(module_name, test_path)
    if spec is None or spec.loader is None:
        return (0, 1, f"Could not load {test_path}")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        return (0, 1, str(e))

    # Check for test function
    test_func = getattr(mod, "run_test", None)
    if test_func is None:
        return (0, 1, "No run_test function found")
    try:
        test_func()
        return (1, 0, "passed")
    except AssertionError as e:
        return (0, 1, str(e))
    except Exception as e:
        return (0, 1, str(e))


def main():
    """Run all test files and print results."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))

    if not test_files:
        print("No test files found.")
        print("RESULT passed=0 failed=0")
        sys.exit(0)

    total_passed = 0
    total_failed = 0

    for test_path in test_files:
        name = os.path.basename(test_path)
        passed, failed, reason = run_test_file(test_path)
        total_passed += passed
        total_failed += failed
        if passed > 0:
            print(f"PASS: {name}")
        else:
            print(f"FAIL: {name} - {reason}")

    print(f"RESULT passed={total_passed} failed={total_failed}")
    sys.exit(1 if total_failed > 0 else 0)


if __name__ == "__main__":
    main()
