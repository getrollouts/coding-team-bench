# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.8626

```
SET ds11: NOT OK (0.845) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 75 of 79 expected rows found, 6 unexpected rows
    missing:    B1039,2026-05-28,M6152,R-43,2026,fee,60.00
    missing:    B1051,2026-07-02,M7331,R-43,2026,fee,120.00
    missing:    B1051,2026-07-02,M7331,R-43,2026,credit,20.00
    missing:    B1032,2026-10-23,M4421,R-43,2026,credit,80.00
    unexpected: B1039,2026-05-28,M1393,R-43,2026,credit,60.00
    unexpected: B1051,2026-07-02,M3112,R-43,2026,fee,107.50
    unexpected: B1051,2026-07-02,M3112,R-43,2026,credit,32.50
    unexpected: B1045,2026-08-20,M6665,R-43,2026,fee,60.00
    unexpected: B1032,2026-10-23,M0249,R-43,2026,credit,80.00
    unexpected: B1016,2026-11-16,M0180,R-43,2026,fee,60.00
  unmatched.csv: 16 of 18 expected rows found, 0 unexpected rows
    missing:    B1045,2026-08-20,60.00,Jürg Gerber,Gerber Jürg Jahresbeitrag,no_match
    missing:    B1016,2026-11-16,60.00,Postfinance,Beitrag Daniel Buehelr,no_match
  credits.csv: 4 of 7 expected rows found, 5 unexpected rows
    missing:    M0858,5.00
    missing:    M4421,140.00
    missing:    M7331,20.00
    unexpected: M0249,80.00
    unexpected: M0858,10.00
    unexpected: M1393,60.00
    unexpected: M3112,45.00
    unexpected: M4421,60.00
  owed.csv: 25 of 28 expected rows found, 3 unexpected rows
    missing:    M0180,120.00
    missing:    M3112,107.50
    missing:    M6665,60.00
    unexpected: M0180,60.00
    unexpected: M6152,60.00
    unexpected: M7331,120.00
  open_items.csv: 29 of 32 expected rows found, 3 unexpected rows
    missing:    M0180,2026,fee,2026-01-01,120.00,120.00
    missing:    M3112,2026,fee,2026-01-01,120.00,107.50
    missing:    M6665,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0180,2026,fee,2026-01-01,120.00,60.00
    unexpected: M6152,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7331,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 23 of 28 expected rows found, 5 unexpected rows
    missing:    M0180,2026,1,120.00,0.00
    missing:    M3112,2026,1,107.50,0.00
    missing:    M6491,2026,1,90.00,0.00
    missing:    M6665,2026,1,60.00,0.00
    missing:    M7701,2026,1,160.00,0.00
    unexpected: M0180,2026,1,60.00,0.00
    unexpected: M6152,2026,1,60.00,0.00
    unexpected: M6491,2026,1,80.00,0.00
    unexpected: M7331,2026,1,120.00,0.00
    unexpected: M7701,2026,1,40.00,0.00
  letters/M0180.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M0246.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M0493.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M3112.txt: missing
  letters/M6491.txt: differs
    line 13: expected 'Total: 90.00', got 'Total: 80.00'
  letters/M6665.txt: missing
  letters/M7701.txt: differs
    line 13: expected 'Total: 160.00', got 'Total: 40.00'
  letters: unexpected files ['M6152.txt', 'M7331.txt']
SET ds22: NOT OK (0.888) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 84 of 84 expected rows found, 1 unexpected rows
    unexpected: B1063,2026-03-14,M9850,R-43,2026,fee,80.00
  unmatched.csv: 12 of 13 expected rows found, 0 unexpected rows
    missing:    B1063,2026-03-14,80.00,Marco Bachmann,Beitrag Marco Bacomann,no_match
  credits.csv: 7 of 8 expected rows found, 1 unexpected rows
    missing:    M5349,12.50
    unexpected: M5349,25.00
  owed.csv: 15 of 16 expected rows found, 0 unexpected rows
    missing:    M9850,80.00
  open_items.csv: 19 of 20 expected rows found, 0 unexpected rows
    missing:    M9850,2026,fee,2026-02-07,80.00,80.00
  reminders.csv: 13 of 15 expected rows found, 1 unexpected rows
    missing:    M0529,2026,1,120.00,0.00
    missing:    M9850,2026,1,80.00,0.00
    unexpected: M0529,2026,1,80.00,0.00
  letters/M0529.txt: differs
    line 13: expected 'Total: 120.00', got 'Total: 80.00'
  letters/M1306.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M7345.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9546.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M9850.txt: missing
SET ds33: NOT OK (0.855) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  fees.csv: 99 of 99 expected rows found, 1 unexpected rows
    unexpected: M5798,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 86 of 86 expected rows found, 4 unexpected rows
    unexpected: B1012,2026-01-25,M1529,R-41,2025,reminder_fee,10.00
    unexpected: B1012,2026-01-25,M1529,R-41,2026,fee,60.00
    unexpected: B1012,2026-01-25,M1804,R-41,2026,fee,80.00
    unexpected: B1012,2026-01-25,M1819,R-41,2026,fee,60.00
  unmatched.csv: 11 of 12 expected rows found, 0 unexpected rows
    missing:    B1012,2026-01-25,210.00,Björn Bachmann,Familie Bachmann Beitrag 2026,no_match
  credits.csv: 6 of 8 expected rows found, 2 unexpected rows
    missing:    M6375,10.00
    missing:    M9104,120.00
    unexpected: M6375,30.00
    unexpected: M9104,125.00
  owed.csv: 17 of 20 expected rows found, 0 unexpected rows
    missing:    M1529,70.00
    missing:    M1804,80.00
    missing:    M1819,60.00
  open_items.csv: 18 of 22 expected rows found, 0 unexpected rows
    missing:    M1529,2025,reminder_fee,2025-01-01,10.00,10.00
    missing:    M1529,2026,fee,2026-01-01,60.00,60.00
    missing:    M1804,2026,fee,2026-01-01,80.00,80.00
    missing:    M1819,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 14 of 17 expected rows found, 0 unexpected rows
    missing:    M1529,2026,1,70.00,0.00
    missing:    M1804,2026,1,80.00,0.00
    missing:    M1819,2026,1,60.00,0.00
  letters/M1529.txt: missing
  letters/M1804.txt: missing
  letters/M1819.txt: missing
  letters/M9955.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
ACCEPTANCE exact=0 of=3 mean=0.8626

```
