# Checks (solo session 8)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=20 failed=0

```
rc=0
--- owed.csv:
member_id,amount
M001,86.67
M002,86.67
M003,43.33
M004,43.33
M009,60
M010,120
M013,120
M016,120
M017,60.0
M020,104.0
M021,4.0
M022,52.0
--- run.sh log (last lines):
Processing complete. Output written to /tmp/ci_out
--- tests:
tests exit code: 0
PASS: reminder_letters_exist

RESULT passed=20 failed=0

```
