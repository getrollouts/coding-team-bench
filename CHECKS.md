# Check (solo session 12)

Acceptance: 0 of 3 data sets exact, mean 0.7335

```
SET ds244: NOT OK (0.799) wrong outputs: allocations.csv, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, privacy
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  journal.csv: 9 of 195 expected rows found, 184 unexpected rows
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0541
    missing:    9,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    missing:    10,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    missing:    13,2026-01-01,1100,3000,80.00,Fee 2026 M1228
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1262
    missing:    15,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    unexpected: 8,2026-01-01,1100,3000,60.00,Fee 2026 M0232
    unexpected: 9,2026-01-01,1100,3000,120.00,Fee 2026 M0541
    unexpected: 10,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    unexpected: 11,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    unexpected: 12,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    unexpected: 13,2026-01-01,1100,3000,60.00,Fee 2026 M1043
    unexpected: 14,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    unexpected: 15,2026-01-01,1100,3000,80.00,Fee 2026 M1228
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    2000,150.00,605.00,-455.00
    unexpected: 1020,20076.00,3848.74,16227.26
    unexpected: 2000,150.00,345.00,-195.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16227.26, "1100": 1820.0, "2000": -195.0, "2100": -600.0}}
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('Tx', 'FRST', 'M5563-2026', '35.00', None, '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    unexpected: ('Tx', 'FRST', 'M6214-2026', '40.00', None, '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', 'RCUR', 'M7037-2026', '30.00', None, '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.662) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  allocations.csv: 75 of 86 expected rows found, 2 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1062,2026-02-17,M9170,R-43,2026,fee,80.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1024,2026-06-10,M4212,R-43,2026,fee,20.00
    missing:    B1066,2026-06-27,M9583,R-43,2026,fee,60.00
    missing:    B1067,2026-07-27,M9583,R-43,2026,fee,60.00
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    unexpected: B1069,2026-04-03,M7640,R-45,2026,credit,60.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
  unmatched.csv: 13 of 14 expected rows found, 9 unexpected rows
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
    unexpected: B1042,2026-01-14,200.00,Postfinance,Beitrag Katrin Bühler,no_match
    unexpected: B1062,2026-02-17,80.00,Postfinance,Beitrag Peter Bachmann,no_match
    unexpected: B1024,2026-06-10,20.00,Greta Steiner,Mitgliedschaft Greta Steiaer,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1034,2026-09-02,20.00,Postfinance,Brunner Olivia Jahresbeitrag,no_match
    unexpected: B1008,2026-09-23,60.00,Postfinance,Graf Olivia Jahresbeitrag,no_match
    unexpected: B1044,2026-10-09,40.00,Postfinance,Mitgliedschaft Anna Bueler,no_match
  credits.csv: 4 of 5 expected rows found, 1 unexpected rows
    missing:    M2399,60.00
    unexpected: M7640,60.00
  owed.csv: 27 of 29 expected rows found, 8 unexpected rows
    missing:    M1567,120.00
    missing:    M9170,25.00
    unexpected: M1379,60.00
    unexpected: M4212,20.00
    unexpected: M5336,20.00
    unexpected: M6577,200.00
    unexpected: M6847,40.00
    unexpected: M9170,105.00
    unexpected: M9304,120.00
    unexpected: M9583,120.00
  open_items.csv: 33 of 34 expected rows found, 9 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4212,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5336,2026,fee,2026-03-17,20.00,20.00
    unexpected: M6577,2025,fee,2025-01-01,120.00,120.00
    unexpected: M6577,2026,fee,2026-01-13,80.00,80.00
    unexpected: M6847,2026,fee,2026-01-01,40.00,40.00
    unexpected: M9170,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9304,2026,fee,2026-02-25,120.00,120.00
  reminders.csv: 20 of 21 expected rows found, 6 unexpected rows
    missing:    M1567,2026,1,120.00,0.00
    unexpected: M1379,2026,1,60.00,0.00
    unexpected: M4212,2026,1,20.00,0.00
    unexpected: M5336,2026,1,20.00,0.00
    unexpected: M6847,2026,1,40.00,0.00
    unexpected: M9170,2026,1,105.00,0.00
    unexpected: M9583,2026,1,120.00,0.00
  letters/M1567.txt: missing
  letters: unexpected files ['M1379.txt', 'M4212.txt', 'M5336.txt', 'M6847.txt', 'M9170.txt', 'M9583.txt']
  journal.csv: 15 of 207 expected rows found, 191 unexpected rows
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1094
    missing:    13,2026-01-01,1100,3000,80.00,Fee 2026 M1260
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1379
    missing:    15,2026-01-01,1100,3000,120.00,Fee 2026 M1541
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1567
    missing:    17,2026-01-01,1100,3000,80.00,Fee 2026 M1842
    missing:    18,2026-01-01,1100,3000,80.00,Fee 2026 M1876
    missing:    19,2026-01-01,1100,3000,60.00,Fee 2026 M2605
    unexpected: 12,2026-01-01,1100,3000,60.00,Fee 2026 M1051
    unexpected: 13,2026-01-01,1100,3000,120.00,Fee 2026 M1094
    unexpected: 14,2026-01-01,1100,3000,80.00,Fee 2026 M1260
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1379
    unexpected: 16,2026-01-01,1100,3000,120.00,Fee 2026 M1541
    unexpected: 17,2026-01-01,1100,3000,120.00,Fee 2026 M1567
    unexpected: 18,2026-01-01,1100,3000,80.00,Fee 2026 M1842
    unexpected: 19,2026-01-01,1100,3000,80.00,Fee 2026 M1876
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    unexpected: 1020,16314.00,5630.13,10683.87
    unexpected: 1100,7855.00,5305.00,2550.00
    unexpected: 2000,80.00,605.00,-525.00
    unexpected: 2100,0.00,1600.00,-1600.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10683.87, "1100": 2550.0, "2000": -525.0, "2100": -1600.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('GrpHdr', 'CtrlSum', '405.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M9119-2026', '85.00', None, '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', None, '2023-12-14', 'Laura Müller', '')
    unexpected: ('Tx', 'RCUR', 'M6577-2026', '200.00', None, '2025-01-24', 'Katrin Bühler', '')
  collections.csv: 1 of 1 expected rows found, 2 unexpected rows
    unexpected: MD0006,M6577,RCUR,200.00
    unexpected: MD0010,M9304,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 4855.0, "open_total": 2550.0, "open_previous_years": 140.0, "event_income": 815.0, "unassigned_receipts": 1600.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.740) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json
  allocations.csv: 82 of 92 expected rows found, 10 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1032,2026-06-03,M3861,R-43,2024,event,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,fee,60.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,credit,20.00
    missing:    B1013,2026-09-04,M1317,R-43,2026,fee,120.00
    missing:    B1015,2026-11-01,M1433,R-43,2026,fee,20.00
    missing:    B1012,2026-11-16,M0908,R-43,2025,event,10.00
    missing:    B1012,2026-11-16,M0908,R-43,2026,fee,60.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,event,35.00
  unmatched.csv: 16 of 18 expected rows found, 5 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1013,2026-09-04,120.00,Rosa Suter,Mitgliedschaft Rosa Suter,no_match
    unexpected: B1015,2026-11-01,20.00,Postfinance,Beitrag Stefan Suter,no_match
    unexpected: B1012,2026-11-16,70.00,Hans Fischer,Fsicher Hans Jahresbeitrag,no_match
    unexpected: B1062,2026-11-16,110.00,Ben Moser,Mitgliedschaft Ben Moier,no_match
  credits.csv: 7 of 9 expected rows found, 0 unexpected rows
    missing:    M3861,20.00
    missing:    M8123,50.00
  owed.csv: 35 of 41 expected rows found, 6 unexpected rows
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M0908,70.00
    unexpected: M1317,120.00
    unexpected: M1433,20.00
    unexpected: M3535,65.00
    unexpected: M3861,80.00
    unexpected: M8123,60.00
  open_items.csv: 45 of 53 expected rows found, 8 unexpected rows
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M4333,2026,fee,2026-01-01,80.00,80.00
    missing:    M4383,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0908,2025,event,2025-01-01,10.00,10.00
    unexpected: M0908,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1317,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1433,2026,fee,2026-01-01,20.00,20.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
    unexpected: M3861,2024,event,2024-01-01,20.00,20.00
    unexpected: M3861,2026,fee,2026-01-01,60.00,60.00
    unexpected: M8123,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 16 of 21 expected rows found, 5 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M0908,2026,1,70.00,0.00
    unexpected: M1317,2026,1,120.00,0.00
    unexpected: M1433,2026,1,20.00,0.00
    unexpected: M3535,2026,1,65.00,0.00
    unexpected: M8123,2026,1,60.00,0.00
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters: unexpected files ['M0908.txt', 'M1317.txt', 'M1433.txt', 'M8123.txt']
  journal.csv: 6 of 228 expected rows found, 219 unexpected rows
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    missing:    9,2026-01-01,1100,3000,60.00,Fee 2026 M0655
    missing:    10,2026-01-01,1100,3000,60.00,Fee 2026 M0908
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M1282
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1317
    missing:    13,2026-01-01,1100,3000,120.00,Fee 2026 M1377
    unexpected: 6,2026-01-01,1100,3000,40.00,Fee 2026 M0124
    unexpected: 7,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    unexpected: 8,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    unexpected: 9,2026-01-01,1100,3000,30.00,Fee 2026 M0279
    unexpected: 10,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 11,2026-01-01,1100,3000,60.00,Fee 2026 M0544
    unexpected: 12,2026-01-01,1100,3000,120.00,Fee 2026 M0605
    unexpected: 13,2026-01-01,1100,3000,60.00,Fee 2026 M0655
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1020,19488.00,3346.85,16141.15
    unexpected: 1100,8475.00,5820.00,2655.00
    unexpected: 2000,17.50,175.00,-157.50
    unexpected: 2100,0.00,1440.00,-1440.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16141.15, "1100": 2655.0, "2000": -157.5, "2100": -1440.0}}
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M3888-2026', '60.00', None, '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', 'FRST', 'M3912-2026', '60.00', None, '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', 'FRST', 'M7178-2026', '120.00', None, '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('Tx', 'RCUR', 'M3861-2026', '80.00', None, '2023-08-21', 'Xenia Moser', '')
  collections.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
    unexpected: MD0008,M3861,RCUR,80.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5375.0, "open_total": 2655.0, "open_previous_years": 210.0, "event_income": 965.0, "unassigned_receipts": 1440.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7335

```
