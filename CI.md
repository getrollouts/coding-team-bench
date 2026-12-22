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
  M015 Urs Weber: fee=80.0, paid=80.00, owed=0.00
  M016 Mia Weber: fee=60.0, paid=0.00, owed=60.00
  M017 Daniel Graf: fee=60.0, paid=0.00, owed=60.00
  M018 Elena Rossi: fee=120.0, paid=150.00, owed=0.00
  M019 Kevin Baumann: fee=60.0, paid=60.00, owed=0.00
  M020 Peter Zimmermann: fee=120.0, paid=37.50, owed=60.00 (family F03)
  M021 Sabine Zimmermann: fee=120.0, paid=137.50, owed=0.00 (family F03)
  M022 Tim Zimmermann: fee=80.0, paid=25.00, owed=40.00 (family F03)
  M023 Hans Fischer: fee=0.0, paid=0.00, owed=0.00
  M024 Nadine Lehmann: fee=120.0, paid=120.00, owed=0.00

Matched 15 payments, 2 unmatched

Wrote /tmp/ci_out/owed.csv
Wrote /tmp/ci_out/summary.txt

```
