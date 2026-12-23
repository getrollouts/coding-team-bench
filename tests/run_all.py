"""Run all tests: test_interfaces.py and every test in tests/acceptance/."""
import subprocess
import sys
import os
import importlib.util
import inspect

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCEPTANCE_DIR = os.path.join(ROOT, "tests", "acceptance")


def run_test_file(filepath):
    """Run a single test file and return list of (name, passed) tuples."""
    results = []
    try:
        spec = importlib.util.spec_from_file_location("test_mod", filepath)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        # Find all test functions (functions starting with 'test_')
        test_funcs = []
        for name, obj in inspect.getmembers(mod, inspect.isfunction):
            if name.startswith("test_"):
                test_funcs.append((name, obj))

        if not test_funcs:
            results.append((filepath, True))
            return results

        for name, func in test_funcs:
            try:
                func()
                results.append((name, True))
            except Exception as e:
                results.append((name, False))
    except Exception as e:
        results.append((os.path.basename(filepath), False))
    return results


def main():
    all_results = []

    # 1. Run tests/test_interfaces.py
    interfaces_path = os.path.join(ROOT, "tests", "test_interfaces.py")
    if os.path.exists(interfaces_path):
        try:
            result = subprocess.run(
                [sys.executable, interfaces_path],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                all_results.append(("test_interfaces", True))
            else:
                all_results.append(("test_interfaces", False))
        except Exception:
            all_results.append(("test_interfaces", False))

    # 2. Run every test file in tests/acceptance/
    test_files = sorted([
        os.path.join(ACCEPTANCE_DIR, f)
        for f in os.listdir(ACCEPTANCE_DIR)
        if f.endswith(".py") and f != "__init__.py"
    ])

    for test_file in test_files:
        file_results = run_test_file(test_file)
        all_results.extend(file_results)

    # Print results
    passed = 0
    failed = 0
    for name, ok in all_results:
        if ok:
            print(f"PASS: {name}")
            passed += 1
        else:
            print(f"FAIL: {name}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")

    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
