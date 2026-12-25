# Check (solo session 13)

Acceptance: 0 of 3 data sets exact, mean 0.6997

```
SET ds244: NOT OK (0.745) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 90 of 93 expected rows found, 0 unexpected rows
    missing:    B1027,2026-03-11,M5720,R-43,2025,event,60.00
    missing:    B1026,2026-03-15,M5705,R-43,2026,fee,40.00
    missing:    B1002,2026-10-15,M0165,R-43,2026,fee,60.00
  unmatched.csv: 8 of 8 expected rows found, 3 unexpected rows
    unexpected: B1027,2026-03-11,60.00,Sabine Fischer,Mitgliedschaft Sabine Fischer,no_match
    unexpected: B1026,2026-03-15,40.00,Elena Kälin,Mitgliedschaft Elena Kälin,no_match
    unexpected: B1002,2026-10-15,60.00,Postfinance,Gref Lukas Jahresbeitrag,no_match
  owed.csv: 33 of 33 expected rows found, 3 unexpected rows
    unexpected: M0165,60.00
    unexpected: M5705,40.00
    unexpected: M5720,60.00
  open_items.csv: 40 of 44 expected rows found, 7 unexpected rows
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4524,2026,fee,2026-02-04,20.00,20.00
    missing:    M7037,2026,fee,2026-12-23,30.00,30.00
    missing:    M9419,2026,fee,2026-05-26,60.00,60.00
    unexpected: M0165,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3405,2026,fee,2026-01-01,40.00,35.00
    unexpected: M4524,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5705,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5720,2025,event,2025-01-01,60.00,60.00
    unexpected: M7037,2026,fee,2026-01-01,30.00,30.00
    unexpected: M9419,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 18 of 18 expected rows found, 2 unexpected rows
    unexpected: M0165,2026,1,60.00,0.00
    unexpected: M5705,2026,1,40.00,0.00
  letters/M4268.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9419.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0165.txt', 'M5705.txt']
  journal.csv: 0 of 195 expected rows found, 235 unexpected rows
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
  trial_balance.csv: 8 of 14 expected rows found, 6 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,6470.00,-6470.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1020,20441.00,3848.74,16592.26
    unexpected: 1100,7635.00,5720.00,1915.00
    unexpected: 2100,0.00,760.00,-760.00
    unexpected: 3000,0.00,6510.00,-6510.00
    unexpected: 3200,0.00,875.00,-875.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7608.0, "expenses": 6022.94, "result": 1585.06, "balances": {"1000": 1824.8, "1020": 16592.26, "1100": 1915.0, "2000": -455.0, "2100": -760.0}}
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5210.0, "open_total": 1980.0, "open_previous_years": 70.0, "event_income": 875.0, "unassigned_receipts": 760.0, "donations": 203.0}
  privacy/M2167.json: missing
  privacy/M7439.json: missing
SET ds255: NOT OK (0.645) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  allocations.csv: 71 of 86 expected rows found, 0 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1062,2026-02-17,M9170,R-43,2026,fee,80.00
    missing:    B1049,2026-03-06,M7287,R-43,2026,fee,60.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1050,2026-04-05,M7287,R-43,2026,fee,60.00
    missing:    B1024,2026-06-10,M4212,R-43,2026,fee,20.00
    missing:    B1066,2026-06-27,M9583,R-43,2026,fee,60.00
  unmatched.csv: 14 of 14 expected rows found, 13 unexpected rows
    unexpected: B1042,2026-01-14,200.00,Postfinance,Beitrag Katrin Bühler,no_match
    unexpected: B1062,2026-02-17,80.00,Postfinance,Beitrag Peter Bachmann,no_match
    unexpected: B1049,2026-03-06,60.00,Postfinance,Mitgliedschaft Werner Zimmermann,no_match
    unexpected: B1050,2026-04-05,60.00,Postfinance,Mitgliedschaft Werner Zimmermann,no_match
    unexpected: B1024,2026-06-10,20.00,Greta Steiner,Mitgliedschaft Greta Steiaer,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1022,2026-07-22,120.00,Jonas Gerber,Beitrag Jonas Gerber,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
  owed.csv: 27 of 29 expected rows found, 11 unexpected rows
    missing:    M3618,35.00
    missing:    M9170,25.00
    unexpected: M1379,60.00
    unexpected: M3618,155.00
    unexpected: M4212,20.00
    unexpected: M5336,20.00
    unexpected: M6577,200.00
    unexpected: M6847,40.00
    unexpected: M7287,120.00
    unexpected: M7747,120.00
  open_items.csv: 31 of 34 expected rows found, 15 unexpected rows
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M8455,2026,fee,2026-03-07,80.00,80.00
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3618,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4212,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5336,2026,fee,2026-01-01,20.00,20.00
    unexpected: M6577,2025,fee,2025-01-01,120.00,120.00
    unexpected: M6577,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 21 of 21 expected rows found, 9 unexpected rows
    unexpected: M1379,2026,1,60.00,0.00
    unexpected: M3618,2026,1,155.00,0.00
    unexpected: M4212,2026,1,20.00,0.00
    unexpected: M5336,2026,1,20.00,0.00
    unexpected: M6847,2026,1,40.00,0.00
    unexpected: M7287,2026,1,120.00,0.00
    unexpected: M7747,2026,1,120.00,0.00
    unexpected: M9170,2026,1,105.00,0.00
  letters: unexpected files ['M1379.txt', 'M3618.txt', 'M4212.txt', 'M5336.txt', 'M6847.txt', 'M7287.txt', 'M7747.txt', 'M9170.txt']
  journal.csv: 0 of 207 expected rows found, 229 unexpected rows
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
    unexpected: 1020,16719.00,5630.13,11088.87
    unexpected: 1100,8255.00,5230.00,3025.00
    unexpected: 2000,80.00,605.00,-525.00
    unexpected: 2100,0.00,2080.00,-2080.00
    unexpected: 3000,0.00,7360.00,-7360.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8055.0, "expenses": 6931.85, "result": 1123.15, "balances": {"1000": 3355.28, "1020": 11088.87, "1100": 3025.0, "2000": -525.0, "2100": -2080.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    unexpected: ('GrpHdr', 'CtrlSum', '405.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', 'MD0010', '2023-12-14', 'Laura Müller', 'CH4545977770997541130')
    unexpected: ('Tx', 'RCUR', 'M6577-2026', '200.00', 'MD0006', '2025-01-24', 'Katrin Bühler', 'CH7163093873055455249')
  collections.csv: 1 of 1 expected rows found, 2 unexpected rows
    unexpected: MD0006,M6577,RCUR,200.00
    unexpected: MD0010,M9304,FRST,120.00
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 4375.0, "open_total": 3030.0, "open_previous_years": 140.0, "event_income": 395.0, "unassigned_receipts": 2080.0, "donations": 300.0}
  privacy/M2399.json: missing
  privacy/M5778.json: missing
  privacy/M6062.json: missing
SET ds266: NOT OK (0.708) wrong outputs: audit.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 76 of 92 expected rows found, 2 unexpected rows
    missing:    B1065,2026-02-24,M8389,R-43,2026,fee,60.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1060,2026-03-26,M7979,R-43,2026,fee,20.00
    missing:    B1061,2026-04-25,M7979,R-43,2026,fee,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2024,event,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,fee,60.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,credit,20.00
    missing:    B1056,2026-06-11,M7636,R-43,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  unmatched.csv: 18 of 18 expected rows found, 11 unexpected rows
    unexpected: B1065,2026-02-24,60.00,Zoe Schmid,Beitrag Zoe Scchmid,no_match
    unexpected: B1060,2026-03-26,20.00,Postfinance,Mitgliedschaft Paul Weber,no_match
    unexpected: B1061,2026-04-25,20.00,Postfinance,Mitgliedschaft Paul Weber,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1056,2026-06-11,60.00,Werner Lüthi,Beitrag Werner Lüthi,no_match
    unexpected: B1021,2026-06-18,80.00,Postfinance,Beitrag Xenia Studer,no_match
    unexpected: B1013,2026-09-04,120.00,Rosa Suter,Mitgliedschaft Rosa Suter,no_match
    unexpected: B1053,2026-09-09,120.00,Postfinance,Wsys Björn Jahresbeitrag,no_match
  credits.csv: 7 of 9 expected rows found, 0 unexpected rows
    missing:    M3861,20.00
    missing:    M8123,50.00
  owed.csv: 40 of 41 expected rows found, 10 unexpected rows
    missing:    M7240,35.00
    unexpected: M0908,70.00
    unexpected: M1317,120.00
    unexpected: M1433,20.00
    unexpected: M2224,80.00
    unexpected: M3861,80.00
    unexpected: M7240,155.00
    unexpected: M7636,60.00
    unexpected: M7979,40.00
  open_items.csv: 48 of 53 expected rows found, 17 unexpected rows
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    missing:    M1939,2026,fee,2026-11-01,40.00,40.00
    missing:    M7810,2026,fee,2026-11-07,60.00,60.00
    missing:    M9901,2026,fee,2026-12-27,20.00,20.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M0908,2025,event,2025-01-01,10.00,10.00
    unexpected: M0908,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1317,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1433,2026,fee,2026-01-01,20.00,20.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1939,2026,fee,2026-01-01,40.00,40.00
    unexpected: M2224,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 21 of 21 expected rows found, 9 unexpected rows
    unexpected: M0908,2026,1,70.00,0.00
    unexpected: M1317,2026,1,120.00,0.00
    unexpected: M1433,2026,1,20.00,0.00
    unexpected: M2224,2026,1,80.00,0.00
    unexpected: M7240,2026,1,155.00,0.00
    unexpected: M7636,2026,1,60.00,0.00
    unexpected: M7979,2026,1,40.00,0.00
    unexpected: M8123,2026,1,60.00,0.00
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0908.txt', 'M1317.txt', 'M1433.txt', 'M2224.txt', 'M7240.txt', 'M7636.txt', 'M7979.txt', 'M8123.txt']
  journal.csv: 0 of 228 expected rows found, 255 unexpected rows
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
    unexpected: 1020,19978.00,3346.85,16631.15
    unexpected: 1100,8795.00,5340.00,3455.00
    unexpected: 2000,17.50,265.00,-247.50
    unexpected: 2100,0.00,2320.00,-2320.00
    unexpected: 3000,0.00,7550.00,-7550.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8578.0, "expenses": 4111.58, "result": 4466.42, "balances": {"1000": 5057.27, "1020": 16631.15, "1100": 3455.0, "2000": -247.5, "2100": -2320.0}}
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('GrpHdr', 'CtrlSum', '400.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '5')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'RCUR', 'M3861-2026', '80.00', 'MD0008', '2023-08-21', 'Xenia Moser', 'CH2658938063923987207')
  collections.csv: 4 of 4 expected rows found, 1 unexpected rows
    unexpected: MD0008,M3861,RCUR,80.00
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 4565.0, "open_total": 3535.0, "open_previous_years": 210.0, "event_income": 815.0, "unassigned_receipts": 2320.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.6997

```
