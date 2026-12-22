# CI result (solo session 2)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: OK, owed.csv was written

```
rc=0
--- output files:
owed.csv
reminder_M013.txt
reminder_M014.txt
reminder_M016.txt
reminder_M017.txt
reminder_M022.txt
summary.txt
unmatched.csv
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,120.0
M017,60.0
M022,65.0
--- log (last lines):
Processing complete. Results written to /tmp/ci_out
  Members processed: 24
  Payments matched: 15
  Unmatched payments: 2
  Members still owed: 5

```
