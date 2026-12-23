# Checks (after merge round 3)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=42 failed=9

```
rc=0
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,120.0
M017,60.0
M020,20.0
M021,20.0
M022,20.0
--- run.sh log (last lines):
--- tests:
tests exit code: 1
  FAIL: test_storage: [Errno 2] No such file or directory: 'dummy'
  FAIL: test_matching: Should have raised NotImplementedError
  FAIL: test_reminders: Should have raised NotImplementedError
  FAIL: test_report: Should have raised NotImplementedError
  FAIL: test_example_data: Scenario 'example_data' failed: Amount mismatch for M016: 120.0 != 60
  FAIL: test_late_joiner_half_fee: Scenario 'late_joiner_half_fee' failed: Expected 4 rows, got 3
  FAIL: test_member_id_takes_precedence: Scenario 'member_id_takes_precedence' failed: Expected 1 rows, got 2
  FAIL: test_misspelled_names_and_fuzzy_matching: Scenario 'misspelled_names_and_fuzzy_matching' failed: Expected 0 rows, got 1
  FAIL: test_compute_member_fees_child_born_dec_31:
============================================================
RESULT passed=42 failed=9
============================================================

```
