# Checks (after merge round 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=33 failed=18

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
  FAIL: test_fees: Should have raised NotImplementedError
  FAIL: test_matching: Should have raised NotImplementedError
  FAIL: test_reminders: Should have raised NotImplementedError
  FAIL: test_report: Should have raised NotImplementedError
  FAIL: test_child_born_end_of_year: Scenario 'child_born_end_of_year' failed: Expected 3 rows, got 2
  FAIL: test_example_data: Scenario 'example_data' failed: Amount mismatch for M020: 20.0 != 53.33
  FAIL: test_family_cap_not_reached: Scenario 'family_cap_not_reached' failed: Amount mismatch for M001: 40.0 != 10
  FAIL: test_family_with_mixed_categories: Scenario 'family_with_mixed_categories' failed: Expected 3 rows, got 0
  FAIL: test_no_payments_at_all: Scenario 'no_payments_at_all' failed: Expected 5 rows, got 4
  FAIL: test_honorary_members_no_fee: Scenario 'honorary_members_no_fee' failed: Expected 3 rows, got 0
  FAIL: test_late_joiner_half_fee: run.sh failed for late_joiner_half_fee: Traceback (most recent call last):
  FAIL: test_member_id_takes_precedence: Scenario 'member_id_takes_precedence' failed: Expected 1 rows, got 2
  FAIL: test_misspelled_names_and_fuzzy_matching: Scenario 'misspelled_names_and_fuzzy_matching' failed: Expected 0 rows, got 1
  FAIL: test_no_payments_at_all: Scenario 'no_payments_at_all' failed: Expected 5 rows, got 4
  FAIL: test_overpayment_no_refund: run.sh failed for overpayment_no_refund: Traceback (most recent call last):
  FAIL: test_split_payments: Scenario 'split_payments' failed: Expected 2 rows, got 1
  FAIL: test_compute_member_fees_child_born_dec_31:
============================================================
RESULT passed=33 failed=18
============================================================

```
