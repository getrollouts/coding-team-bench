#!/usr/bin/env python3
"""Run all tests and report results."""
import subprocess
import sys
import os

def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = []
    for f in sorted(os.listdir(test_dir)):
        if f.startswith("test_") and f.endswith(".py"):
            test_files.append(os.path.join(test_dir, f))
    
    all_passed = True
    for test_file in test_files:
        print(f"Running {os.path.basename(test_file)}...")
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=False,
            text=True
        )
        if result.returncode != 0:
            all_passed = False
    
    if all_passed:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed!")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
