# Checks (solo session 2)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=21 failed=6

```
rc=0
--- owed.csv:
member_id,amount
M006,80.00
M013,120.00
M014,20.00
M015,80.00
M016,120.00
M017,60.00
M020,60.00
M022,40.00
M024,120.00
--- run.sh log (last lines):
  M013: owes 120.00
  M014: owes 20.00
  M015: owes 80.00
  M016: owes 120.00
  M017: owes 60.00
  M020: owes 60.00
  M022: owes 40.00
  M024: owes 120.00
--- tests:
tests exit code: 1
FAIL: test_run_sh_exists: run.sh is not executable
FAIL: test_member_m006_paid: M006 should not owe, but owes 80.0
FAIL: test_member_m015_pensioner: M015 should not owe, but owes 80.0
FAIL: test_member_m016_child: M016 should owe 60.00, but owes 120.0
FAIL: test_family_zimmermann: M020 should owe 22.5, but owes 60.0
FAIL: test_member_m024_owes: M024 should not owe, but owes 120.0
Total owed: 700.0
PASS: test_total_owed
RESULT passed=21 failed=6

```
