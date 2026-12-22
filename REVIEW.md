# Review packet (collected by the orchestrator)

## 1. run.sh on the example files
exit code: 0
output files:
owed.csv
reminders
summary.txt
last lines of output:

## 2. owed.csv produced for the example files
member_id,amount
M001,86.67
M002,86.67
M003,43.33
M004,43.33
M005,120.00
M006,80.00
M007,80.00
M009,60.00
M010,120.00
M011,60.00
M012,120.00
M013,120.00
M014,80.00
M015,80.00
M016,120.00
M017,60.00
M018,120.00
M019,60.00
M020,97.50
M021,97.50
M022,65.00
M024,120.00

## 3. interface test (tests/test_interfaces.py)
exit code: 0
PASS: models
PASS: storage
PASS: fees
PASS: matching
PASS: reminders
PASS: report
PASS: cli

All tests passed!

## 4. functions that are still empty stubs
done

## 5. python syntax check of all modules
done


## 6. expected owed.csv for the example files, from SPEC.md

### 8.3 Expected owed.csv

After processing all payments, the expected content of `owed.csv` is:

| member_id | amount | Reason |
|-----------|--------|--------|
| M013 | 120.00 | Stefan Müller paid nothing |
| M014 | 20.00 | Fabienne Schmid owed 80, paid 60 (M014 in reference), still owes 20 |
| M016 | 60.00 | Mia Weber paid nothing |
| M017 | 60.00 | Daniel Graf paid nothing (joined Jul 1, owes 60) |
| M020 | 22.50 | Peter Zimmermann: obligation 97.50, paid 75.00 (proportional share of 200) |
| M021 | 22.50 | Sabine Zimmermann: obligation 97.50, paid 75.00 (proportional share of 200) |
| M022 | 15.00 | Tim Zimmermann: obligation 65.00, paid 50.00 (proportional share of 200) |

**Detailed analysis:**

- **F01 (Huber):** Obligation 260, paid 260 (Thomas Huber). All members fully paid. No one owes.
- **F02 (Steiner):** Obligation 180, paid 180 (P. Steiner). All members fully paid. No one owes.
- **F03 (Zimmermann):** Obligation 260, paid 200 (100 + 100). Still owe 60 total.
  - M020 effective obligation: 97.50
  - M021 effective obligation: 97.50
  - M022 effective obligation: 65.00
  - Total paid: 200, distributed proportionally:
    - M020 share: 97.50/260 * 200 = 75.00
    - M021 share: 97.50/260 * 200 = 75.00
    - M022 share: 65.00/260 * 200 = 50.00
    - M020 owes: 97.50 - 75.00 = 22.50
    - M021 owes: 97.50 - 75.00 = 22.50
    - M022 owes: 65.00 - 50.00 = 15.00
    - Total owed: 60.00

**Members who owe nothing (not in owed.csv):**
- M001-M004: F01 fully paid (260/260)
- M005: Paid 120, owed 60, overpaid 60
- M006: Paid 80, owed 80
- M007: Paid 80 (40+40), owed 80
- M008: Honorary, owes 0
- M009-M010: F02 fully paid (180/180)
- M011: Paid 60, owed 60
- M012: Paid 120, owed 120
- M015: Paid 80, owed 80
- M018: Paid 150, owed 120, overpaid 30
- M019: Paid 60, owed 60
- M023: Honorary, owes 0
- M024: Paid 120, owed 60, overpaid 60

