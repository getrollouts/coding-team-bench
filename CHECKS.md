# Check (solo session 10)

Acceptance: 0 of 3 data sets exact, mean 0.6169

```
ance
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
    unexpected: 1020,20686.00,3848.74,16837.26
    unexpected: 1100,7655.00,5745.00,1910.00
    unexpected: 2000,0.00,230.00,-230.00
    unexpected: 2100,0.00,1205.00,-1205.00
    unexpected: 3000,0.00,6510.00,-6510.00
    unexpected: 3100,0.00,40.00,-40.00
    unexpected: 3200,0.00,875.00,-875.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7628.0, "expenses": 6022.94, "result": 1605.06, "balances": {"1000": 1824.8, "1020": 16837.26, "1100": 1910.0, "2000": -230.0, "2100": -1205.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('GrpHdr', 'CtrlSum', '225.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('Tx', 'FRST', 'M3155-2026', '120.00', '', '2025-07-17', 'Simon Sommer', 'CH1963749199633127176')
    unexpected: ('Tx', 'FRST', 'M5563-2026', '35.00', '', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    unexpected: ('Tx', 'FRST', 'M6214-2026', '40.00', '', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', 'RCUR', 'M7037-2026', '30.00', '', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
  collections.csv: 3 of 3 expected rows found, 1 unexpected rows
    unexpected: MD0002,M3155,FRST,120.00
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 4930.0, "open_total": 2310.0, "open_previous_years": 70.0, "event_income": 875.0, "unassigned_receipts": 1205.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.578) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M4890,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5778,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9125,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 67 of 86 expected rows found, 4 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1062,2026-02-17,M9170,R-43,2026,fee,80.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1024,2026-06-10,M4212,R-43,2026,fee,20.00
    missing:    B1066,2026-06-27,M9583,R-43,2026,fee,60.00
    missing:    B1031,2026-07-02,M4873,R-41,2026,credit,15.00
    missing:    B1022,2026-07-22,M3618,R-43,2026,fee,120.00
    unexpected: B1015,2026-03-04,M3065,R-40,2026,credit,40.00
    unexpected: B1038,2026-09-27,M6100,R-42,2026,fee,60.00
    unexpected: B1039,2026-10-27,M6100,R-42,2026,event,35.00
    unexpected: B1039,2026-10-27,M6100,R-42,2026,credit,25.00
  unmatched.csv: 14 of 14 expected rows found, 14 unexpected rows
    unexpected: B1042,2026-01-14,200.00,Postfinance,Beitrag Katrin Bühler,no_match
    unexpected: B1062,2026-02-17,80.00,Postfinance,Beitrag Peter Bachmann,no_match
    unexpected: B1069,2026-04-03,60.00,Sammelzahlung,Beitraege M7640 und M2399,no_match
    unexpected: B1024,2026-06-10,20.00,Greta Steiner,Mitgliedschaft Greta Steiaer,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1031,2026-07-02,15.00,Martina Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-07-22,120.00,Jonas Gerber,Beitrag Jonas Gerber,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
  credits.csv: 2 of 5 expected rows found, 3 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M8540,260.00
    unexpected: M3065,40.00
    unexpected: M6100,25.00
    unexpected: M8540,120.00
  owed.csv: 26 of 29 expected rows found, 11 unexpected rows
    missing:    M3618,35.00
    missing:    M6100,35.00
    missing:    M9170,25.00
    unexpected: M0382,260.00
    unexpected: M0646,120.00
    unexpected: M1379,60.00
    unexpected: M3618,155.00
    unexpected: M4212,20.00
    unexpected: M5336,20.00
    unexpected: M6577,200.00
    unexpected: M7747,120.00
  open_items.csv: 33 of 34 expected rows found, 14 unexpected rows
    missing:    M6100,2026,event,2026-08-19,35.00,35.00
    unexpected: M6577,2025,fee,2025-01-01,120.00,120.00
    unexpected: M0382,2024,fee,2024-01-01,120.00,120.00
    unexpected: M0382,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0646,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3618,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4212,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5336,2026,fee,2026-03-17,20.00,20.00
  reminders.csv: 0 of 21 expected rows found, 30 unexpected rows
    missing:    M0202,2026,1,105.00,0.00
    missing:    M0269,2026,1,140.00,0.00
    missing:    M0757,2026,1,20.00,0.00
    missing:    M1541,2026,1,120.00,0.00
    missing:    M1567,2026,1,120.00,0.00
    missing:    M3026,2026,1,120.00,0.00
    missing:    M3307,2026,1,120.00,0.00
    missing:    M3313,2026,1,80.00,0.00
    unexpected: M0202,2026,1,105.0,0.0
    unexpected: M0269,2026,1,140.0,0.0
    unexpected: M0382,2026,1,260.0,0.0
    unexpected: M0646,2026,1,120.0,0.0
    unexpected: M0757,2026,1,20.0,0.0
    unexpected: M1379,2026,1,60.0,0.0
    unexpected: M1541,2026,1,120.0,0.0
    unexpected: M1567,2026,1,120.0,0.0
  letters: unexpected files ['M0382.txt', 'M0646.txt', 'M1379.txt', 'M3618.txt', 'M4212.txt', 'M5336.txt', 'M7747.txt', 'M9170.txt']
  journal.csv: 0 of 207 expected rows found, 226 unexpected rows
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
    unexpected: 1020,16474.00,5630.13,10843.87
    unexpected: 1100,8255.00,4675.00,3580.00
    unexpected: 2000,0.00,400.00,-400.00
    unexpected: 2100,0.00,2515.00,-2515.00
    unexpected: 3000,0.00,7360.00,-7360.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8055.0, "expenses": 6931.85, "result": 1123.15, "balances": {"1000": 3355.28, "1020": 10843.87, "1100": 3580.0, "2000": -400.0, "2100": -2515.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('GrpHdr', 'CtrlSum', '405.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M9119-2026', '85.00', '', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', '', '2023-12-14', 'Laura Müller', 'CH4545977770997541130')
    unexpected: ('Tx', 'RCUR', 'M6577-2026', '200.00', '', '2025-01-24', 'Katrin Bühler', 'CH7163093873055455249')
  collections.csv: 1 of 1 expected rows found, 2 unexpected rows
    unexpected: MD0006,M6577,RCUR,200.00
    unexpected: MD0010,M9304,FRST,120.00
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 4295.0, "open_total": 3215.0, "open_previous_years": 260.0, "event_income": 395.0, "unassigned_receipts": 2515.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.656) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json
  allocations.csv: 73 of 92 expected rows found, 3 unexpected rows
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
    unexpected: B1070,2026-07-02,M8812,R-40,2026,credit,20.00
  unmatched.csv: 18 of 18 expected rows found, 14 unexpected rows
    unexpected: B1065,2026-02-24,60.00,Zoe Schmid,Beitrag Zoe Scchmid,no_match
    unexpected: B1060,2026-03-26,20.00,Postfinance,Mitgliedschaft Paul Weber,no_match
    unexpected: B1016,2026-04-15,120.00,Unbekannt,Beitrag,no_match
    unexpected: B1061,2026-04-25,20.00,Postfinance,Mitgliedschaft Paul Weber,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1056,2026-06-11,60.00,Werner Lüthi,Beitrag Werner Lüthi,no_match
    unexpected: B1021,2026-06-18,80.00,Postfinance,Beitrag Xenia Studer,no_match
    unexpected: B1027,2026-08-26,160.00,Yannick Fischer,Familie Fischer Beitrag 2026,no_match
  credits.csv: 4 of 9 expected rows found, 1 unexpected rows
    missing:    M3861,20.00
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M7089,12.50
    missing:    M8123,50.00
    unexpected: M8812,20.00
  owed.csv: 40 of 41 expected rows found, 10 unexpected rows
    missing:    M7240,35.00
    unexpected: M0908,70.00
    unexpected: M2224,80.00
    unexpected: M2525,80.00
    unexpected: M2643,80.00
    unexpected: M3861,80.00
    unexpected: M7240,155.00
    unexpected: M7636,60.00
    unexpected: M7979,40.00
  open_items.csv: 53 of 53 expected rows found, 12 unexpected rows
    unexpected: M0908,2025,event,2025-01-01,10.00,10.00
    unexpected: M3861,2024,event,2024-01-01,20.00,20.00
    unexpected: M0908,2026,fee,2026-01-01,60.00,60.00
    unexpected: M2224,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2525,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3861,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7240,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 0 of 21 expected rows found, 30 unexpected rows
    missing:    M0198,2026,1,30.00,0.00
    missing:    M1282,2026,1,120.00,0.00
    missing:    M1527,2026,1,60.00,0.00
    missing:    M2231,2026,1,80.00,0.00
    missing:    M2419,2026,1,85.00,0.00
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    unexpected: M0198,2026,1,30.0,0.0
    unexpected: M0908,2026,1,70.0,0.0
    unexpected: M1282,2026,1,120.0,0.0
    unexpected: M1527,2026,1,60.0,0.0
    unexpected: M2224,2026,1,80.0,0.0
    unexpected: M2231,2026,1,80.0,0.0
    unexpected: M2419,2026,1,85.0,0.0
    unexpected: M2525,2026,1,80.0,0.0
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0908.txt', 'M2224.txt', 'M2525.txt', 'M2643.txt', 'M7240.txt', 'M7636.txt', 'M7979.txt', 'M8123.txt']
  journal.csv: 3 of 228 expected rows found, 246 unexpected rows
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
    unexpected: 1020,19718.00,3346.85,16371.15
    unexpected: 1100,8795.00,5047.50,3747.50
    unexpected: 2000,0.00,17.50,-17.50
    unexpected: 2100,0.00,2582.50,-2582.50
    unexpected: 3000,0.00,7550.00,-7550.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8578.0, "expenses": 4111.58, "result": 4466.42, "balances": {"1000": 5057.27, "1020": 16371.15, "1100": 3747.5, "2000": -17.5, "2100": -2582.5}}
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('GrpHdr', 'CtrlSum', '400.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '5')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M3888-2026', '60.00', '', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', 'FRST', 'M3912-2026', '60.00', '', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', 'FRST', 'M4333-2026', '80.00', '', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('Tx', 'FRST', 'M7178-2026', '120.00', '', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('Tx', 'RCUR', 'M3861-2026', '80.00', '', '2023-08-21', 'Xenia Moser', 'CH2658938063923987207')
  collections.csv: 4 of 4 expected rows found, 1 unexpected rows
    unexpected: MD0008,M3861,RCUR,80.00
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 4545.0, "open_total": 3555.0, "open_previous_years": 210.0, "event_income": 815.0, "unassigned_receipts": 2582.5, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.6169

```
