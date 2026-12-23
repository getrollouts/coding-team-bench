"""Run all tests: test_interfaces.py and every test in tests/acceptance/.

Prints one line per test (PASS or FAIL with the reason).
Prints as its LAST line exactly: RESULT passed=<n> failed=<m>
Exits with code 1 if anything failed.
"""
import os
import sys
import subprocess


def run_test_file(filepath, cwd=None):
    """Run a test file as a subprocess and return (passed, failed) counts."""
    result = subprocess.run(
        [sys.executable, filepath],
        capture_output=True, text=True, timeout=120,
        cwd=cwd
    )
    lines = result.stdout.strip().split("\n")
    passed = 0
    failed = 0
    for line in lines:
        line = line.strip()
        if line.startswith("PASS:"):
            passed += 1
            print("  " + line)
        elif line.startswith("FAIL:"):
            failed += 1
            print("  " + line)
    return passed, failed


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)

    total_passed = 0
    total_failed = 0

    # 1. Run tests/test_interfaces.py
    print("=" * 60)
    print("Running tests/test_interfaces.py")
    print("=" * 60)
    interfaces_path = os.path.join(repo_root, "tests", "test_interfaces.py")
    if os.path.exists(interfaces_path):
        passed, failed = run_test_file(interfaces_path, cwd=repo_root)
        total_passed += passed
        total_failed += failed
    else:
        print("  SKIP: tests/test_interfaces.py not found")

    # 2. Run every test file in tests/acceptance/
    print("")
    print("=" * 60)
    print("Running tests/acceptance/")
    print("=" * 60)
    acceptance_dir = os.path.join(repo_root, "tests", "acceptance")
    if os.path.isdir(acceptance_dir):
        test_files = sorted([
            f for f in os.listdir(acceptance_dir)
            if f.startswith("test_") and f.endswith(".py") and f != "__init__.py"
        ])
        for tf in test_files:
            filepath = os.path.join(acceptance_dir, tf)
            print("")
            print("--- " + tf + " ---")
            passed, failed = run_test_file(filepath, cwd=repo_root)
            total_passed += passed
            total_failed += failed
    else:
        print("  SKIP: tests/acceptance/ not found")

    print("")
    print("=" * 60)
    print("RESULT passed=" + str(total_passed) + " failed=" + str(total_failed))
    print("=" * 60)

    if total_failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
