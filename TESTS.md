# Checks (after merge round 0)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>`, the client's acceptance check (unchanged original) and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
client acceptance: 3 of 3 data sets exact, 1.0000 of all lines correct
own tests: passed=19 failed=0

```
rc=0
--- owed.csv:
member_id,amount
M012,120.00
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,73.85
M022,49.23
--- run.sh log (last lines):
--- acceptance:
SET ds11: 6 of 6 lines correct (exact)
SET ds22: 10 of 10 lines correct (exact)
SET ds33: 19 of 19 lines correct (exact)
ACCEPTANCE exact=3 of=3 mean=1.0000
--- tests:
tests exit code: 0
PASS: test_student_pensioner
PASS: test_unassignable
RESULT passed=19 failed=0

```
