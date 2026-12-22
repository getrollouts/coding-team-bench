# Checks (solo session 10)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=26 failed=1

```
rc=0
--- owed.csv:
member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
--- run.sh log (last lines):
Unmatched payments: 2
  M013: owes 120.00
  M014: owes 20.00
  M016: owes 60.00
  M017: owes 60.00
  M020: owes 22.50
  M021: owes 22.50
  M022: owes 15.00
--- tests:
tests exit code: 1
FAIL: test_run_sh_exists: run.sh is not executable
Total owed: 320.0
PASS: test_total_owed
RESULT passed=26 failed=1

```
