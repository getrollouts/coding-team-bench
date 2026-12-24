#!/usr/bin/env python3
"""Test runner: runs every file tests/test_*.py, prints one line per test,
and as last line RESULT passed=<n> failed=<m>, exit code 1 if anything failed."""
import os
import sys
import subprocess
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    test_files = sorted(glob.glob(os.path.join(ROOT, 'tests', 'test_*.py')))
    
    # Always run contract tests first
    contract_file = os.path.join(ROOT, 'tests', 'contract_tests.py')
    
    passed = 0
    failed = 0
    results = []

    # Run contract tests
    if os.path.exists(contract_file):
        r = subprocess.run(
            [sys.executable, contract_file],
            cwd=ROOT,
            capture_output=True,
            text=True
        )
        output_lines = r.stdout.strip().split('\n')
        result_line = output_lines[-1] if output_lines else "RESULT passed=0 failed=0"
        if 'failed=0' in result_line:
            passed += 1
            results.append(f"contract_tests.py PASS")
        else:
            failed += 1
            results.append(f"contract_tests.py FAIL: {result_line}")

    # Run other test files
    for test_file in test_files:
        basename = os.path.basename(test_file)
        if basename == 'contract_tests.py':
            continue
        r = subprocess.run(
            [sys.executable, test_file],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=60
        )
        if r.returncode == 0:
            passed += 1
            results.append(f"{basename} PASS")
        else:
            failed += 1
            stderr_msg = r.stderr.strip()[:200] if r.stderr else "unknown error"
            results.append(f"{basename} FAIL: {stderr_msg}")

    for result in results:
        print(result)

    print(f"RESULT passed={passed} failed={failed}")

    if failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
