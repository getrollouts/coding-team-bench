# Checks (after merge round 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=34 failed=4

```
rc=0
--- owed.csv:
member_id,amount
M013,120.00
M014,20.00
M016,120.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
--- run.sh log (last lines):
Done. Output written to /tmp/ci_out
--- tests:
tests exit code: 1
FAIL: test_example_scenario.py::test_example_scenario - Expected [('M013', 120.0), ('M014', 20.0), ('M016', 60.0), ('M017', 60.0), ('M020', 22.5), ('M021', 22.5), ('M022', 15.0)], got [('M013', 120.0), ('M014', 20.0), ('M016', 120.0), ('M017', 60.0), ('M02
FAIL: test_interface_unit.py::test_calculate_fees_family_cap - Expected 65, got 86.66666666666666666666666666
FAIL: test_interface_unit.py::test_calculate_fees_family_no_cap_needed - Expected 86.66666666666666666666666667, got 104.0000000000000000000000000
FAIL: test_interface_unit.py::test_match_payments_split_payments - Expected 150, got 120
PASS: test_interfaces.py::test_storage_read_members
PASS: test_interfaces.py::test_storage_write_owed_csv
RESULT passed=34 failed=4

```
