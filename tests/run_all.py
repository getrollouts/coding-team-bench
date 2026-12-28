"""Run all tests."""
import subprocess
import sys

def main():
    result = subprocess.run(
        [sys.executable, ".harness/run_tests.py"],
        cwd=".",
        capture_output=False,
    )
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()
