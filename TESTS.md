# Checks (solo session 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=11 failed=0

```
rc=0
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,60.0
M017,60.0
M020,22.5
M021,22.5
M022,15.0
--- run.sh log (last lines):
Processed 24 members, 17 payments
Unmatched: 2
Owed: 7
--- tests:
tests exit code: 0
  family_partial: PASS
Unit tests passed
RESULT passed=11 failed=0

```
