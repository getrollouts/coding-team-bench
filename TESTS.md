# Checks (after merge round 0)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>`, the client's acceptance check (unchanged original) and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
client acceptance: 3 of 3 data sets exact, 1.0000 of all lines correct
own tests: passed=11 failed=3

```
rc=0
--- owed.csv:
member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,60.00
M021,60.00
M022,40.00
--- run.sh log (last lines):
--- acceptance:
SET ds11: 6 of 6 lines correct (exact)
SET ds22: 10 of 10 lines correct (exact)
SET ds33: 19 of 19 lines correct (exact)
ACCEPTANCE exact=3 of=3 mean=1.0000
--- tests:
tests exit code: 1
FAIL: test_family_cap_full_payment
FAIL: test_family_partial_payment
FAIL: test_unit_fees.py
FAIL: test_unit_fees.py
PASS: test_unmatched_payment
RESULT passed=11 failed=3

```
