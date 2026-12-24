# Check (after 5 merges)

Acceptance: 0 of 3 data sets exact, mean 0.4346

```
SET ds11: NOT OK (0.440) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: 29 of 32 expected rows found, 66 unexpected rows
    missing:    M0246,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M0493,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M3112,2026,fee,2026-01-01,120.00,107.50
    unexpected: M0009,2025,event,2025-01-01,80.00,80.00
    unexpected: M0009,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0076,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0488,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0585,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0687,2026,fee,2026-01-01,40.00,40.00
    unexpected: M0858,2026,fee,2026-09-19,40.00,40.00
    unexpected: M0976,2026,fee,2026-01-06,80.00,80.00
  reminders.csv: missing
  letters/M0180.txt: missing
  letters/M0246.txt: missing
  letters/M0277.txt: missing
  letters/M0493.txt: missing
  letters/M1428.txt: missing
  letters/M1543.txt: missing
  letters/M1656.txt: missing
  letters/M1769.txt: missing
  letters/M1909.txt: missing
  letters/M2581.txt: missing
  letters/M3112.txt: missing
  letters/M3117.txt: missing
  letters/M3201.txt: missing
  letters/M3964.txt: missing
  letters/M5346.txt: missing
  letters/M6470.txt: missing
  letters/M6491.txt: missing
  letters/M6665.txt: missing
  letters/M7317.txt: missing
  letters/M7403.txt: missing
  letters/M7493.txt: missing
  letters/M7618.txt: missing
  letters/M7701.txt: missing
  letters/M8321.txt: missing
  letters/M9278.txt: missing
  letters/M9683.txt: missing
  letters/M9756.txt: missing
  letters/M9825.txt: missing
SET ds22: NOT OK (0.431) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: 17 of 20 expected rows found, 72 unexpected rows
    missing:    M1306,2026,reminder_fee,2026-12-07,20.00,20.00
    missing:    M7345,2026,reminder_fee,2026-12-07,10.00,10.00
    missing:    M9546,2026,reminder_fee,2026-12-07,20.00,20.00
    unexpected: M0111,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0350,2026,fee,2026-11-23,30.00,30.00
    unexpected: M0413,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0495,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0794,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0814,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0952,2026,fee,2026-03-15,80.00,80.00
    unexpected: M1003,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: missing
  letters/M0387.txt: missing
  letters/M0529.txt: missing
  letters/M1306.txt: missing
  letters/M1484.txt: missing
  letters/M1976.txt: missing
  letters/M2331.txt: missing
  letters/M3032.txt: missing
  letters/M6509.txt: missing
  letters/M7345.txt: missing
  letters/M7520.txt: missing
  letters/M9197.txt: missing
  letters/M9546.txt: missing
  letters/M9660.txt: missing
  letters/M9759.txt: missing
  letters/M9850.txt: missing
SET ds33: NOT OK (0.433) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: 21 of 22 expected rows found, 74 unexpected rows
    missing:    M9955,2026,reminder_fee,2026-11-09,20.00,20.00
    unexpected: M0105,2026,fee,2026-03-14,120.00,120.00
    unexpected: M0159,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0243,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0540,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0918,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0944,2026,fee,2026-09-22,40.00,40.00
    unexpected: M1038,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1160,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: missing
  letters/M0050.txt: missing
  letters/M0549.txt: missing
  letters/M1086.txt: missing
  letters/M1529.txt: missing
  letters/M1804.txt: missing
  letters/M1819.txt: missing
  letters/M3039.txt: missing
  letters/M3056.txt: missing
  letters/M3822.txt: missing
  letters/M3977.txt: missing
  letters/M5245.txt: missing
  letters/M5867.txt: missing
  letters/M5924.txt: missing
  letters/M5974.txt: missing
  letters/M8491.txt: missing
  letters/M8597.txt: missing
  letters/M9955.txt: missing
ACCEPTANCE exact=0 of=3 mean=0.4346

```
