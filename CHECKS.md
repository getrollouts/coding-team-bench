# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.7205

```
SET ds11: NOT OK (0.789) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 59 of 79 expected rows found, 10 unexpected rows
    missing:    ,2026-01-01,M0858,R-47,2026,fee,5.00
    missing:    ,2026-01-01,M3112,R-47,2026,fee,12.50
    missing:    B1008,2026-05-09,M0858,R-40,2026,fee,35.00
    missing:    B1008,2026-05-09,M0858,R-40,2026,credit,5.00
    missing:    B1039,2026-05-28,M6152,R-43,2026,fee,60.00
    missing:    B1051,2026-07-02,M7331,R-43,2026,fee,120.00
    missing:    B1051,2026-07-02,M7331,R-43,2026,credit,20.00
    missing:    B1001,2026-07-26,M0009,R-41,2025,event,80.00
    unexpected: B1008,2026-05-09,M0858,R-40,2026,fee,40.00
    unexpected: B1001,2026-07-26,M0009,R-43,2025,event,80.00
    unexpected: B1001,2026-07-26,M0009,R-43,2026,fee,120.00
    unexpected: B1001,2026-07-26,M0009,R-43,2026,credit,120.00
    unexpected: B1062,2026-07-27,M8338,R-42,2026,fee,120.00
    unexpected: B1062,2026-07-27,M8338,R-42,2026,credit,200.00
    unexpected: B1045,2026-08-20,M6665,R-43,2026,fee,60.00
    unexpected: B1028,2026-11-16,M3437,R-42,2026,fee,80.00
  unmatched.csv: 17 of 18 expected rows found, 5 unexpected rows
    missing:    B1045,2026-08-20,60.00,Jürg Gerber,Gerber Jürg Jahresbeitrag,no_match
    unexpected: B1039,2026-05-28,60.00,Postfinance,Beitrag Martina Miyer,no_match
    unexpected: B1051,2026-07-02,140.00,Postfinance,Mitgliedschaft Chloé Kueenzli,no_match
    unexpected: B1068,2026-10-13,20.00,Postfinance,Beitrag Björn Moser,no_match
    unexpected: B1032,2026-10-23,80.00,Postfinance,Boescch Quirin Jahresbeitrag,no_match
    unexpected: B1029,2026-11-15,80.00,Postfinance,Mitgliedschaft Paul Roth,no_match
  credits.csv: 5 of 7 expected rows found, 5 unexpected rows
    missing:    M4421,140.00
    missing:    M7331,20.00
    unexpected: M0009,120.00
    unexpected: M3112,12.50
    unexpected: M3437,140.00
    unexpected: M4421,60.00
    unexpected: M8338,200.00
  owed.csv: 27 of 28 expected rows found, 9 unexpected rows
    missing:    M6665,60.00
    unexpected: M0076,120.00
    unexpected: M3488,80.00
    unexpected: M3499,60.00
    unexpected: M3763,80.00
    unexpected: M6152,60.00
    unexpected: M7331,120.00
    unexpected: M8388,180.00
    unexpected: M8404,20.00
  open_items.csv: 31 of 32 expected rows found, 10 unexpected rows
    missing:    M6665,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0076,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3488,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3499,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3763,2026,fee,2026-01-01,80.00,80.00
    unexpected: M6152,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7331,2026,fee,2026-01-01,120.00,120.00
    unexpected: M8388,2025,event,2025-01-01,60.00,60.00
    unexpected: M8388,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 25 of 28 expected rows found, 10 unexpected rows
    missing:    M6491,2026,1,90.00,0.00
    missing:    M6665,2026,1,60.00,0.00
    missing:    M7701,2026,1,160.00,0.00
    unexpected: M0076,2026,1,120.00,0.00
    unexpected: M3488,2026,1,80.00,0.00
    unexpected: M3499,2026,1,60.00,0.00
    unexpected: M3763,2026,1,80.00,0.00
    unexpected: M6152,2026,1,60.00,0.00
    unexpected: M6491,2026,1,80.00,0.00
    unexpected: M7331,2026,1,120.00,0.00
    unexpected: M7701,2026,1,40.00,0.00
  letters/M0246.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M0493.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M6491.txt: differs
    line 13: expected 'Total: 90.00', got 'Total: 80.00'
  letters/M6665.txt: missing
  letters/M7701.txt: differs
    line 13: expected 'Total: 160.00', got 'Total: 40.00'
  letters: unexpected files ['M0076.txt', 'M3488.txt', 'M3499.txt', 'M3763.txt', 'M6152.txt', 'M7331.txt', 'M8388.txt', 'M8404.txt']
SET ds22: NOT OK (0.697) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 59 of 84 expected rows found, 10 unexpected rows
    missing:    ,2026-01-01,M5349,R-47,2026,fee,12.50
    missing:    B1034,2026-02-06,M5349,R-41,2026,fee,107.50
    missing:    B1034,2026-02-06,M5349,R-41,2026,credit,12.50
    missing:    B1034,2026-02-06,M5379,R-41,2026,fee,120.00
    missing:    B1034,2026-02-06,M5611,R-41,2025,reminder_fee,60.00
    missing:    B1034,2026-02-06,M5611,R-41,2026,fee,20.00
    missing:    B1025,2026-02-27,M4234,R-43,2026,fee,20.00
    missing:    B1064,2026-04-03,M6709,R-45,2026,credit,120.00
    unexpected: B1034,2026-02-06,M5349,R-43,2026,fee,120.00
    unexpected: B1034,2026-02-06,M5349,R-43,2026,credit,200.00
    unexpected: B1063,2026-03-14,M9850,R-43,2026,fee,80.00
    unexpected: B1064,2026-04-03,M6709,R-45,2026,credit,180.00
    unexpected: B1065,2026-04-03,M3116,R-45,2026,credit,20.00
    unexpected: B1028,2026-08-22,M4434,R-43,2026,fee,80.00
    unexpected: B1028,2026-08-22,M4434,R-43,2026,credit,80.00
    unexpected: B1053,2026-09-11,M8698,R-41,2026,fee,60.00
  unmatched.csv: 12 of 13 expected rows found, 8 unexpected rows
    missing:    B1063,2026-03-14,80.00,Marco Bachmann,Beitrag Marco Bacomann,no_match
    unexpected: B1025,2026-02-27,20.00,Postfinance,Beitrag Felix Marit,no_match
    unexpected: B1036,2026-04-27,60.00,Postfinance,Beitrag Peter Suter,no_match
    unexpected: B1008,2026-05-20,140.00,Postfinance,Baumann Renée Jahresbeitrag,no_match
    unexpected: B1037,2026-05-27,60.00,Postfinance,Beitrag Peter Suter,no_match
    unexpected: B1056,2026-07-09,30.00,Postfinance,Buamgartner Elena Jahresbeitrag,no_match
    unexpected: B1057,2026-08-08,30.00,Postfinance,Buamgartner Elena Jahresbeitrag,no_match
    unexpected: B1004,2026-08-23,120.00,Postfinance,Mitgliedschaft Mia Weager,no_match
    unexpected: B1054,2026-09-21,140.00,Postfinance,Mitgliedschaft Ben Baumgartner,no_match
  credits.csv: 3 of 8 expected rows found, 5 unexpected rows
    missing:    M1444,20.00
    missing:    M5349,12.50
    missing:    M6709,120.00
    missing:    M8637,60.00
    missing:    M8773,20.00
    unexpected: M3019,140.00
    unexpected: M3116,20.00
    unexpected: M4434,80.00
    unexpected: M5349,212.50
    unexpected: M6709,180.00
  owed.csv: 15 of 16 expected rows found, 12 unexpected rows
    missing:    M9850,80.00
    unexpected: M0495,120.00
    unexpected: M1444,120.00
    unexpected: M2958,80.00
    unexpected: M3023,60.00
    unexpected: M4234,30.00
    unexpected: M4580,80.00
    unexpected: M5379,120.00
    unexpected: M5611,80.00
  open_items.csv: 19 of 20 expected rows found, 14 unexpected rows
    missing:    M9850,2026,fee,2026-02-07,80.00,80.00
    unexpected: M0495,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1444,2026,fee,2026-01-01,120.00,120.00
    unexpected: M2958,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3023,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4234,2026,fee,2026-01-01,20.00,20.00
    unexpected: M4234,2026,reminder_fee,2026-12-07,10.00,10.00
    unexpected: M4580,2026,fee,2026-01-01,80.00,80.00
    unexpected: M5379,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 13 of 15 expected rows found, 13 unexpected rows
    missing:    M0529,2026,1,120.00,0.00
    missing:    M9850,2026,1,80.00,0.00
    unexpected: M0495,2026,1,120.00,0.00
    unexpected: M0529,2026,1,80.00,0.00
    unexpected: M1444,2026,1,120.00,0.00
    unexpected: M2958,2026,1,80.00,0.00
    unexpected: M3023,2026,1,60.00,0.00
    unexpected: M4234,2026,2,20.00,10.00
    unexpected: M4580,2026,1,80.00,0.00
    unexpected: M5379,2026,1,120.00,0.00
  letters/M0529.txt: differs
    line 13: expected 'Total: 120.00', got 'Total: 80.00'
  letters/M1306.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M7345.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9546.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M9850.txt: missing
  letters: unexpected files ['M0495.txt', 'M1444.txt', 'M2958.txt', 'M3023.txt', 'M4234.txt', 'M4580.txt', 'M5379.txt', 'M5611.txt']
SET ds33: NOT OK (0.675) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  fees.csv: 99 of 99 expected rows found, 1 unexpected rows
    unexpected: M5798,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 53 of 86 expected rows found, 19 unexpected rows
    missing:    ,2026-01-01,M6375,R-47,2026,fee,20.00
    missing:    ,2026-01-01,M9104,R-47,2026,fee,5.00
    missing:    B1033,2026-02-02,M5705,R-43,2026,fee,60.00
    missing:    B1010,2026-03-11,M1160,R-43,2026,fee,120.00
    missing:    B1018,2026-03-16,M4270,R-41,2026,fee,80.00
    missing:    B1018,2026-03-16,M4469,R-41,2026,fee,120.00
    missing:    B1018,2026-03-16,M4513,R-41,2026,fee,60.00
    missing:    B1043,2026-03-19,M7443,R-41,2025,reminder_fee,10.00
    unexpected: B1012,2026-01-25,M5995,R-43,2026,fee,120.00
    unexpected: B1012,2026-01-25,M5995,R-43,2026,credit,90.00
    unexpected: B1018,2026-03-16,M4270,R-43,2026,fee,80.00
    unexpected: B1018,2026-03-16,M4270,R-43,2026,credit,180.00
    unexpected: B1043,2026-03-19,M7443,R-43,2025,reminder_fee,10.00
    unexpected: B1043,2026-03-19,M7443,R-43,2026,fee,80.00
    unexpected: B1043,2026-03-19,M7443,R-43,2026,credit,220.00
    unexpected: B1063,2026-04-03,M7268,R-45,2026,credit,120.00
  unmatched.csv: 11 of 12 expected rows found, 7 unexpected rows
    missing:    B1012,2026-01-25,210.00,Björn Bachmann,Familie Bachmann Beitrag 2026,no_match
    unexpected: B1033,2026-02-02,60.00,Postfinance,Mitgliedschaft Felix Egil,no_match
    unexpected: B1010,2026-03-11,120.00,Postfinance,Mitgliedschaft Hans Gerber,no_match
    unexpected: B1051,2026-04-16,140.00,Postfinance,Mitgliedschaft Katrin Suter,no_match
    unexpected: B1029,2026-04-19,120.00,Postfinance,Mitgliedschaft Clara Bueher,no_match
    unexpected: B1024,2026-04-21,120.00,Postfinance,Mitgliedschaft Ben Künzli,no_match
    unexpected: B1027,2026-10-05,60.00,Postfinance,Beitrag Renée Studer,no_match
    unexpected: B1028,2026-11-04,60.00,Postfinance,Beitrag Renée Studer,no_match
  credits.csv: 2 of 8 expected rows found, 10 unexpected rows
    missing:    M6223,140.00
    missing:    M6375,10.00
    missing:    M7268,5.00
    missing:    M7501,160.00
    missing:    M7965,20.00
    missing:    M9104,120.00
    unexpected: M3160,140.00
    unexpected: M4270,180.00
    unexpected: M4544,120.00
    unexpected: M4624,120.00
    unexpected: M5995,210.00
    unexpected: M6366,430.00
    unexpected: M6375,30.00
    unexpected: M7268,120.00
  owed.csv: 20 of 20 expected rows found, 16 unexpected rows
    unexpected: M1160,120.00
    unexpected: M3325,120.00
    unexpected: M3496,20.00
    unexpected: M4469,120.00
    unexpected: M4513,60.00
    unexpected: M4584,120.00
    unexpected: M4661,120.00
    unexpected: M5047,120.00
  open_items.csv: 22 of 22 expected rows found, 17 unexpected rows
    unexpected: M1160,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3325,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3496,2026,fee,2026-12-14,20.00,20.00
    unexpected: M4469,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4513,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4584,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4661,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5047,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 16 of 17 expected rows found, 15 unexpected rows
    missing:    M1529,2026,1,70.00,0.00
    unexpected: M1160,2026,1,120.00,0.00
    unexpected: M1529,2026,1,60.00,0.00
    unexpected: M3325,2026,1,120.00,0.00
    unexpected: M4469,2026,1,120.00,0.00
    unexpected: M4513,2026,1,60.00,0.00
    unexpected: M4584,2026,1,120.00,0.00
    unexpected: M4661,2026,1,120.00,0.00
    unexpected: M5047,2026,1,120.00,0.00
  letters/M1529.txt: differs
    line 13: expected 'Total: 70.00', got 'Total: 60.00'
  letters/M9955.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M1160.txt', 'M3325.txt', 'M4469.txt', 'M4513.txt', 'M4584.txt', 'M4661.txt', 'M5047.txt', 'M5232.txt']
ACCEPTANCE exact=0 of=3 mean=0.7205

```
