# CI result (after merge round 0)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: OK, owed.csv was written

```
rc=0
--- output files:
owed.csv
reminder_M006.txt
reminder_M012.txt
reminder_M013.txt
reminder_M014.txt
reminder_M015.txt
reminder_M016.txt
reminder_M017.txt
reminder_M020.txt
reminder_M022.txt
reminder_M024.txt
summary.txt
--- owed.csv:
member_id,amount
M006,80.00
M012,120.00
M013,120.00
M014,20.00
M015,80.00
M016,60.00
M017,60.00
M020,60.00
M022,40.00
M024,120.00
--- log (last lines):
Reference year: 2026
Computed fees for 24 members
Matched payments for 24 members, 6 unmatched
Done. Output written to /tmp/ci_out

```
