"""Run all tests: test_interfaces.py and every test in tests/acceptance/."""
import os
import sys
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_test_file(filepath, test_name):
    """Run a test file and return (name, passed, failed, details)."""
    try:
        result = subprocess.run(
            [sys.executable, filepath],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout + result.stderr
        if result.returncode == 0:
            return test_name, True, 0, ""
        else:
            return test_name, False, 1, output[:500]
    except Exception as e:
        return test_name, False, 1, str(e)


def main():
    total_passed = 0
    total_failed = 0

    # 1. Run test_interfaces.py
    interfaces_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_interfaces.py')
    name, passed, failed, details = run_test_file(interfaces_path, 'test_interfaces')
    if passed:
        print(f"PASS: {name}")
        total_passed += 1
    else:
        print(f"FAIL: {name} - {details[:200]}")
        total_failed += 1

    # 2. Run every test file in tests/acceptance/
    acceptance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'acceptance')
    if os.path.isdir(acceptance_dir):
        for fname in sorted(os.listdir(acceptance_dir)):
            if fname.endswith('.py') and fname != '__init__.py':
                fpath = os.path.join(acceptance_dir, fname)
                test_name = 'acceptance_' + fname[:-3]
                name, passed, failed, details = run_test_file(fpath, test_name)
                if passed:
                    print(f"PASS: {name}")
                    total_passed += 1
                else:
                    print(f"FAIL: {name} - {details[:200]}")
                    total_failed += 1

    print(f"RESULT passed={total_passed} failed={total_failed}")
    sys.exit(1 if total_failed > 0 else 0)


if __name__ == '__main__':
    main()
