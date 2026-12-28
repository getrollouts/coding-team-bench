"""Run all tests using the harness."""
import subprocess
import sys
import os

result = subprocess.run(
    [sys.executable, ".harness/run_tests.py"],
    cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
sys.exit(result.returncode)
