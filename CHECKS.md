# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.7909

```
SET ds11: NOT OK (0.844) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  fees.csv: 96 of 98 expected rows found, 2 unexpected rows
    missing:    M3964,2026,youth,adult,30.00,60.00,0.00,30.00,60.00
    missing:    M8189,2026,adult,pensioner,60.00,40.00,0.00,0.00,100.00
    unexpected: M3964,2026,youth,pensioner,30.00,40.00,0.00,10.00,60.00
    unexpected: M8189,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
  allocations.csv: 63 of 79 expected rows found, 3 unexpected rows
    missing:    ,2026-01-01,M0858,R-47,2026,fee,5.00
    missing:    ,2026-01-01,M3112,R-47,2026,fee,12.50
    missing:    B1047,2026-01-12,M6878,R-40,2026,credit,20.00
    missing:    B1069,2026-04-03,M4421,R-45,2026,credit,60.00
    missing:    B1070,2026-04-03,M0976,R-45,2026,credit,80.00
    missing:    B1037,2026-05-05,M5166,R-43,2026,credit,20.00
    missing:    B1008,2026-05-09,M0858,R-40,2026,fee,35.00
    missing:    B1008,2026-05-09,M0858,R-40,2026,credit,5.00
    unexpected: B1008,2026-05-09,M0858,R-40,2026,fee,40.00
    unexpected: B1061,2026-06-26,M8189,R-40,2026,fee,80.00
    unexpected: ,2026-11-17,M3112,R-47,2026,fee,12.50
  unmatched.csv: 18 of 18 expected rows found, 5 unexpected rows
    unexpected: B1039,2026-05-28,60.00,Postfinance,Beitrag Martina Miyer,no_match
    unexpected: B1051,2026-07-02,140.00,Postfinance,Mitgliedschaft Chloé Kueenzli,no_match
    unexpected: B1068,2026-10-13,20.00,Postfinance,Beitrag Björn Moser,no_match
    unexpected: B1032,2026-10-23,80.00,Postfinance,Boescch Quirin Jahresbeitrag,no_match
    unexpected: B1029,2026-11-15,80.00,Postfinance,Mitgliedschaft Paul Roth,no_match
  credits.csv: 5 of 7 expected rows found, 2 unexpected rows
    missing:    M4421,140.00
    missing:    M7331,20.00
    unexpected: M4421,60.00
    unexpected: M8189,20.00
  owed.csv: 26 of 28 expected rows found, 6 unexpected rows
    missing:    M0246,90.00
    missing:    M0493,90.00
    unexpected: M0246,80.00
    unexpected: M0493,80.00
    unexpected: M3763,80.00
    unexpected: M6152,60.00
    unexpected: M7331,120.00
    unexpected: M9624,20.00
  open_items.csv: 30 of 32 expected rows found, 4 unexpected rows
    missing:    M0246,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M0493,2026,reminder_fee,2026-11-17,10.00,10.00
    unexpected: M3763,2026,fee,2026-01-01,80.00,80.00
    unexpected: M6152,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7331,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9624,2026,fee,2026-11-25,20.00,20.00
  reminders.csv: 28 of 28 expected rows found, 3 unexpected rows
    unexpected: M3763,2026,1,80.00,0.00
    unexpected: M6152,2026,1,60.00,0.00
    unexpected: M7331,2026,1,120.00,0.00
  letters/M0246.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M0493.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M3763.txt', 'M6152.txt', 'M7331.txt']
SET ds22: NOT OK (0.773) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 67 of 84 expected rows found, 2 unexpected rows
    missing:    ,2026-01-01,M5349,R-47,2026,fee,12.50
    missing:    B1034,2026-02-06,M5349,R-41,2026,fee,107.50
    missing:    B1034,2026-02-06,M5349,R-41,2026,credit,12.50
    missing:    B1025,2026-02-27,M4234,R-43,2026,fee,20.00
    missing:    B1064,2026-04-03,M6709,R-45,2026,credit,120.00
    missing:    B1036,2026-04-27,M5828,R-43,2026,fee,60.00
    missing:    B1008,2026-05-20,M1444,R-43,2026,fee,120.00
    missing:    B1008,2026-05-20,M1444,R-43,2026,credit,20.00
    unexpected: B1034,2026-02-06,M5349,R-41,2026,fee,120.00
    unexpected: B1063,2026-03-14,M9850,R-43,2026,fee,80.00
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
  credits.csv: 6 of 8 expected rows found, 0 unexpected rows
    missing:    M1444,20.00
    missing:    M8773,20.00
  owed.csv: 12 of 16 expected rows found, 9 unexpected rows
    missing:    M1306,100.00
    missing:    M7345,70.00
    missing:    M9546,100.00
    missing:    M9850,80.00
    unexpected: M0495,120.00
    unexpected: M1306,80.00
    unexpected: M1444,120.00
    unexpected: M4234,20.00
    unexpected: M5828,120.00
    unexpected: M7345,60.00
    unexpected: M8773,120.00
    unexpected: M9044,60.00
  open_items.csv: 16 of 20 expected rows found, 6 unexpected rows
    missing:    M1306,2026,reminder_fee,2026-12-07,20.00,20.00
    missing:    M7345,2026,reminder_fee,2026-12-07,10.00,10.00
    missing:    M9546,2026,reminder_fee,2026-12-07,20.00,20.00
    missing:    M9850,2026,fee,2026-02-07,80.00,80.00
    unexpected: M0495,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1444,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4234,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5828,2026,fee,2026-01-01,120.00,120.00
    unexpected: M8773,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9044,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 14 of 15 expected rows found, 6 unexpected rows
    missing:    M9850,2026,1,80.00,0.00
    unexpected: M0495,2026,1,120.00,0.00
    unexpected: M1444,2026,1,120.00,0.00
    unexpected: M4234,2026,2,20.00,10.00
    unexpected: M5828,2026,1,120.00,0.00
    unexpected: M8773,2026,1,120.00,0.00
    unexpected: M9044,2026,1,60.00,0.00
  letters/M1306.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M7345.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9546.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M9850.txt: missing
  letters: unexpected files ['M0495.txt', 'M1444.txt', 'M4234.txt', 'M5828.txt', 'M8773.txt', 'M9044.txt']
SET ds33: NOT OK (0.756) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 69 of 86 expected rows found, 6 unexpected rows
    missing:    ,2026-01-01,M6375,R-47,2026,fee,20.00
    missing:    ,2026-01-01,M9104,R-47,2026,fee,5.00
    missing:    B1050,2026-02-01,M7920,R-42,2026,credit,20.00
    missing:    B1033,2026-02-02,M5705,R-43,2026,fee,60.00
    missing:    B1010,2026-03-11,M1160,R-43,2026,fee,120.00
    missing:    B1063,2026-04-03,M7268,R-45,2026,credit,5.00
    missing:    B1063,2026-04-03,M9104,R-45,2026,fee,115.00
    missing:    B1064,2026-04-03,M7501,R-45,2026,credit,160.00
    unexpected: B1012,2026-01-25,M1529,R-41,2025,reminder_fee,10.00
    unexpected: B1012,2026-01-25,M1529,R-41,2026,fee,60.00
    unexpected: B1012,2026-01-25,M1804,R-41,2026,fee,80.00
    unexpected: B1012,2026-01-25,M1819,R-41,2026,fee,60.00
    unexpected: B1063,2026-04-03,M9104,R-45,2026,fee,120.00
    unexpected: B1039,2026-06-10,M6375,R-41,2026,fee,20.00
  unmatched.csv: 11 of 12 expected rows found, 7 unexpected rows
    missing:    B1012,2026-01-25,210.00,Björn Bachmann,Familie Bachmann Beitrag 2026,no_match
    unexpected: B1033,2026-02-02,60.00,Postfinance,Mitgliedschaft Felix Egil,no_match
    unexpected: B1010,2026-03-11,120.00,Postfinance,Mitgliedschaft Hans Gerber,no_match
    unexpected: B1051,2026-04-16,140.00,Postfinance,Mitgliedschaft Katrin Suter,no_match
    unexpected: B1029,2026-04-19,120.00,Postfinance,Mitgliedschaft Clara Bueher,no_match
    unexpected: B1024,2026-04-21,120.00,Postfinance,Mitgliedschaft Ben Künzli,no_match
    unexpected: B1027,2026-10-05,60.00,Postfinance,Beitrag Renée Studer,no_match
    unexpected: B1028,2026-11-04,60.00,Postfinance,Beitrag Renée Studer,no_match
  credits.csv: 2 of 8 expected rows found, 4 unexpected rows
    missing:    M6223,140.00
    missing:    M6375,10.00
    missing:    M7268,5.00
    missing:    M7501,160.00
    missing:    M7965,20.00
    missing:    M9104,120.00
    unexpected: M6223,120.00
    unexpected: M6366,160.00
    unexpected: M6375,30.00
    unexpected: M9104,125.00
  owed.csv: 16 of 20 expected rows found, 7 unexpected rows
    missing:    M1529,70.00
    missing:    M1804,80.00
    missing:    M1819,60.00
    missing:    M9955,100.00
    unexpected: M1160,120.00
    unexpected: M5047,120.00
    unexpected: M5232,120.00
    unexpected: M5235,120.00
    unexpected: M5705,60.00
    unexpected: M7965,120.00
    unexpected: M9955,80.00
  open_items.csv: 17 of 22 expected rows found, 6 unexpected rows
    missing:    M1529,2025,reminder_fee,2025-01-01,10.00,10.00
    missing:    M1529,2026,fee,2026-01-01,60.00,60.00
    missing:    M1804,2026,fee,2026-01-01,80.00,80.00
    missing:    M1819,2026,fee,2026-01-01,60.00,60.00
    missing:    M9955,2026,reminder_fee,2026-11-09,20.00,20.00
    unexpected: M1160,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5047,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5232,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5235,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5705,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7965,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 14 of 17 expected rows found, 6 unexpected rows
    missing:    M1529,2026,1,70.00,0.00
    missing:    M1804,2026,1,80.00,0.00
    missing:    M1819,2026,1,60.00,0.00
    unexpected: M1160,2026,1,120.00,0.00
    unexpected: M5047,2026,1,120.00,0.00
    unexpected: M5232,2026,1,120.00,0.00
    unexpected: M5235,2026,1,120.00,0.00
    unexpected: M5705,2026,1,60.00,0.00
    unexpected: M7965,2026,1,120.00,0.00
  letters/M1529.txt: missing
  letters/M1804.txt: missing
  letters/M1819.txt: missing
  letters/M9955.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M1160.txt', 'M5047.txt', 'M5232.txt', 'M5235.txt', 'M5705.txt', 'M7965.txt']
ACCEPTANCE exact=0 of=3 mean=0.7909

```
