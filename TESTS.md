# Checks (solo session 2)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=16 failed=4

```
rc=0
--- owed.csv:
member_id,amount
M001,86.67
M003,43.33
M004,43.33
M006,80
M010,30.0
M013,120
M014,20.0
M016,120
M017,60.0
M020,64.17
M022,31.67
M024,120
--- run.sh log (last lines):
Processing complete. Output written to /tmp/ci_out
--- tests:
tests exit code: 1
FAIL: pensioner_sandra_meier_paid - Sandra Meier (M006) should be fully paid
FAIL: m014_fully_paid - M014 should be fully paid
FAIL: m024_fully_paid - M024 should be fully paid
FAIL: family_huber_correct - M002 should owe ~86.67, got None
PASS: reminder_letters_exist

RESULT passed=16 failed=4

```
