#!/usr/bin/env python3
"""Test runner: runs every file tests/test_*.py, prints one line per test
(PASS/FAIL with reason) and as LAST line `RESULT passed=<n> failed=<m>`,
exit code 1 if anything failed.
"""

import os
import sys
import subprocess
import glob


def run_test(test_file: str) -> tuple[str, str]:
    """Run a single test file. Returns (status, reason)."""
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True, text=True, timeout=60
        )
        # Check the last line for RESULT
        last_line = ""
        for line in result.stdout.splitlines():
            if line.startswith("RESULT "):
                last_line = line

        if result.returncode == 0 and last_line:
            return "PASS", last_line
        else:
            reason = last_line if last_line else f"exit code {result.returncode}"
            if result.stderr:
                reason += f" | {result.stderr.strip()[:200]}"
            return "FAIL", reason
    except subprocess.TimeoutExpired:
        return "FAIL", "timeout"
    except Exception as e:
        return "FAIL", str(e)


def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))

    if not test_files:
        print("No test files found")
        print("RESULT passed=0 failed=0")
        sys.exit(0)

    passed = 0
    failed = 0

    for test_file in test_files:
        basename = os.path.basename(test_file)
        status, reason = run_test(test_file)

        if status == "PASS":
            passed += 1
            print(f"PASS {basename}")
        else:
            failed += 1
            print(f"FAIL {basename}: {reason}")

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == '__main__':
    main()
