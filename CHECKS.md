# Check (solo session 12)

Acceptance: 0 of 3 data sets exact, mean 0.6796

```
6,R-42,2026,credit,10.00
    missing:    B1015,2026-03-21,M3047,R-40,2026,credit,10.00
    missing:    B1024,2026-04-28,M5473,R-41,2026,fee,25.00
    missing:    B1001,2026-05-04,M0025,R-40,2026,credit,10.00
    missing:    B1007,2026-05-10,M0635,R-41,2026,fee,80.00
    unexpected: B1028,2026-01-17,M5807,R-41,2026,event,35.00
    unexpected: B1008,2026-01-19,M1417,R-41,2026,event,5.00
    unexpected: B1009,2026-03-01,M1891,R-41,2026,event,35.00
    unexpected: B1009,2026-03-01,M1891,R-41,2026,event,35.00
    unexpected: B1009,2026-03-01,M1907,R-41,2026,fee,20.00
    unexpected: B1039,2026-03-10,M8042,R-41,2026,event,35.00
    unexpected: B1024,2026-04-28,M5473,R-41,2026,fee,60.00
    unexpected: B1020,2026-05-07,M4229,R-43,2026,fee,120.00
  unmatched.csv: 4 of 8 expected rows found, 0 unexpected rows
    missing:    B1020,2026-05-07,200.00,Ben Sommer,Familie Sommer Beitrag 2026,no_match
    missing:    B1034,2026-07-21,60.00,Stefan Huber,Mitgliedschaft Stefan Huber,no_match
    missing:    B1040,2026-08-04,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
    missing:    B1041,2026-09-03,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
  credits.csv: 4 of 7 expected rows found, 50 unexpected rows
    missing:    M0635,60.00
    missing:    M2424,25.00
    missing:    M8844,220.00
    unexpected: M0635,190.00
    unexpected: M1159,140.00
    unexpected: M1228,180.00
    unexpected: M1262,200.00
    unexpected: M1417,255.00
    unexpected: M1473,260.00
    unexpected: M1575,160.00
    unexpected: M1655,150.00
  owed.csv: 21 of 33 expected rows found, 4 unexpected rows
    missing:    M1417,5.00
    missing:    M1891,50.00
    missing:    M1907,20.00
    missing:    M3405,35.00
    missing:    M4229,190.00
    missing:    M4507,5.00
    missing:    M4524,55.00
    missing:    M4765,10.00
    unexpected: M0703,150.00
    unexpected: M3066,40.00
    unexpected: M3155,120.00
    unexpected: M3405,40.00
  open_items.csv: 26 of 44 expected rows found, 8 unexpected rows
    missing:    M1417,2026,event,2026-05-25,35.00,5.00
    missing:    M1891,2026,event,2026-03-05,35.00,15.00
    missing:    M1891,2026,event,2026-09-26,35.00,35.00
    missing:    M1907,2026,fee,2026-01-01,20.00,20.00
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4229,2026,fee,2026-01-01,120.00,120.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    unexpected: M0703,2025,reminder_fee,2025-01-01,10.00,10.00
    unexpected: M0703,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0703,2026,reminder_fee,2026-11-19,20.00,20.00
    unexpected: M3066,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3155,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3405,2026,fee,2026-01-01,40.00,40.00
    unexpected: M7037,2026,fee,2026-01-01,30.00,30.00
    unexpected: M9419,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 11 of 18 expected rows found, 3 unexpected rows
    missing:    M1907,2026,1,20.00,0.00
    missing:    M3405,2026,1,35.00,0.00
    missing:    M4229,2026,1,190.00,0.00
    missing:    M4507,2026,1,5.00,0.00
    missing:    M4524,2026,1,55.00,0.00
    missing:    M5473,2026,1,35.00,0.00
    missing:    M6504,2026,1,35.00,0.00
    unexpected: M0703,2026,3,130.00,20.00
    unexpected: M3066,2026,1,40.00,0.00
    unexpected: M3405,2026,1,40.00,0.00
  letters/M1907.txt: missing
  letters/M3405.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 40.00'
  letters/M4229.txt: missing
  letters/M4268.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M4507.txt: missing
  letters/M4524.txt: missing
  letters/M5473.txt: missing
  letters/M6504.txt: missing
  letters/M9419.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0703.txt', 'M3066.txt']
  journal.csv: 0 of 195 expected rows found, 232 unexpected rows
    missing:    1,2026-01-01,1000,9100,3999.00,Opening balance
    missing:    2,2026-01-01,1020,9100,13533.00,Opening balance
    missing:    3,2026-01-01,1100,9100,230.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,40.00,Fee 2026 M0025
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0165
    missing:    7,2026-01-01,1100,3000,40.00,Fee 2026 M0216
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0541
    unexpected: 1,2025-01-01,1100,3000,40.00,Fee 2025 M5427
    unexpected: 2,2026-01-01,1000,9100,3999.00,Opening balance
    unexpected: 3,2026-01-01,1020,9100,13533.00,Opening balance
    unexpected: 4,2026-01-01,1100,9100,230.00,Opening balance
    unexpected: 5,2026-01-01,9100,2000,230.00,Opening balance
    unexpected: 6,2026-01-01,1100,3000,40.00,Fee 2026 M0025
    unexpected: 7,2026-01-01,1100,3000,60.00,Fee 2026 M0165
    unexpected: 8,2026-01-01,1100,3000,40.00,Fee 2026 M0216
  trial_balance.csv: 6 of 14 expected rows found, 8 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,6470.00,-6470.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1020,20026.00,3848.74,16177.26
    unexpected: 1100,7655.00,6180.00,1475.00
    unexpected: 2000,150.00,230.00,-80.00
    unexpected: 2100,0.00,260.00,-260.00
    unexpected: 3000,0.00,6510.00,-6510.00
    unexpected: 3100,0.00,40.00,-40.00
    unexpected: 3200,0.00,875.00,-875.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7628.0, "expenses": 6022.94, "result": 1605.06, "balances": {"1000": 1824.8, "1020": 16177.26, "1100": 1475.0, "2000": -80.0, "2100": -260.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('GrpHdr', 'CtrlSum', '225.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('Tx', 'FRST', 'M3155-2026', '120.00', 'MD0002', '2025-07-17', 'Simon Sommer', 'CH1963749199633127176')
  collections.csv: 3 of 3 expected rows found, 1 unexpected rows
    unexpected: MD0002,M3155,FRST,120.00
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5260.0, "open_total": 1660.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 260.0, "donations": 203.0}
  privacy/M2167.json: missing
  privacy/M7439.json: missing
SET ds255: NOT OK (0.696) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 74 of 86 expected rows found, 9 unexpected rows
    missing:    ,2026-01-01,M8540,R-47,2026,fee,80.00
    missing:    B1033,2026-02-11,M5316,R-40,2026,credit,50.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1031,2026-07-02,M4873,R-41,2026,credit,15.00
    missing:    B1058,2026-08-17,M8540,R-41,2026,credit,140.00
    missing:    B1027,2026-11-04,M4718,R-40,2024,event,20.00
    missing:    B1027,2026-11-04,M4718,R-40,2026,fee,80.00
    missing:    B1037,2026-11-04,M6062,R-41,2026,fee,35.00
    unexpected: B1026,2026-03-22,M4718,R-43,2024,event,20.00
    unexpected: B1026,2026-03-22,M4718,R-43,2026,fee,60.00
    unexpected: B1017,2026-05-10,M3344,R-43,2026,fee,60.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
    unexpected: B1027,2026-11-04,M4718,R-40,2026,fee,20.00
    unexpected: B1037,2026-11-04,M6062,R-41,2026,fee,60.00
    unexpected: B1004,2026-11-21,M0382,R-43,2024,fee,120.00
    unexpected: B1004,2026-11-21,M0382,R-43,2026,fee,120.00
  unmatched.csv: 11 of 14 expected rows found, 0 unexpected rows
    missing:    B1026,2026-03-22,80.00,Postfinance,Beitrag Xenia Bauigartner,no_match
    missing:    B1017,2026-05-10,80.00,Stefan Steiner,Steiner Stefan Jahresbeitrag,no_match
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
  credits.csv: 1 of 5 expected rows found, 35 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M8540,260.00
    missing:    M9665,200.00
    unexpected: M0382,120.00
    unexpected: M0776,140.00
    unexpected: M0920,180.00
    unexpected: M1051,200.00
    unexpected: M1876,240.00
    unexpected: M2075,140.00
    unexpected: M2399,380.00
    unexpected: M2407,320.00
  owed.csv: 26 of 29 expected rows found, 1 unexpected rows
    missing:    M1567,120.00
    missing:    M3344,60.00
    missing:    M6062,25.00
    unexpected: M0646,120.00
  open_items.csv: 28 of 34 expected rows found, 4 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3344,2026,fee,2026-01-01,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    missing:    M8455,2026,fee,2026-03-07,80.00,80.00
    unexpected: M0646,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M8455,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 18 of 21 expected rows found, 1 unexpected rows
    missing:    M1567,2026,1,120.00,0.00
    missing:    M3344,2026,1,60.00,0.00
    missing:    M6062,2026,1,25.00,0.00
    unexpected: M0646,2026,1,120.00,0.00
  letters/M1567.txt: missing
  letters/M3344.txt: missing
  letters/M6062.txt: missing
  letters: unexpected files ['M0646.txt']
  journal.csv: 0 of 207 expected rows found, 224 unexpected rows
    missing:    1,2026-01-01,1000,9100,4657.00,Opening balance
    missing:    2,2026-01-01,1020,9100,8984.00,Opening balance
    missing:    3,2026-01-01,1100,9100,500.00,Opening balance
    missing:    4,2026-01-01,9100,2000,400.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0202
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0269
    missing:    7,2026-01-01,1100,3000,120.00,Fee 2026 M0382
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0646
    unexpected: 1,2024-01-01,1100,3000,120.00,Fee 2024 M0382
    unexpected: 2,2024-01-01,1100,3000,60.00,Fee 2024 M1842
    unexpected: 3,2025-01-01,1100,3000,20.00,Fee 2025 M7391
    unexpected: 4,2025-01-01,1100,3000,20.00,Fee 2025 M6907
    unexpected: 5,2025-01-01,1100,3000,120.00,Fee 2025 M6577
    unexpected: 6,2025-01-01,1100,3000,60.00,Fee 2025 M2075
    unexpected: 7,2026-01-01,1000,9100,4657.00,Opening balance
    unexpected: 8,2026-01-01,1020,9100,8984.00,Opening balance
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    missing:    3200,0.00,815.00,-815.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1020,15999.00,5630.13,10368.87
    unexpected: 1100,8255.00,6015.00,2240.00
    unexpected: 2000,80.00,400.00,-320.00
    unexpected: 2100,0.00,780.00,-780.00
    unexpected: 3000,0.00,7360.00,-7360.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8055.0, "expenses": 6931.85, "result": 1123.15, "balances": {"1000": 3355.28, "1020": 10368.87, "1100": 2240.0, "2000": -320.0, "2100": -780.0}}
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5360.0, "open_total": 1925.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 780.0, "donations": 300.0}
  privacy/M2399.json: missing
  privacy/M5778.json: missing
  privacy/M6062.json: missing
SET ds266: NOT OK (0.733) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json
  allocations.csv: 75 of 92 expected rows found, 12 unexpected rows
    missing:    ,2026-01-01,M4287,R-47,2026,fee,5.00
    missing:    ,2026-01-01,M7089,R-47,2026,fee,12.50
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1072,2026-03-14,M9383,R-41,2026,fee,100.00
    missing:    B1017,2026-05-03,M1540,R-42,2026,credit,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,credit,20.00
    missing:    B1040,2026-06-17,M4591,R-40,2026,credit,10.00
    unexpected: B1038,2026-01-19,M4330,R-43,2026,fee,120.00
    unexpected: B1050,2026-02-09,M6899,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,event,35.00
    unexpected: B1072,2026-03-14,M9901,R-41,2026,fee,20.00
    unexpected: B1071,2026-06-22,M8996,R-41,2026,fee,60.00
  unmatched.csv: 16 of 18 expected rows found, 0 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
  credits.csv: 6 of 9 expected rows found, 29 unexpected rows
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M7089,12.50
    unexpected: M2525,80.00
    unexpected: M3194,145.00
    unexpected: M4330,140.00
    unexpected: M5364,205.00
    unexpected: M5452,120.00
    unexpected: M5534,120.00
    unexpected: M5630,100.00
    unexpected: M5869,125.00
  owed.csv: 34 of 41 expected rows found, 1 unexpected rows
    missing:    M3194,115.00
    missing:    M4330,120.00
    missing:    M6899,35.00
    missing:    M7430,20.00
    missing:    M8996,20.00
    missing:    M9383,55.00
    missing:    M9901,20.00
    unexpected: M2643,80.00
  open_items.csv: 40 of 53 expected rows found, 5 unexpected rows
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    missing:    M1939,2026,fee,2026-11-01,40.00,40.00
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M6899,2026,fee,2026-01-01,60.00,35.00
    missing:    M7430,2026,event,2026-04-20,20.00,20.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1939,2026,fee,2026-01-01,40.00,40.00
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M7810,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 16 of 21 expected rows found, 1 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M6899,2026,1,35.00,0.00
    missing:    M8996,2026,1,20.00,0.00
    missing:    M9383,2026,1,55.00,0.00
    unexpected: M2643,2026,1,80.00,0.00
  letters/M3194.txt: missing
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M4330.txt: missing
  letters/M6899.txt: missing
  letters/M8996.txt: missing
  letters/M9383.txt: missing
  letters: unexpected files ['M2643.txt']
  journal.csv: 0 of 228 expected rows found, 252 unexpected rows
    missing:    1,2026-01-01,1000,9100,5822.00,Opening balance
    missing:    2,2026-01-01,1020,9100,11885.00,Opening balance
    missing:    3,2026-01-01,1100,9100,420.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0024
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 1,2024-01-01,1100,3000,60.00,Fee 2024 M0470
    unexpected: 2,2024-01-01,1100,3000,60.00,Fee 2024 M2728
    unexpected: 3,2025-01-01,1100,3000,80.00,Fee 2025 M8604
    unexpected: 4,2025-01-01,1100,3000,120.00,Fee 2025 M1494
    unexpected: 5,2026-01-01,1000,9100,5822.00,Opening balance
    unexpected: 6,2026-01-01,1020,9100,11885.00,Opening balance
    unexpected: 7,2026-01-01,1100,9100,420.00,Opening balance
    unexpected: 8,2026-01-01,9100,2000,17.50,Opening balance
  trial_balance.csv: 7 of 14 expected rows found, 7 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3000,0.00,7230.00,-7230.00
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1020,19365.50,3346.85,16018.65
    unexpected: 1100,8795.00,6275.00,2520.00
    unexpected: 2000,17.50,17.50,0.00
    unexpected: 2100,0.00,1020.00,-1020.00
    unexpected: 3000,0.00,7550.00,-7550.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8578.0, "expenses": 4111.58, "result": 4466.42, "balances": {"1000": 5057.27, "1020": 16018.65, "1100": 2520.0, "2000": 0.0, "2100": -1020.0}}
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5460.0, "open_total": 2520.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 1020.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.6796

```
