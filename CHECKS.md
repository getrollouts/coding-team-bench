# Check (after skeleton)

Acceptance: 0 of 3 data sets exact, mean 0.0833

```
SET ds11: NOT OK (0.083) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: missing
  duplicates.csv: missing
  audit.csv: 0 of 12 expected rows found, 0 unexpected rows
    missing:    2026-01-11,6,M1543,street,Schulweg 65,Kirchgasse 109
    missing:    2026-03-02,2,M0488,street,Kirchgasse 26,Dorfstrasse 52
    missing:    2026-03-11,5,M6152,status,regular,regular
    missing:    2026-04-01,3,M9172,last_name,Meier,Meier
    missing:    2026-04-22,11,M3499,email,chloe.boesch89@example.ch,new11@example.ch
    missing:    2026-06-23,7,M7630,left,2025-04-05,2026-06-23
    missing:    2026-08-17,12,M8189,status,regular,pensioner
    missing:    2026-08-20,4,M2206,email,,new4@example.ch
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'reason']
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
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
SET ds22: NOT OK (0.083) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: missing
  duplicates.csv: missing
  audit.csv: 0 of 11 expected rows found, 0 unexpected rows
    missing:    2026-04-07,8,M6907,email,tina.schneider82@example.ch,new8@example.ch
    missing:    2026-04-14,7,M5379,email,felix.gerber62@example.ch,new7@example.ch
    missing:    2026-05-24,12,M7002,iban,CH0926267904830671336,CH5171304990838588866
    missing:    2026-06-12,10,M5349,status,regular,regular
    missing:    2026-06-16,5,M5234,street,Dorfstrasse 42,Bahnhofstrasse 9
    missing:    2026-09-17,6,M7520,email,simon.roth16@example.ch,new6@example.ch
    missing:    2026-10-09,9,M7002,last_name,Schneider,Meier
    missing:    2026-10-18,3,M2935,status,regular,regular
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'reason']
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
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
SET ds33: NOT OK (0.083) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: missing
  duplicates.csv: missing
  audit.csv: 0 of 12 expected rows found, 0 unexpected rows
    missing:    2026-01-01,6,M3325,street,Hauptstrasse 35,Kirchgasse 103
    missing:    2026-01-13,7,M5798,left,,2026-01-13
    missing:    2026-04-25,8,M0105,email,ines.boesch3@example.ch,new8@example.ch
    missing:    2026-05-06,12,M5924,status,student,pensioner
    missing:    2026-06-04,11,M8110,iban,,CH4485464331992519657
    missing:    2026-07-10,5,M0549,left,,2026-07-10
    missing:    2026-07-22,2,M5974,left,2025-08-18,2026-07-22
    missing:    2026-07-28,4,M1819,last_name,Bachmann,Studer
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'reason']
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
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
ACCEPTANCE exact=0 of=3 mean=0.0833

```
