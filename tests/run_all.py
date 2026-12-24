"""Run all tests in tests/test_*.py and report results."""
import glob
import os
import subprocess
import sys

def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))
    
    passed = 0
    failed = 0
    results = []
    
    for test_file in test_files:
        test_name = os.path.basename(test_file)
        try:
            result = subprocess.run(
                [sys.executable, test_file],
                cwd=test_dir,
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode == 0:
                results.append(f"PASS {test_name}")
                passed += 1
            else:
                stderr = (result.stderr or "").strip()
                stdout = (result.stdout or "").strip()
                reason = stderr or stdout or f"exit code {result.returncode}"
                results.append(f"FAIL {test_name}: {reason[:200]}")
                failed += 1
        except subprocess.TimeoutExpired:
            results.append(f"FAIL {test_name}: timeout")
            failed += 1
        except Exception as e:
            results.append(f"FAIL {test_name}: {str(e)[:200]}")
            failed += 1
    
    for line in results:
        print(line)
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)

if __name__ == "__main__":
    main()
