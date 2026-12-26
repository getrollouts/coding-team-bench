"""Test runner for the club administration system.

Runs every file tests/test_*.py, prints one line per test (PASS/FAIL with reason)
and as LAST line `RESULT passed=<n> failed=<m>`, exit code 1 if anything failed.
"""

import os
import sys
import subprocess
import glob


def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))

    passed = 0
    failed = 0

    for test_file in test_files:
        filename = os.path.basename(test_file)
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=test_dir,
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            print(f"PASS {filename}")
            passed += 1
        else:
            # Print stderr if available
            if result.stderr:
                reason = result.stderr.strip().splitlines()[0]
            else:
                reason = f"exit code {result.returncode}"
            print(f"FAIL {filename}: {reason}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
