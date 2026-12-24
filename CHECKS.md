# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.9720

```
SET ds11: NOT OK (0.992) wrong outputs: open_items.csv
  open_items.csv: 32 of 32 expected rows found, 0 unexpected rows, order differs
SET ds22: NOT OK (0.933) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 84 of 84 expected rows found, 1 unexpected rows
    unexpected: B1063,2026-03-14,M9850,R-43,2026,fee,80.00
  unmatched.csv: 12 of 13 expected rows found, 0 unexpected rows
    missing:    B1063,2026-03-14,80.00,Marco Bachmann,Beitrag Marco Bacomann,no_match
  owed.csv: 15 of 16 expected rows found, 0 unexpected rows
    missing:    M9850,80.00
  open_items.csv: 19 of 20 expected rows found, 0 unexpected rows
    missing:    M9850,2026,fee,2026-02-07,80.00,80.00
  reminders.csv: 14 of 15 expected rows found, 0 unexpected rows
    missing:    M9850,2026,1,80.00,0.00
  letters/M9850.txt: missing
SET ds33: NOT OK (0.992) wrong outputs: allocations.csv
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
ACCEPTANCE exact=0 of=3 mean=0.9720

```
