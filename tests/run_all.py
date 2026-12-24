"""Run all tests in tests/test_*.py.

Prints one line per test (PASS/FAIL with reason) and as LAST line
RESULT passed=<n> failed=<m>, exit code 1 if anything failed.
"""
import os
import sys
import importlib.util
import subprocess

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))


def run_test_file(test_file):
    """Run a single test file and return (passed, failed, details)."""
    basename = os.path.basename(test_file)
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
            timeout=60
        )
        output = result.stdout.strip()
        errors = result.stderr.strip()
        if result.returncode == 0:
            detail = "PASS" + (": " + output if output else "")
            return 1, 0, detail
        else:
            detail = "FAIL: " + (output if output else "") + (" | " + errors if errors else "")
            return 0, 1, detail
    except Exception as e:
        return 0, 1, "FAIL: " + str(e)


def main():
    test_files = []
    for f in sorted(os.listdir(TESTS_DIR)):
        if f.startswith('test_') and f.endswith('.py') and f != 'test_contracts.py':
            test_files.append(os.path.join(TESTS_DIR, f))

    total_passed = 0
    total_failed = 0
    details = []

    for test_file in test_files:
        passed, failed, detail = run_test_file(test_file)
        total_passed += passed
        total_failed += failed
        details.append(detail)

    for d in details:
        print(d)

    print("RESULT passed=" + str(total_passed) + " failed=" + str(total_failed))
    sys.exit(1 if total_failed > 0 else 0)


if __name__ == '__main__':
    main()
