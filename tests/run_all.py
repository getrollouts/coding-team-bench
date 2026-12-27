"""Test runner that runs every file tests/test_*.py."""
import importlib.util
import os
import sys


def run_test_file(filepath):
    """Run a single test file and return (passed, reason)."""
    module_name = os.path.basename(filepath).replace(".py", "")
    spec = importlib.util.spec_from_file_location(module_name, filepath)
    if spec is None or spec.loader is None:
        return False, f"Could not load module {module_name}"
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        return False, str(e)
    # Check for run_tests function
    if hasattr(module, "run_tests"):
        try:
            result = module.run_tests()
            if isinstance(result, bool):
                return result, ""
            elif isinstance(result, tuple) and len(result) == 2:
                return result
            else:
                return False, f"Unexpected return value: {result}"
        except Exception as e:
            return False, str(e)
    return False, "No run_tests function found"


def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(
        f for f in os.listdir(test_dir)
        if f.startswith("test_") and f.endswith(".py")
    )

    passed_count = 0
    failed_count = 0
    results = []

    for test_file in test_files:
        filepath = os.path.join(test_dir, test_file)
        ok, reason = run_test_file(filepath)
        if ok:
            passed_count += 1
            results.append(f"PASS {test_file}")
        else:
            failed_count += 1
            reason_str = f" - {reason}" if reason else ""
            results.append(f"FAIL {test_file}{reason_str}")

    for line in results:
        print(line)
    print(f"RESULT passed={passed_count} failed={failed_count}")

    sys.exit(1 if failed_count > 0 else 0)


if __name__ == "__main__":
    main()
