# Checks (solo session 4)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=18 failed=2

```
rc=0
--- owed.csv:
member_id,amount
M001,21.67
M002,21.67
M010,30.0
M013,120
M014,20.0
M016,120
M017,60.0
M020,64.17
M021,64.17
M022,31.67
--- run.sh log (last lines):
Processing complete. Output written to /tmp/ci_out
--- tests:
tests exit code: 1
FAIL: m014_fully_paid - M014 should be fully paid
FAIL: family_huber_correct - M001 should owe ~86.67, got 21.67
PASS: reminder_letters_exist

RESULT passed=18 failed=2

```
