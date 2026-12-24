# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.6893

```
SET ds11: NOT OK (0.722) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 32 of 79 expected rows found, 43 unexpected rows
    missing:    ,2026-01-01,M0858,R-47,2026,fee,5.00
    missing:    B1010,2026-01-06,M0982,R-43,2026,fee,60.00
    missing:    B1057,2026-01-08,M7630,R-42,2026,fee,40.00
    missing:    B1047,2026-01-12,M6878,R-40,2026,credit,20.00
    missing:    B1023,2026-03-08,M2912,R-41,2026,fee,40.00
    missing:    B1023,2026-03-08,M3026,R-41,2026,fee,100.00
    missing:    B1023,2026-03-08,M3051,R-41,2026,fee,60.00
    missing:    B1033,2026-03-25,M4558,R-42,2026,fee,80.00
    unexpected: ,2026-01-01,M4421,R-47,2026,fee,10.00
    unexpected: B1010,2026-01-06,M0982,R-42,2026,fee,60.00
    unexpected: B1057,2026-01-08,M7630,R-44,2026,fee,40.00
    unexpected: B1047,2026-01-12,M6878,R-40,,credit,20.00
    unexpected: B1023,2026-03-08,M2912,R-42,2026,fee,40.00
    unexpected: B1023,2026-03-08,M2912,R-42,,credit,160.00
    unexpected: B1033,2026-03-25,M4558,R-44,2026,fee,80.00
    unexpected: B1060,2026-03-26,M7795,R-42,2026,fee,60.00
  unmatched.csv: 17 of 18 expected rows found, 5 unexpected rows
    missing:    B1045,2026-08-20,60.00,Jürg Gerber,Gerber Jürg Jahresbeitrag,no_match
    unexpected: B1039,2026-05-28,60.00,Postfinance,Beitrag Martina Miyer,no_match
    unexpected: B1051,2026-07-02,140.00,Postfinance,Mitgliedschaft Chloé Kueenzli,no_match
    unexpected: B1068,2026-10-13,20.00,Postfinance,Beitrag Björn Moser,no_match
    unexpected: B1032,2026-10-23,80.00,Postfinance,Boescch Quirin Jahresbeitrag,no_match
    unexpected: B1029,2026-11-15,80.00,Postfinance,Mitgliedschaft Paul Roth,no_match
  credits.csv: 4 of 7 expected rows found, 15 unexpected rows
    missing:    M0858,5.00
    missing:    M4421,140.00
    missing:    M7331,20.00
    unexpected: M0009,120.00
    unexpected: M0076,200.00
    unexpected: M0858,10.00
    unexpected: M1151,150.00
    unexpected: M1393,80.00
    unexpected: M2912,160.00
    unexpected: M3112,12.50
    unexpected: M3437,140.00
  owed.csv: 27 of 28 expected rows found, 14 unexpected rows
    missing:    M3112,107.50
    unexpected: M1095,140.00
    unexpected: M1364,20.00
    unexpected: M3026,100.00
    unexpected: M3051,60.00
    unexpected: M3112,95.00
    unexpected: M3488,80.00
    unexpected: M3499,60.00
    unexpected: M3763,80.00
  open_items.csv: 29 of 32 expected rows found, 19 unexpected rows
    missing:    M3112,2026,fee,2026-01-01,120.00,107.50
    missing:    M6491,2025,event,2025-01-01,10.00,10.00
    missing:    M7701,2024,event,2024-01-01,120.00,120.00
    unexpected: M1095,2024,fee,,10.00,10.00
    unexpected: M1095,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1095,2026,reminder_fee,2026-11-17,10.00,10.00
    unexpected: M1364,2026,fee,2026-01-01,20.00,20.00
    unexpected: M3026,2026,fee,2026-01-01,100.00,100.00
    unexpected: M3051,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3112,2026,fee,2026-01-01,120.00,95.00
    unexpected: M3488,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 27 of 28 expected rows found, 13 unexpected rows
    missing:    M3112,2026,1,107.50,0.00
    unexpected: M1095,2026,2,130.00,10.00
    unexpected: M1364,2026,1,20.00,0.00
    unexpected: M3026,2026,1,100.00,0.00
    unexpected: M3051,2026,1,60.00,0.00
    unexpected: M3112,2026,1,95.00,0.00
    unexpected: M3488,2026,1,80.00,0.00
    unexpected: M3499,2026,1,60.00,0.00
    unexpected: M3763,2026,1,80.00,0.00
  letters/M3112.txt: differs
    line 10: expected '  2026 fee 107.50', got '  2026 fee 95.00'
  letters: unexpected files ['M1095.txt', 'M1364.txt', 'M3026.txt', 'M3051.txt', 'M3488.txt', 'M3499.txt', 'M3763.txt', 'M6152.txt']
SET ds22: NOT OK (0.646) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 32 of 84 expected rows found, 49 unexpected rows
    missing:    ,2026-01-01,M5349,R-47,2026,fee,12.50
    missing:    B1022,2026-01-08,M3227,R-43,2026,fee,80.00
    missing:    B1052,2026-01-09,M8476,R-43,2026,fee,20.00
    missing:    B1034,2026-02-06,M5349,R-41,2026,fee,107.50
    missing:    B1034,2026-02-06,M5349,R-41,2026,credit,12.50
    missing:    B1034,2026-02-06,M5379,R-41,2026,fee,120.00
    missing:    B1034,2026-02-06,M5611,R-41,2025,reminder_fee,60.00
    missing:    B1034,2026-02-06,M5611,R-41,2026,fee,20.00
    unexpected: ,2026-01-01,M3116,R-47,2026,fee,25.00
    unexpected: B1022,2026-01-08,M3227,R-42,2026,fee,80.00
    unexpected: B1052,2026-01-09,M8476,R-42,2026,fee,20.00
    unexpected: B1034,2026-02-06,M5349,R-42,2026,fee,107.50
    unexpected: B1034,2026-02-06,M5349,R-42,,credit,212.50
    unexpected: B1029,2026-03-02,M4658,R-44,2026,fee,40.00
    unexpected: B1016,2026-03-07,M2935,R-44,2026,fee,80.00
    unexpected: B1063,2026-03-14,M9850,R-42,2026,fee,80.00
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
  credits.csv: 3 of 8 expected rows found, 20 unexpected rows
    missing:    M1444,20.00
    missing:    M5349,12.50
    missing:    M6709,120.00
    missing:    M8637,60.00
    missing:    M8773,20.00
    unexpected: M0814,140.00
    unexpected: M2958,180.00
    unexpected: M3019,140.00
    unexpected: M3023,200.00
    unexpected: M3029,260.00
    unexpected: M3116,45.00
    unexpected: M3302,140.00
    unexpected: M4434,80.00
  owed.csv: 15 of 16 expected rows found, 16 unexpected rows
    missing:    M9850,80.00
    unexpected: M0495,120.00
    unexpected: M0952,80.00
    unexpected: M1003,60.00
    unexpected: M1444,120.00
    unexpected: M3797,80.00
    unexpected: M3912,60.00
    unexpected: M4234,30.00
    unexpected: M4580,80.00
  open_items.csv: 18 of 20 expected rows found, 20 unexpected rows
    missing:    M0529,2024,reminder_fee,2024-01-01,40.00,40.00
    missing:    M9850,2026,fee,2026-02-07,80.00,80.00
    unexpected: M0495,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0529,2024,reminder_fee,,40.00,40.00
    unexpected: M0952,2026,fee,2026-03-15,80.00,80.00
    unexpected: M1003,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1444,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3797,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3912,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4234,2026,fee,2026-01-01,20.00,20.00
  reminders.csv: 14 of 15 expected rows found, 16 unexpected rows
    missing:    M9850,2026,1,80.00,0.00
    unexpected: M0495,2026,1,120.00,0.00
    unexpected: M0952,2026,1,80.00,0.00
    unexpected: M1003,2026,1,60.00,0.00
    unexpected: M1444,2026,1,120.00,0.00
    unexpected: M3797,2026,1,80.00,0.00
    unexpected: M3912,2026,1,60.00,0.00
    unexpected: M4234,2026,2,20.00,10.00
    unexpected: M4580,2026,1,80.00,0.00
  letters/M9850.txt: missing
  letters: unexpected files ['M0495.txt', 'M0952.txt', 'M1003.txt', 'M1444.txt', 'M3797.txt', 'M3912.txt', 'M4234.txt', 'M4580.txt']
SET ds33: NOT OK (0.700) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  allocations.csv: 47 of 86 expected rows found, 64 unexpected rows
    missing:    ,2026-01-01,M6375,R-47,2026,fee,20.00
    missing:    ,2026-01-01,M9104,R-47,2026,fee,5.00
    missing:    B1050,2026-02-01,M7920,R-42,2026,fee,120.00
    missing:    B1050,2026-02-01,M7920,R-42,2026,credit,20.00
    missing:    B1033,2026-02-02,M5705,R-43,2026,fee,60.00
    missing:    B1006,2026-02-11,M0918,R-43,2026,fee,40.00
    missing:    B1057,2026-02-19,M8402,R-42,2024,fee,20.00
    missing:    B1057,2026-02-19,M8402,R-42,2026,fee,30.00
    unexpected: B1008,2026-01-10,M0944,R-41,,credit,120.00
    unexpected: B1008,2026-01-10,M1038,R-41,,credit,40.00
    unexpected: B1012,2026-01-25,M1529,R-42,2025,reminder_fee,10.00
    unexpected: B1012,2026-01-25,M1529,R-42,2026,fee,60.00
    unexpected: B1012,2026-01-25,M1529,R-42,,credit,140.00
    unexpected: B1050,2026-02-01,M7920,R-44,2026,fee,120.00
    unexpected: B1050,2026-02-01,M7920,R-44,,credit,20.00
    unexpected: B1006,2026-02-11,M0918,R-42,2026,fee,40.00
  unmatched.csv: 11 of 12 expected rows found, 7 unexpected rows
    missing:    B1012,2026-01-25,210.00,Björn Bachmann,Familie Bachmann Beitrag 2026,no_match
    unexpected: B1033,2026-02-02,60.00,Postfinance,Mitgliedschaft Felix Egil,no_match
    unexpected: B1010,2026-03-11,120.00,Postfinance,Mitgliedschaft Hans Gerber,no_match
    unexpected: B1051,2026-04-16,140.00,Postfinance,Mitgliedschaft Katrin Suter,no_match
    unexpected: B1029,2026-04-19,120.00,Postfinance,Mitgliedschaft Clara Bueher,no_match
    unexpected: B1024,2026-04-21,120.00,Postfinance,Mitgliedschaft Ben Künzli,no_match
    unexpected: B1027,2026-10-05,60.00,Postfinance,Beitrag Renée Studer,no_match
    unexpected: B1028,2026-11-04,60.00,Postfinance,Beitrag Renée Studer,no_match
  credits.csv: 2 of 8 expected rows found, 35 unexpected rows
    missing:    M6223,140.00
    missing:    M6375,10.00
    missing:    M7268,5.00
    missing:    M7501,160.00
    missing:    M7965,20.00
    missing:    M9104,120.00
    unexpected: M0944,120.00
    unexpected: M1038,40.00
    unexpected: M1529,140.00
    unexpected: M1922,140.00
    unexpected: M1961,180.00
    unexpected: M2019,200.00
    unexpected: M2030,260.00
    unexpected: M2441,160.00
  owed.csv: 19 of 20 expected rows found, 9 unexpected rows
    missing:    M1529,70.00
    unexpected: M1160,120.00
    unexpected: M4469,120.00
    unexpected: M4513,60.00
    unexpected: M4661,120.00
    unexpected: M5047,120.00
    unexpected: M5232,120.00
    unexpected: M5235,120.00
    unexpected: M5705,60.00
  open_items.csv: 19 of 22 expected rows found, 10 unexpected rows
    missing:    M1529,2025,reminder_fee,2025-01-01,10.00,10.00
    missing:    M1529,2026,fee,2026-01-01,60.00,60.00
    missing:    M9793,2025,reminder_fee,2025-01-01,40.00,40.00
    unexpected: M1160,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4469,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4513,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4661,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5047,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5232,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5235,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5705,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 16 of 17 expected rows found, 9 unexpected rows
    missing:    M1529,2026,1,70.00,0.00
    unexpected: M1160,2026,1,120.00,0.00
    unexpected: M4469,2026,1,120.00,0.00
    unexpected: M4513,2026,1,60.00,0.00
    unexpected: M4661,2026,1,120.00,0.00
    unexpected: M5047,2026,1,120.00,0.00
    unexpected: M5232,2026,1,120.00,0.00
    unexpected: M5235,2026,1,120.00,0.00
    unexpected: M5705,2026,1,60.00,0.00
  letters/M1529.txt: missing
  letters: unexpected files ['M1160.txt', 'M4469.txt', 'M4513.txt', 'M4661.txt', 'M5047.txt', 'M5232.txt', 'M5235.txt', 'M5705.txt']
ACCEPTANCE exact=0 of=3 mean=0.6893

```
