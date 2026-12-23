#!/usr/bin/env python3
"""Run all tests: tests/test_interfaces.py, tests/test_unit.py and every test in tests/acceptance/.

Prints one line per test (PASS or FAIL with the reason).
Prints as its LAST line exactly: RESULT passed=<n> failed=<m>
Exits with code 1 if anything failed.
"""
import importlib.util
import os
import sys
import traceback

# Ensure the project root is in the path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)


def run_test_module(module_name, module_path):
    """Run a test module and return (test_name, passed, reason)."""
    try:
        spec = importlib.util.spec_from_file_location(module_name, module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Find all test functions in the module
        test_functions = []
        for name in dir(module):
            if name.startswith("test_"):
                test_functions.append(name)

        results = []
        for test_name in test_functions:
            test_func = getattr(module, test_name)
            try:
                test_func()
                results.append((test_name, True, ""))
            except Exception as e:
                results.append((test_name, False, str(e)))

        return results
    except Exception as e:
        return [("import_error", False, str(e))]


def main():
    all_results = []
    passed = 0
    failed = 0

    # Run tests/test_interfaces.py
    interfaces_path = os.path.join(ROOT_DIR, "tests", "test_interfaces.py")
    if os.path.exists(interfaces_path):
        results = run_test_module("test_interfaces", interfaces_path)
        for test_name, ok, reason in results:
            if ok:
                print("PASS: " + test_name)
                passed += 1
            else:
                print("FAIL: " + test_name + " - " + reason)
                failed += 1
            all_results.append((test_name, ok, reason))

    # Run tests/test_unit.py
    unit_path = os.path.join(ROOT_DIR, "tests", "test_unit.py")
    if os.path.exists(unit_path):
        results = run_test_module("test_unit", unit_path)
        for test_name, ok, reason in results:
            if ok:
                print("PASS: " + test_name)
                passed += 1
            else:
                print("FAIL: " + test_name + " - " + reason)
                failed += 1
            all_results.append((test_name, ok, reason))

    # Run every test file in tests/acceptance/
    acceptance_dir = os.path.join(ROOT_DIR, "tests", "acceptance")
    if os.path.isdir(acceptance_dir):
        for filename in sorted(os.listdir(acceptance_dir)):
            if filename.startswith("test_") and filename.endswith(".py") and filename != "__init__.py":
                filepath = os.path.join(acceptance_dir, filename)
                module_name = "acceptance_" + filename[:-3]
                results = run_test_module(module_name, filepath)
                for test_name, ok, reason in results:
                    if ok:
                        print("PASS: " + test_name)
                        passed += 1
                    else:
                        print("FAIL: " + test_name + " - " + reason)
                        failed += 1
                    all_results.append((test_name, ok, reason))

    print("RESULT passed=" + str(passed) + " failed=" + str(failed))
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
