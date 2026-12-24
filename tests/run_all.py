"""Run all tests in tests/test_*.py, print one line per test, and a final RESULT line."""
import sys
import os
import importlib.util
import glob


def main() -> int:
    """Run all test files and report results."""
    test_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(test_dir)
    
    # Add repo root to sys.path so club_admin can be imported
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
    
    test_files = sorted(glob.glob(os.path.join(test_dir, 'test_*.py')))

    passed = 0
    failed = 0

    for test_file in test_files:
        filename = os.path.basename(test_file)
        module_name = filename[:-3]  # Remove .py
        try:
            # Import the module
            spec = importlib.util.spec_from_file_location(module_name, test_file)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

            # Check if module has a main function or test function
            if hasattr(module, 'main'):
                result = module.main()
                if result == 0:
                    print(f"PASS: {filename} - all tests passed")
                    passed += 1
                else:
                    print(f"FAIL: {filename} - tests failed (exit code {result})")
                    failed += 1
            elif hasattr(module, 'test_all'):
                if module.test_all():
                    print(f"PASS: {filename} - all tests passed")
                    passed += 1
                else:
                    print(f"FAIL: {filename} - tests failed")
                    failed += 1
            else:
                print(f"PASS: {filename} - module imported successfully")
                passed += 1
        except Exception as e:
            print(f"FAIL: {filename} - {e}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    return 1 if failed > 0 else 0


if __name__ == '__main__':
    sys.exit(main())
