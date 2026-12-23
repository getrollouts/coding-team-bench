# Checks (solo session 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=15 failed=0

```
rc=0
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,120.0
M017,60.0
M020,22.5
M021,22.5
M022,15.0
--- run.sh log (last lines):
Processed 24 members and 17 payments
Members still owing: 7
Unmatched payments: 2
  M013: 120.0
  M014: 20.0
  M016: 120.0
  M017: 60.0
  M020: 22.5
  M021: 22.5
  M022: 15.0
--- tests:
tests exit code: 0
initial_name_match: PASS
honorific_match: PASS
RESULT passed=15 failed=0

```
