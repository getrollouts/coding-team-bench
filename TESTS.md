# Checks (after merge round 2)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=43 failed=8

```
rc=0
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,60.0
M017,60.0
M020,20.0
M021,20.0
M022,20.0
--- run.sh log (last lines):
--- tests:
tests exit code: 1
  FAIL: test_fees: Should have raised NotImplementedError
  FAIL: test_matching: Should have raised NotImplementedError
  FAIL: test_reminders: Should have raised NotImplementedError
  FAIL: test_report: Should have raised NotImplementedError
  FAIL: test_child_born_end_of_year: Scenario 'child_born_end_of_year' failed: Amount mismatch for M001: 60.0 != 120
  FAIL: test_late_joiner_half_fee: Scenario 'late_joiner_half_fee' failed: Expected 6 rows, got 3
  FAIL: test_member_id_takes_precedence: Scenario 'member_id_takes_precedence' failed: Expected 0 rows, got 2
  FAIL: test_misspelled_names_and_fuzzy_matching: Scenario 'misspelled_names_and_fuzzy_matching' failed: Expected 0 rows, got 1
============================================================
RESULT passed=43 failed=8
============================================================

```
