# CI result (solo session 3)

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
reminder_M020.txt
reminder_M021.txt
reminder_M022.txt
summary.txt
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,60.0
M017,60.0
M020,22.5
M021,22.5
M022,15.0
--- log (last lines):
Processing complete. 7 members still owe money.
Total owed: 320.00
Unmatched payments: 2

```
