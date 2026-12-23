# Checks (after merge round 0)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=35 failed=5

```
rc=0
--- owed.csv:
member_id,amount
M013,120.00
M014,20.00
M016,120.00
M017,60.00
M020,5.19
M021,5.19
M022,3.46
--- run.sh log (last lines):
--- tests:
tests exit code: 1
FAIL: acceptance.test_example_files.test_example_files - Expected owed: {'M013': 120.0, 'M014': 20.0, 'M016': 120.0, 'M017': 60.0, 'M020': 27.69, 'M021': 27.69, 'M022': 18.46}, got: {'M013': 120.0, 'M014': 20.0, 'M016': 120.0, 'M017': 60.0, 'M020': 5.19, 'M021': 5.19, 'M022': 3.46}
FAIL: acceptance.test_family_under_cap.test_family_under_cap - Expected owed: {}, got: {'M001': 20.92, 'M002': 20.92, 'M003': 10.46}
FAIL: acceptance.test_family_with_individual_and_family_payment.test_family_with_individual_and_family_payment - Expected owed: {'M001': 73.85, 'M002': 23.85, 'M003': 36.92}, got: {'M001': 57.85, 'M002': 7.85, 'M003': 28.92}
FAIL: acceptance.test_no_payments_any_owe.test_no_payments_any_owe - Expected owed: {'M001': 120.0, 'M002': 60.0, 'M003': 80.0, 'M004': 80.0}, got: {'M001': 120.0, 'M002': 60.0, 'M003': 40.0, 'M004': 80.0}
FAIL: acceptance.test_unmatched_and_donations.test_unmatched_and_donations - Expected owed: {'M002': 60.0}, got: {'M001': 60.0, 'M002': 60.0}
PASS: unit_family_at_cap
PASS: unit_family_with_honorary
RESULT passed=35 failed=5

```
