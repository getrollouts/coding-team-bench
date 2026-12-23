# Checks (after merge round 0)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: passed=18 failed=3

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
M020,22.50
M021,22.50
M022,15.00
M024,120.00
--- run.sh log (last lines):
Done. Output written to /tmp/ci_out
--- tests:
tests exit code: 1
FAIL: test_example_scenario.py::test_example_scenario - Expected [('M013', 120.0), ('M014', 20.0), ('M016', 60.0), ('M017', 60.0), ('M020', 22.5), ('M021', 22.5), ('M022', 15.0)], got [('M006', 80.0), ('M013', 120.0), ('M014', 20.0), ('M015', 80.0), ('M016
FAIL: test_interface_unit.py::test_interface_unit - No module named 'kasse'
FAIL: test_misspelled_names.py::test_misspelled_names - Expected no owed members, got [{'member_id': 'M002', 'amount': '80.00'}]
PASS: test_interfaces.py::test_storage_read_members
PASS: test_interfaces.py::test_storage_write_owed_csv
RESULT passed=18 failed=3

```
