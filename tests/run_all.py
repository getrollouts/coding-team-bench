"""Run all tests."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

all_tests = [
    'tests.test_expected_owed',
    'tests.test_fee_calculation',
]

failed = 0
passed = 0
errors = []

for test_module in all_tests:
    try:
        print('')
        print('=== Running ' + test_module + ' ===')
        __import__(test_module)
        print('=== PASSED: ' + test_module + ' ===')
        passed += 1
    except AssertionError as e:
        print('=== FAILED: ' + test_module + ' ===')
        print('AssertionError: ' + str(e))
        errors.append((test_module, str(e)))
        failed += 1
    except Exception as e:
        print('=== ERROR: ' + test_module + ' ===')
        print('Error: ' + str(e))
        errors.append((test_module, str(e)))
        failed += 1

print('')
print('=== SUMMARY ===')
print('Passed: ' + str(passed))
print('Failed: ' + str(failed))
if errors:
    for mod, err in errors:
        print('  ' + mod + ': ' + err)
sys.exit(0 if failed == 0 else 1)
