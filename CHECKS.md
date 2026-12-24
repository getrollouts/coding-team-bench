# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.9683

```
SET ds11: NOT OK (0.977) wrong outputs: fees.csv, letters
  fees.csv: 87 of 98 expected rows found, 0 unexpected rows
    missing:    M1197,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M1393,2026,,youth,0.00,30.00,0.00,30.00,0.00
    missing:    M3125,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M4037,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M4162,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M4820,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M5099,2026,,youth,0.00,30.00,0.00,30.00,0.00
    missing:    M5520,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  letters/M0246.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M0493.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
SET ds22: NOT OK (0.955) wrong outputs: fees.csv, allocations.csv, letters
  fees.csv: 83 of 98 expected rows found, 0 unexpected rows
    missing:    M0606,2026,youth,,30.00,0.00,0.00,30.00,0.00
    missing:    M0805,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M1030,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M1615,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M3029,2026,,youth,0.00,30.00,0.00,30.00,0.00
    missing:    M5120,2026,,youth,0.00,30.00,0.00,30.00,0.00
    missing:    M5486,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M5664,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  allocations.csv: 84 of 84 expected rows found, 0 unexpected rows, order differs
  letters/M1306.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M7345.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9546.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
SET ds33: NOT OK (0.972) wrong outputs: fees.csv, allocations.csv, letters
  fees.csv: 91 of 99 expected rows found, 0 unexpected rows
    missing:    M2030,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M5167,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M6459,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M6659,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M7268,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M8885,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M9170,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M9793,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  letters/M9955.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
ACCEPTANCE exact=0 of=3 mean=0.9683

```
