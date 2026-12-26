# Check (solo session 11)

Acceptance: 0 of 3 data sets exact, mean 0.6994

```

    unexpected: M3405,2026,fee,2026-01-01,40.00,35.00
    unexpected: M4524,2026,fee,2026-01-01,20.00,20.00
    unexpected: M4765,2024,reminder_fee,,10.00,10.00
    unexpected: M5705,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5720,2025,event,,60.00,60.00
    unexpected: M7037,2026,fee,2026-01-01,30.00,30.00
    unexpected: M9419,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 18 of 18 expected rows found, 1 unexpected rows
    unexpected: M5705,2026,1,40.00,0.00
  letters/M4268.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9419.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M5705.txt']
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
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    unexpected: 1020,20076.00,3848.74,16227.26
    unexpected: 1100,7595.00,5675.00,1920.00
    unexpected: 2000,150.00,345.00,-195.00
    unexpected: 2100,0.00,700.00,-700.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16227.26, "1100": 1920.0, "2000": -195.0, "2100": -700.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M5563-2026', '35.00', None, '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    unexpected: ('Tx', '', 'M6214-2026', '40.00', None, '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', '', 'M7037-2026', '30.00', None, '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
  event_participants.csv: 37 of 56 expected rows found, 19 unexpected rows
    missing:    E02,G0019,M4507,,cancelled,0.00
    missing:    E02,G0009,M2424,,cancelled,0.00
    missing:    E02,G0008,M1228,,cancelled,0.00
    missing:    E02,G0017,M1159,,cancelled,0.00
    missing:    E02,G0022,M4524,,cancelled,0.00
    missing:    E03,G0032,M8034,,cancelled,0.00
    missing:    E03,G0039,M4519,,cancelled,0.00
    missing:    E03,G0026,M8923,,cancelled,0.00
    unexpected: E02,G0019,M4507,,waitlist,0.00
    unexpected: E02,G0009,M2424,,waitlist,0.00
    unexpected: E02,G0008,M1228,,waitlist,0.00
    unexpected: E02,G0017,M1159,,waitlist,0.00
    unexpected: E02,G0022,M4524,,waitlist,0.00
    unexpected: E03,G0032,M8034,,waitlist,0.00
    unexpected: E03,G0039,M4519,,waitlist,0.00
    unexpected: E03,G0026,M8923,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5270.0, "open_total": 1920.0, "open_previous_years": 70.0, "event_income": 1075.0, "unassigned_receipts": 700.0, "donations": 203.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-07,M0551,delete,done
    unexpected: P001,2026-11-07,M0551,delete,deleted
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.696) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy_log.csv, privacy
  allocations.csv: 83 of 86 expected rows found, 1 unexpected rows
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1022,2026-07-22,M3618,R-43,2026,fee,120.00
    missing:    B1055,2026-08-16,M7747,R-43,2026,fee,120.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
  unmatched.csv: 13 of 14 expected rows found, 2 unexpected rows
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
    unexpected: B1022,2026-07-22,120.00,Jonas Gerber,Beitrag Jonas Gerber,no_match
    unexpected: B1055,2026-08-16,120.00,Chloé Bachmann,Beitrag Chloé Bachmann,no_match
  credits.csv: 2 of 5 expected rows found, 1 unexpected rows
    missing:    M2399,60.00
    missing:    M8540,260.00
    missing:    M9665,200.00
    unexpected: M8540,140.00
  owed.csv: 27 of 29 expected rows found, 2 unexpected rows
    missing:    M1567,120.00
    missing:    M3618,35.00
    unexpected: M3618,155.00
    unexpected: M7747,120.00
  open_items.csv: 29 of 34 expected rows found, 6 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M6907,2025,fee,2025-01-01,20.00,20.00
    missing:    M8455,2026,fee,2026-03-07,80.00,80.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3618,2026,fee,2026-01-01,120.00,120.00
    unexpected: M6907,2025,fee,,20.00,20.00
    unexpected: M7747,2026,fee,2026-01-01,120.00,120.00
    unexpected: M8455,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 20 of 21 expected rows found, 2 unexpected rows
    missing:    M1567,2026,1,120.00,0.00
    unexpected: M3618,2026,1,155.00,0.00
    unexpected: M7747,2026,1,120.00,0.00
  letters/M1567.txt: missing
  letters: unexpected files ['M3618.txt', 'M7747.txt']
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
    unexpected: 1100,7855.00,5725.00,2130.00
    unexpected: 2000,80.00,605.00,-525.00
    unexpected: 2100,0.00,1180.00,-1180.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10683.87, "1100": 2130.0, "2000": -525.0, "2100": -1180.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M9119-2026', '85.00', None, '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 34 of 46 expected rows found, 12 unexpected rows
    missing:    E01,G0006,M4718,,cancelled,0.00
    missing:    E01,G0005,M6430,,cancelled,0.00
    missing:    E02,G0014,M0776,,cancelled,0.00
    missing:    E03,G0027,M7381,,cancelled,0.00
    missing:    E03,G0024,M1842,,cancelled,0.00
    missing:    E04,G0032,M8957,,cancelled,0.00
    missing:    E04,G0031,M5316,,cancelled,0.00
    missing:    E04,G0044,M0269,,cancelled,0.00
    unexpected: E01,G0006,M4718,,waitlist,0.00
    unexpected: E01,G0005,M6430,,waitlist,0.00
    unexpected: E02,G0014,M0776,,waitlist,0.00
    unexpected: E03,G0027,M7381,,waitlist,0.00
    unexpected: E03,G0024,M1842,,waitlist,0.00
    unexpected: E04,G0032,M8957,,waitlist,0.00
    unexpected: E04,G0031,M5316,,waitlist,0.00
    unexpected: E04,G0044,M0269,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5155.0, "open_total": 2130.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1180.0, "donations": 300.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-12-04,M0680,delete,done
    unexpected: P004,2026-12-04,M0680,delete,deleted
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.703) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv
  allocations.csv: 86 of 92 expected rows found, 10 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1032,2026-06-03,M3861,R-43,2024,event,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,fee,60.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,credit,20.00
    missing:    B1056,2026-06-11,M7636,R-43,2026,fee,60.00
    missing:    B1013,2026-09-04,M1317,R-43,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,event,35.00
  unmatched.csv: 16 of 18 expected rows found, 3 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1056,2026-06-11,60.00,Werner Lüthi,Beitrag Werner Lüthi,no_match
    unexpected: B1013,2026-09-04,120.00,Rosa Suter,Mitgliedschaft Rosa Suter,no_match
  credits.csv: 8 of 9 expected rows found, 0 unexpected rows
    missing:    M3861,20.00
  owed.csv: 35 of 41 expected rows found, 4 unexpected rows
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M1317,120.00
    unexpected: M3535,65.00
    unexpected: M3861,80.00
    unexpected: M7636,60.00
  open_items.csv: 38 of 53 expected rows found, 12 unexpected rows
    missing:    M0279,2025,event,2025-01-01,60.00,60.00
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1494,2025,fee,2025-01-01,120.00,120.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    missing:    M1939,2026,fee,2026-11-01,40.00,40.00
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0279,2025,event,,60.00,60.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M1317,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1494,2025,fee,,120.00,120.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1939,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
    unexpected: M3861,2024,event,,20.00,20.00
  reminders.csv: 16 of 21 expected rows found, 3 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M1317,2026,1,120.00,0.00
    unexpected: M3535,2026,1,65.00,0.00
    unexpected: M7636,2026,1,60.00,0.00
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters: unexpected files ['M1317.txt', 'M7636.txt']
  journal.csv: 13 of 228 expected rows found, 213 unexpected rows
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
    unexpected: 1100,8475.00,5910.00,2565.00
    unexpected: 2000,17.50,225.00,-207.50
    unexpected: 2100,0.00,1300.00,-1300.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16141.15, "1100": 2565.0, "2000": -207.5, "2100": -1300.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M3861-2026', '80.00', None, '2023-08-21', 'Xenia Moser', '')
    unexpected: ('Tx', '', 'M3888-2026', '60.00', None, '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', '', 'M3912-2026', '60.00', None, '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', '', 'M7178-2026', '120.00', None, '2025-11-23', 'David Studer', 'CH2890720038647320602')
  collections.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
    unexpected: MD0008,M3861,RCUR,80.00
  event_participants.csv: 41 of 51 expected rows found, 10 unexpected rows
    missing:    E01,G0015,M7330,,cancelled,0.00
    missing:    E01,G0007,M8285,,cancelled,0.00
    missing:    E01,G0013,M2419,,cancelled,0.00
    missing:    E01,G0004,M9312,,cancelled,0.00
    missing:    E01,G0001,M1645,,cancelled,0.00
    missing:    E02,G0016,M2326,,cancelled,0.00
    missing:    E03,G0026,M8293,,cancelled,0.00
    missing:    E03,G0029,M2728,,cancelled,0.00
    unexpected: E01,G0015,M7330,,waitlist,0.00
    unexpected: E01,G0007,M8285,,waitlist,0.00
    unexpected: E01,G0013,M2419,,waitlist,0.00
    unexpected: E01,G0004,M9312,,waitlist,0.00
    unexpected: E01,G0001,M1645,,waitlist,0.00
    unexpected: E02,G0016,M2326,,waitlist,0.00
    unexpected: E03,G0026,M8293,,waitlist,0.00
    unexpected: E03,G0029,M2728,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5455.0, "open_total": 2565.0, "open_previous_years": 200.0, "event_income": 965.0, "unassigned_receipts": 1300.0, "donations": 203.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P004,2026-11-22,M7941,delete,done
    missing:    P003,2026-12-05,M9157,delete,done
    unexpected: P004,2026-11-22,M7941,delete,deleted
    unexpected: P003,2026-12-05,M9157,delete,deleted
ACCEPTANCE exact=0 of=3 mean=0.6994

```
