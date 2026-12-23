# Checks (after merge round 3)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=39 failed=1

```
rc=0
--- owed.csv:
member_id,amount
M013,120.00
M014,20.00
M016,120.00
M017,60.00
M020,27.69
M021,27.69
M022,18.46
--- run.sh log (last lines):
--- tests:
tests exit code: 1
FAIL: acceptance.test_family_under_cap.test_family_under_cap - Expected owed: {'M001': 48.0, 'M002': 48.0, 'M003': 24.0}, got: {'M001': 36.92, 'M002': 36.92, 'M003': 18.46}
PASS: unit_family_at_cap
PASS: unit_family_with_honorary
RESULT passed=39 failed=1

```
