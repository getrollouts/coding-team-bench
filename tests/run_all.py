"""Run all tests in tests/test_*.py.

Prints one line per test (PASS/FAIL with reason) and as LAST line
`RESULT passed=<n> failed=<m>`, exit code 1 if anything failed.
"""
import importlib.util
import os
import sys
import glob


def main():
    test_dir = os.path.dirname(os.path.abspath(__file__))
    test_files = sorted(glob.glob(os.path.join(test_dir, "test_*.py")))

    passed = 0
    failed = 0

    for test_file in test_files:
        module_name = os.path.basename(test_file)[:-3]
        spec = importlib.util.spec_from_file_location(module_name, test_file)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            # Check if the module has a test function
            if hasattr(module, "run_test"):
                result = module.run_test()
                if result is True or (isinstance(result, tuple) and result[0]):
                    reason = result[1] if isinstance(result, tuple) and len(result) > 1 else ""
                    print(f"PASS {module_name}: {reason}")
                    passed += 1
                else:
                    reason = result[1] if isinstance(result, tuple) and len(result) > 1 else ""
                    print(f"FAIL {module_name}: {reason}")
                    failed += 1
            else:
                # Try to find any test_* functions
                test_funcs = [name for name in dir(module) if name.startswith("test_")]
                if test_funcs:
                    all_ok = True
                    reasons = []
                    for func_name in test_funcs:
                        func = getattr(module, func_name)
                        if callable(func):
                            try:
                                func()
                                reasons.append(f"{func_name} ok")
                            except Exception as e:
                                all_ok = False
                                reasons.append(f"{func_name} FAILED: {e}")
                    if all_ok:
                        print(f"PASS {module_name}: {'; '.join(reasons)}")
                        passed += 1
                    else:
                        print(f"FAIL {module_name}: {'; '.join(reasons)}")
                        failed += 1
                else:
                    print(f"PASS {module_name}: no tests found")
                    passed += 1
        except Exception as e:
            print(f"FAIL {module_name}: {e}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
