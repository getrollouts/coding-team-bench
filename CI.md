# CI result (solo session 1)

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
reminder_M022.txt
summary.txt
--- owed.csv:
member_id,amount
M013,120.0
M014,20.0
M016,60.0
M017,60.0
M020,60.0
M022,40.0
--- log (last lines):
  M014: 60.00
  M015: 80.00
  M024: 120.00
  M019: 60.00
  M011: 60.00
  M021: 100.00

Unmatched payments: 2
  50.00 from R. Kunz: Spende Grillfest
  35.00 from Sammelkonto Kuchenverkauf: Kuchenstand Dorffest

Owed.csv written with 6 entries
Done!
Program completed successfully.
Output files are in: /tmp/ci_out

```
