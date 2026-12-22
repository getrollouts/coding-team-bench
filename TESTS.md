# Checks (solo session 10)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: no RESULT line found

```
rc=0
--- owed.csv:
member_id,amount
M013,120
M014,20.0
M016,120
M017,60
M020,60.0
M022,40.0
--- run.sh log (last lines):
Processing complete. Results written to /tmp/ci_out
Members: 24, Payments: 17
Members still owed: 6
Unmatched payments: 2
--- tests:
tests exit code: 0
Running test_output.py...

All tests passed!

```
