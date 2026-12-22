# Checks (solo session 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=26 failed=0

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
Processing complete. Fee year: 2026
Output written to /tmp/ci_out
--- tests:
tests exit code: 0
PASS: no_payments
PASS: family_cap_partial
RESULT passed=26 failed=0

```
