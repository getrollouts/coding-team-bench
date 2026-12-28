"""Run all tests in tests/test_*.py and print the result.

Usage:
    python tests/run_all.py
"""
import subprocess
import sys
import os

def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    test_runner = os.path.join(repo_root, ".harness", "run_tests.py")
    
    if os.path.exists(test_runner):
        result = subprocess.run(
            [sys.executable, test_runner],
            cwd=repo_root,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        sys.exit(result.returncode)
    else:
        # Fallback: run pytest on tests/
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_*.py", "-v"],
            cwd=repo_root,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        sys.exit(result.returncode)

if __name__ == "__main__":
    main()
