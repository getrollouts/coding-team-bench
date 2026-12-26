# Check (solo session 7)

Acceptance: 0 of 3 data sets exact, mean 0.6077

```
t', 'M2167.txt', 'M2424.txt', 'M2524.txt', 'M2827.txt', 'M2968.txt', 'M4772.txt']
  journal.csv: 9 of 195 expected rows found, 187 unexpected rows
    missing:    9,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    missing:    10,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    missing:    13,2026-01-01,1100,3000,80.00,Fee 2026 M1228
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1262
    missing:    15,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1655
    unexpected: 9,2026-01-01,1100,3000,30.00,Fee 2026 M0551
    unexpected: 10,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    unexpected: 11,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    unexpected: 12,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    unexpected: 13,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    unexpected: 14,2026-01-01,1100,3000,80.00,Fee 2026 M1228
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1262
    unexpected: 16,2026-01-01,1100,3000,120.00,Fee 2026 M1575
  trial_balance.csv: 9 of 14 expected rows found, 5 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,6470.00,-6470.00
    missing:    3100,0.00,20.00,-20.00
    unexpected: 1020,19466.00,3848.74,15617.26
    unexpected: 1100,7735.00,5185.00,2550.00
    unexpected: 2100,0.00,320.00,-320.00
    unexpected: 3000,0.00,6600.00,-6600.00
    unexpected: 3100,0.00,30.00,-30.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7908.0, "expenses": 6022.94, "result": 1885.06, "balances": {"1000": 2024.8, "1020": 15617.26, "1100": 2550.0, "2000": -455.0, "2100": -320.0}}
  collections.csv: 3 of 3 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6600.0, "fees_collected": 4720.0, "open_total": 2510.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 320.0, "donations": 203.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-07,M0551,delete,done
    unexpected: P001,2026-11-07,M0551,delete,refused_open_items
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.549) wrong outputs: members_current.csv, duplicates.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M0680,deleted,,2018-05-17,,,,,,F001,regular,1994-12-18,2026-06-10
    unexpected: M0680,deleted,deleted,,,,,,,,deleted,1994-12-18,2026-06-10
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M1567,M6379,name_birth
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M4890,2026,adult,,60.00,0.00,0.00,0.00,60.00
    unexpected: M5778,2026,adult,,60.00,0.00,0.00,0.00,60.00
    unexpected: M9125,2026,pensioner,,40.00,0.00,0.00,0.00,40.00
  allocations.csv: 54 of 86 expected rows found, 12 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1068,2026-02-07,M9859,R-41,2026,fee,120.00
    missing:    B1068,2026-02-07,M9937,R-41,2026,fee,80.00
    missing:    B1062,2026-02-17,M9170,R-43,2026,fee,80.00
    missing:    B1049,2026-03-06,M7287,R-43,2026,fee,60.00
    missing:    B1053,2026-03-21,M7481,R-41,2024,event,80.00
    missing:    B1053,2026-03-21,M7481,R-41,2026,fee,30.00
    unexpected: B1042,2026-01-14,M6577,R-41,2025,fee,120.00
    unexpected: B1042,2026-01-14,M6577,R-41,2026,fee,80.00
    unexpected: B1062,2026-02-17,M9125,R-41,2026,fee,40.00
    unexpected: B1062,2026-02-17,M9170,R-41,2026,fee,40.00
    unexpected: B1069,2026-04-03,M7640,R-45,2026,fee,60.00
    unexpected: B1017,2026-05-10,M3313,R-41,2026,fee,80.00
    unexpected: B1024,2026-06-10,M3873,R-41,2026,fee,20.00
    unexpected: B1055,2026-08-16,M9125,R-41,2026,credit,55.00
  unmatched.csv: 13 of 14 expected rows found, 6 unexpected rows
    missing:    B1017,2026-05-10,80.00,Stefan Steiner,Steiner Stefan Jahresbeitrag,no_match
    unexpected: B1049,2026-03-06,60.00,Postfinance,Mitgliedschaft Werner Zimmermann,no_match
    unexpected: B1050,2026-04-05,60.00,Postfinance,Mitgliedschaft Werner Zimmermann,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1044,2026-10-09,40.00,Postfinance,Mitgliedschaft Anna Bueler,no_match
    unexpected: B1065,2026-10-20,120.00,Postfinance,Mitgliedschaft Laura Muelaer,no_match
  credits.csv: 2 of 5 expected rows found, 2 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M8540,260.00
    unexpected: M8540,120.00
    unexpected: M9125,55.00
  owed.csv: 24 of 29 expected rows found, 23 unexpected rows
    missing:    M3307,120.00
    missing:    M3313,80.00
    missing:    M3873,120.00
    missing:    M6062,25.00
    missing:    M9170,25.00
    unexpected: M3307,100.00
    unexpected: M3873,100.00
    unexpected: M4212,20.00
    unexpected: M4344,90.00
    unexpected: M4401,100.00
    unexpected: M4528,60.00
    unexpected: M4890,60.00
    unexpected: M5034,85.00
  open_items.csv: 29 of 34 expected rows found, 28 unexpected rows
    missing:    M3307,2026,fee,2026-01-01,120.00,120.00
    missing:    M3313,2026,fee,2026-01-01,80.00,80.00
    missing:    M3873,2026,fee,2026-01-01,120.00,120.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    missing:    M9170,2026,event,2026-04-23,25.00,25.00
    unexpected: M3307,2026,fee,2026-01-01,120.00,100.00
    unexpected: M3873,2026,fee,2026-01-01,120.00,100.00
    unexpected: M4212,2026,fee,2026-01-01,20.00,20.00
    unexpected: M4344,2026,fee,2026-01-01,90.00,90.00
    unexpected: M4401,2026,fee,2026-01-01,100.00,100.00
    unexpected: M4528,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4890,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5034,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 17 of 21 expected rows found, 20 unexpected rows
    missing:    M3307,2026,1,120.00,0.00
    missing:    M3313,2026,1,80.00,0.00
    missing:    M3873,2026,1,120.00,0.00
    missing:    M6062,2026,1,25.00,0.00
    unexpected: M3307,2026,1,100.00,0.00
    unexpected: M3873,2026,1,100.00,0.00
    unexpected: M4212,2026,1,20.00,0.00
    unexpected: M4401,2026,1,100.00,0.00
    unexpected: M4528,2026,1,60.00,0.00
    unexpected: M4890,2026,1,60.00,0.00
    unexpected: M5034,2026,1,85.00,0.00
    unexpected: M5336,2026,1,20.00,0.00
  letters/M3307.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 100.00'
  letters/M3313.txt: missing
  letters/M3873.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 100.00'
  letters/M6062.txt: differs
    line 10: expected '  2026 fee 25.00', got '  2026 fee 60.00'
  letters: unexpected files ['M4212.txt', 'M4401.txt', 'M4528.txt', 'M4890.txt', 'M5034.txt', 'M5336.txt', 'M5778.txt', 'M5795.txt']
  journal.csv: 39 of 207 expected rows found, 165 unexpected rows
    missing:    37,2026-01-01,1100,3000,60.00,Fee 2026 M5034
    missing:    38,2026-01-01,1100,3000,120.00,Fee 2026 M5118
    missing:    39,2026-01-01,1100,3000,60.00,Fee 2026 M5316
    missing:    40,2026-01-01,1100,3000,60.00,Fee 2026 M5471
    missing:    41,2026-01-01,1100,3000,120.00,Fee 2026 M5759
    missing:    42,2026-01-01,1100,3000,60.00,Fee 2026 M6062
    missing:    43,2026-01-01,1100,3000,120.00,Fee 2026 M6100
    missing:    44,2026-01-01,1100,3000,120.00,Fee 2026 M6296
    unexpected: 37,2026-01-01,1100,3000,60.00,Fee 2026 M4890
    unexpected: 38,2026-01-01,1100,3000,60.00,Fee 2026 M5034
    unexpected: 39,2026-01-01,1100,3000,120.00,Fee 2026 M5118
    unexpected: 40,2026-01-01,1100,3000,60.00,Fee 2026 M5316
    unexpected: 41,2026-01-01,1100,3000,60.00,Fee 2026 M5471
    unexpected: 42,2026-01-01,1100,3000,120.00,Fee 2026 M5759
    unexpected: 43,2026-01-01,1100,3000,60.00,Fee 2026 M5778
    unexpected: 44,2026-01-01,1100,3000,60.00,Fee 2026 M6062
  trial_balance.csv: 8 of 13 expected rows found, 5 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    unexpected: 1020,15194.00,5630.13,9563.87
    unexpected: 1100,8015.00,4505.00,3510.00
    unexpected: 2000,80.00,505.00,-425.00
    unexpected: 2100,0.00,1380.00,-1380.00
    unexpected: 3000,0.00,7120.00,-7120.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8235.0, "expenses": 6931.85, "result": 1303.15, "balances": {"1000": 3775.28, "1020": 9563.87, "1100": 3510.0, "2000": -425.0, "2100": -1380.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    unexpected: ('GrpHdr', 'CtrlSum', '295.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('Tx', 'FRST', 'M4344-2026', '90.00', 'MD0008', '2025-05-09', 'Ines Wenger', 'CH1238768401302288574')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', 'MD0010', '2023-12-14', 'Laura Müller', 'CH4545977770997541130')
  collections.csv: 1 of 1 expected rows found, 2 unexpected rows
    unexpected: MD0008,M4344,FRST,90.00
    unexpected: MD0010,M9304,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 32, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 7120.0, "fees_collected": 4040.0, "open_total": 3410.0, "open_previous_years": 100.0, "event_income": 815.0, "unassigned_receipts": 1380.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.664) wrong outputs: members_current.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, events_summary.csv, report.json
  members_current.csv: 99 of 101 expected rows found, 2 unexpected rows
    missing:    M7941,deleted,,1990-03-03,,,,,,F016,student,2004-12-02,2026-09-28
    missing:    M9157,deleted,,2019-12-15,,,,,,F018,regular,2026-03-07,2026-05-13
    unexpected: M7941,deleted,deleted,,,,,,,,deleted,2004-12-02,2026-09-28
    unexpected: M9157,deleted,deleted,,,,,,,,deleted,2026-03-07,2026-05-13
  allocations.csv: 62 of 92 expected rows found, 22 unexpected rows
    missing:    B1050,2026-02-09,M6843,R-41,2026,fee,80.00
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1065,2026-02-24,M8389,R-43,2026,fee,60.00
    missing:    B1060,2026-03-26,M7979,R-43,2026,fee,20.00
    missing:    B1061,2026-04-25,M7979,R-43,2026,fee,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2024,event,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,fee,60.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1065,2026-02-24,M3194,R-41,2026,fee,60.00
    unexpected: B1060,2026-03-26,M2231,R-41,2026,fee,20.00
    unexpected: B1061,2026-04-25,M2231,R-41,2026,fee,20.00
    unexpected: B1032,2026-06-03,M3861,R-41,2024,event,20.00
    unexpected: B1032,2026-06-03,M3861,R-41,2026,fee,60.00
  unmatched.csv: 16 of 18 expected rows found, 2 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1021,2026-06-18,80.00,Postfinance,Beitrag Xenia Studer,no_match
    unexpected: B1053,2026-09-09,120.00,Postfinance,Wsys Björn Jahresbeitrag,no_match
  credits.csv: 4 of 9 expected rows found, 0 unexpected rows
    missing:    M3861,20.00
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M7089,12.50
    missing:    M8123,50.00
  owed.csv: 29 of 41 expected rows found, 21 unexpected rows
    missing:    M2231,80.00
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M3713,50.00
    missing:    M3888,60.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    unexpected: M2224,80.00
    unexpected: M2231,40.00
    unexpected: M2525,80.00
    unexpected: M2643,80.00
    unexpected: M3535,5.00
    unexpected: M3713,40.00
    unexpected: M3888,40.00
    unexpected: M5364,35.00
  open_items.csv: 39 of 53 expected rows found, 21 unexpected rows
    missing:    M2231,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    missing:    M3535,2026,event,2026-02-24,35.00,35.00
    missing:    M3713,2026,reminder_fee,2026-12-11,10.00,10.00
    unexpected: M2224,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2231,2026,fee,2026-01-01,80.00,40.00
    unexpected: M2525,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3535,2026,event,2026-02-24,35.00,5.00
    unexpected: M3888,2026,fee,2026-01-01,60.00,40.00
    unexpected: M5364,2026,fee,2026-01-01,120.00,35.00
    unexpected: M5452,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 13 of 21 expected rows found, 17 unexpected rows
    missing:    M2231,2026,1,80.00,0.00
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    missing:    M6899,2026,1,35.00,0.00
    missing:    M8011,2026,1,155.00,0.00
    unexpected: M2224,2026,1,80.00,0.00
    unexpected: M2231,2026,1,40.00,0.00
    unexpected: M2525,2026,1,80.00,0.00
    unexpected: M2643,2026,1,80.00,0.00
    unexpected: M5364,2026,1,35.00,0.00
    unexpected: M5452,2026,1,120.00,0.00
    unexpected: M5630,2026,1,40.00,0.00
    unexpected: M6843,2026,1,115.00,0.00
  letters/M2231.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 40.00'
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: missing
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters/M6899.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M8011.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 10.00'
  letters: unexpected files ['M2224.txt', 'M2525.txt', 'M2643.txt', 'M5364.txt', 'M5452.txt', 'M5630.txt', 'M6843.txt', 'M7089.txt']
  journal.csv: 83 of 228 expected rows found, 137 unexpected rows
    missing:    84,2026-01-01,1020,1100,70.00,Payment B1011
    missing:    85,2026-01-01,2000,1100,5.00,Credit used M4287
    missing:    86,2026-01-01,2000,1100,12.50,Credit used M7089
    missing:    87,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    missing:    88,2026-01-12,1020,2100,60.00,Unassigned B1057
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    90,2026-01-25,1100,3200,25.00,Event E02 M2419
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    unexpected: 84,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    unexpected: 85,2026-02-24,1100,3000,120.00,Fee 2026 M4983
    unexpected: 86,2026-02-25,1100,3000,120.00,Fee 2026 M0605
    unexpected: 87,2026-08-21,1100,3000,60.00,Fee 2026 M1527
    unexpected: 88,2026-08-21,1100,3000,60.00,Fee 2026 M8389
    unexpected: 89,2026-08-28,1100,3000,40.00,Fee 2026 M0124
    unexpected: 90,2026-11-01,1100,3000,40.00,Fee 2026 M1939
    unexpected: 91,2026-11-07,1100,3000,60.00,Fee 2026 M0544
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1020,18678.00,3346.85,15331.15
    unexpected: 1100,8475.00,5262.50,3212.50
    unexpected: 2000,17.50,142.50,-125.00
    unexpected: 2100,0.00,1220.00,-1220.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 15331.15, "1100": 3212.5, "2000": -125.0, "2100": -1220.0}}
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('GrpHdr', 'CtrlSum', '220.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('Tx', 'FRST', 'M3888-2026', '40.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
  collections.csv: 2 of 4 expected rows found, 1 unexpected rows
    missing:    MD0006,M3888,FRST,60.00
    missing:    MD0009,M4333,FRST,80.00
    unexpected: MD0006,M3888,FRST,40.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E01,Ski day,2026-04-20,12,10,0,160.00,50.00
    unexpected: E01,Ski day,2026-04-20,12,10,0,180.00,50.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 34, "youth": 31, "student": 6, "pensioner": 20, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 4827.5, "open_total": 3022.5, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1220.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.6077

```
