# Check (solo session 11)

Acceptance: 0 of 3 data sets exact, mean 0.5060

```
xpected rows
    missing:    E01,G0002,M7540,,place,35.00
    missing:    E01,G0005,,Yannick Studer,place,30.00
    missing:    E01,G0001,,Anna Gerber,place,30.00
    missing:    E01,G0004,M4524,,place,35.00
    missing:    E01,G0007,M8449,,waitlist,0.00
    missing:    E01,G0006,,Reto Schneider,waitlist,0.00
    missing:    E01,G0003,,Anna Moser,waitlist,0.00
    missing:    E02,G0018,M1891,,place,35.00
    unexpected: E01,G0001,,Anna Gerber,place,30.0
    unexpected: E01,G0002,M7540,,place,35.0
    unexpected: E01,G0003,,Anna Moser,waitlist,0.0
    unexpected: E01,G0004,M4524,,place,35.0
    unexpected: E01,G0005,,Yannick Studer,place,30.0
    unexpected: E01,G0006,,Reto Schneider,waitlist,0.0
    unexpected: E01,G0007,M8449,,waitlist,0.0
    unexpected: E02,G0008,M1228,,cancelled,0.0
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5220.0, "open_total": 2175.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 580.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-07,M0551,delete,done
    unexpected: P001,2026-11-07,M0551,delete,deleted
  privacy/M2167.json: differs
  privacy/M7439.json: differs
  donations.csv: missing
SET ds255: NOT OK (0.469) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv, privacy, donations.csv
  allocations.csv: 64 of 86 expected rows found, 11 unexpected rows
    missing:    ,2026-01-01,M8540,R-47,2026,fee,80.00
    missing:    B1013,2026-01-26,M3031,R-40,2026,fee,30.00
    missing:    B1033,2026-02-11,M5316,R-40,2026,fee,60.00
    missing:    B1033,2026-02-11,M5316,R-40,2026,credit,50.00
    missing:    B1043,2026-03-23,M6722,R-40,2026,fee,80.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1007,2026-05-26,M1260,R-40,2026,fee,80.00
    missing:    B1066,2026-06-27,M9583,R-43,2026,fee,60.00
    unexpected: B1013,2026-01-26,M3031,R-42,2026,fee,30.00
    unexpected: B1033,2026-02-11,M5316,R-42,2026,fee,60.00
    unexpected: B1033,2026-02-11,M5316,R-42,2026,credit,50.00
    unexpected: B1043,2026-03-23,M6722,R-42,2026,fee,80.00
    unexpected: B1007,2026-05-26,M1260,R-42,2026,fee,80.00
    unexpected: B1010,2026-07-05,M1842,R-40,2026,credit,20.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
    unexpected: B1037,2026-11-04,M6062,R-41,2026,fee,60.00
  unmatched.csv: 13 of 14 expected rows found, 8 unexpected rows
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
    unexpected: B1069,2026-04-03,60.00,Sammelzahlung,Beitraege M7640 und M2399,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1031,2026-07-02,40.00,Martina Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1058,2026-08-17,140.00,Jonas Wyss,Familie Wyss Beitrag 2026,no_match
    unexpected: B1059,2026-10-06,100.00,Werner Ammann,Mitgliederbeitrag 2026 m8851,no_match
    unexpected: B1044,2026-10-09,40.00,Postfinance,Mitgliedschaft Anna Bueler,no_match
    unexpected: B1065,2026-10-20,120.00,Postfinance,Mitgliedschaft Laura Muelaer,no_match
  credits.csv: 0 of 5 expected rows found, 1 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M5316,50.00
    missing:    M8540,260.00
    missing:    M9665,200.00
    unexpected: M8540,80.00
  owed.csv: 26 of 29 expected rows found, 9 unexpected rows
    missing:    M1567,120.00
    missing:    M6062,25.00
    missing:    M8851,25.00
    unexpected: M0382,20.00
    unexpected: M0646,120.00
    unexpected: M1842,20.00
    unexpected: M5034,25.00
    unexpected: M5778,25.00
    unexpected: M6847,40.00
    unexpected: M8851,125.00
    unexpected: M9304,120.00
  open_items.csv: 32 of 34 expected rows found, 9 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    unexpected: M0382,2026,event,2026-08-26,20.00,20.00
    unexpected: M0646,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1842,2026,event,2026-08-26,20.00,20.00
    unexpected: M5034,2026,event,2026-04-23,25.00,25.00
    unexpected: M5778,2026,event,2026-05-02,25.00,25.00
    unexpected: M6847,2026,fee,2026-01-01,40.00,40.00
    unexpected: M8851,2026,fee,2026-01-01,100.00,100.00
    unexpected: M9304,2026,fee,2026-02-25,120.00,120.00
  reminders.csv: 0 of 21 expected rows found, 23 unexpected rows
    missing:    M0202,2026,1,105.00,0.00
    missing:    M0269,2026,1,140.00,0.00
    missing:    M0757,2026,1,20.00,0.00
    missing:    M1541,2026,1,120.00,0.00
    missing:    M1567,2026,1,120.00,0.00
    missing:    M3026,2026,1,120.00,0.00
    missing:    M3307,2026,1,120.00,0.00
    missing:    M3313,2026,1,80.00,0.00
    unexpected: M0202,2026,1,80.0,0.0
    unexpected: M0269,2026,1,120.0,0.0
    unexpected: M0646,2026,1,120.0,0.0
    unexpected: M0757,2026,1,20.0,0.0
    unexpected: M1541,2026,1,120.0,0.0
    unexpected: M3026,2026,1,120.0,0.0
    unexpected: M3307,2026,1,120.0,0.0
    unexpected: M3313,2026,1,80.0,0.0
  letters/M0202.txt: differs
    line 13: expected 'Total: 105.00', got 'Total: 80.00'
  letters/M0269.txt: differs
    line 13: expected 'Total: 140.00', got 'Total: 120.00'
  letters/M1567.txt: missing
  letters/M6062.txt: missing
  letters: unexpected files ['M0646.txt', 'M6847.txt', 'M8851.txt', 'M9583.txt']
  journal.csv: 0 of 207 expected rows found, 220 unexpected rows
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
  trial_balance.csv: 5 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    missing:    3200,0.00,815.00,-815.00
    missing:    3300,0.00,300.00,-300.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1020,16074.00,5630.13,10443.87
    unexpected: 1100,8255.00,5530.00,2725.00
    unexpected: 2000,0.00,400.00,-400.00
    unexpected: 2100,0.00,1560.00,-1560.00
    unexpected: 3000,0.00,7360.00,-7360.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 7755.0, "expenses": 6931.85, "result": 823.15, "balances": {"1000": "3355.28", "1020": "10443.87", "1100": "2725.00", "2000": "-400.00", "2100": "-1560.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('GrpHdr', 'CtrlSum', '180.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('Tx', 'FRST', 'M9119-2026', '60.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', 'MD0010', '2023-12-14', 'Laura Müller', 'CH4545977770997541130')
  collections.csv: 0 of 1 expected rows found, 2 unexpected rows
    missing:    MD0005,M9119,FRST,85.00
    unexpected: MD0005,M9119,FRST,60.00
    unexpected: MD0010,M9304,FRST,120.00
  event_participants.csv: 0 of 46 expected rows found, 46 unexpected rows
    missing:    E01,G0007,,Ben Graf,place,30.00
    missing:    E01,G0004,M5778,,place,25.00
    missing:    E01,G0008,M5336,,place,0.00
    missing:    E01,G0006,M4718,,cancelled,0.00
    missing:    E01,G0005,M6430,,cancelled,0.00
    missing:    E01,G0002,M0202,,place,25.00
    missing:    E01,G0003,M9119,,place,25.00
    missing:    E01,G0001,,Björn Bühler,place,30.00
    unexpected: E01,G0001,,Björn Bühler,place,30.0
    unexpected: E01,G0002,M0202,,place,25.0
    unexpected: E01,G0003,M9119,,place,25.0
    unexpected: E01,G0004,M5778,,place,25.0
    unexpected: E01,G0005,M6430,,cancelled,0.0
    unexpected: E01,G0006,M4718,,cancelled,0.0
    unexpected: E01,G0007,,Ben Graf,place,30.0
    unexpected: E01,G0008,M5336,,place,0
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 4920.0, "open_total": 2455.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 1560.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-12-04,M0680,delete,done
    unexpected: P004,2026-12-04,M0680,delete,deleted
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
  donations.csv: missing
SET ds266: NOT OK (0.579) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy_log.csv, donations.csv
  allocations.csv: 72 of 92 expected rows found, 12 unexpected rows
    missing:    ,2026-01-01,M4287,R-47,2026,fee,5.00
    missing:    ,2026-01-01,M7089,R-47,2026,fee,12.50
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1023,2026-02-13,M2251,R-40,2026,fee,120.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1072,2026-03-14,M9383,R-41,2026,fee,100.00
    missing:    B1075,2026-04-03,M1645,R-45,2026,event,35.00
    unexpected: B1038,2026-01-19,M4330,R-43,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4330,R-43,2026,credit,140.00
    unexpected: B1050,2026-02-09,M6899,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9901,R-41,2026,fee,20.00
    unexpected: B1075,2026-04-03,M5364,R-45,2026,fee,120.00
    unexpected: B1071,2026-06-22,M8996,R-41,2026,fee,60.00
    unexpected: B1029,2026-07-14,M3194,R-43,2026,fee,80.00
  unmatched.csv: 16 of 18 expected rows found, 5 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1023,2026-02-13,120.00,E-Banking,Mitgliederbeitrag 2026 m2251,no_match
    unexpected: B1053,2026-09-09,120.00,Postfinance,Wsys Björn Jahresbeitrag,no_match
    unexpected: B1044,2026-09-16,120.00,Anna Brunner,Familie Brunner Beitrag 2026,no_match
    unexpected: B1045,2026-10-04,60.00,Zoe Lüthi,Familie Lüthi Beitrag 2026,no_match
    unexpected: B1051,2026-11-11,12.50,Vera Bösch,Familie Bösch Beitrag 2026,no_match
  credits.csv: 2 of 9 expected rows found, 0 unexpected rows
    missing:    M1540,20.00
    missing:    M3826,90.00
    missing:    M3861,20.00
    missing:    M4591,10.00
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M8123,50.00
  owed.csv: 33 of 41 expected rows found, 10 unexpected rows
    missing:    M2251,35.00
    missing:    M3194,115.00
    missing:    M4330,120.00
    missing:    M6899,35.00
    missing:    M7240,35.00
    missing:    M8996,20.00
    missing:    M9383,55.00
    missing:    M9901,20.00
    unexpected: M1645,35.00
    unexpected: M2251,155.00
    unexpected: M2643,80.00
    unexpected: M3194,35.00
    unexpected: M5869,35.00
    unexpected: M6843,35.00
    unexpected: M7240,155.00
    unexpected: M8878,20.00
  open_items.csv: 47 of 53 expected rows found, 9 unexpected rows
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M6899,2026,fee,2026-01-01,60.00,35.00
    missing:    M8996,2026,fee,2026-01-01,60.00,20.00
    missing:    M9383,2026,fee,2026-01-01,120.00,20.00
    missing:    M9901,2026,fee,2026-12-27,20.00,20.00
    unexpected: M1645,2026,event,2026-06-07,35.00,35.00
    unexpected: M2251,2026,fee,2026-01-01,120.00,120.00
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M5869,2026,event,2026-02-24,35.00,35.00
    unexpected: M6843,2026,event,2026-02-24,35.00,35.00
    unexpected: M7240,2026,fee,2026-01-01,120.00,120.00
    unexpected: M8878,2026,event,2026-04-20,20.00,20.00
    unexpected: M9312,2026,event,2026-04-20,20.00,20.00
  reminders.csv: 0 of 21 expected rows found, 19 unexpected rows
    missing:    M0198,2026,1,30.00,0.00
    missing:    M1282,2026,1,120.00,0.00
    missing:    M1527,2026,1,60.00,0.00
    missing:    M2231,2026,1,80.00,0.00
    missing:    M2419,2026,1,85.00,0.00
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    unexpected: M0198,2026,1,10.0,0.0
    unexpected: M1282,2026,1,120.0,0.0
    unexpected: M1527,2026,1,60.0,0.0
    unexpected: M2231,2026,1,80.0,0.0
    unexpected: M2251,2026,1,120.0,0.0
    unexpected: M2419,2026,1,60.0,0.0
    unexpected: M2643,2026,1,80.0,0.0
    unexpected: M3255,2026,1,80.0,0.0
  letters/M0198.txt: differs
    line 13: expected 'Total: 30.00', got 'Total: 10.00'
  letters/M2419.txt: differs
    line 13: expected 'Total: 85.00', got 'Total: 60.00'
  letters/M3194.txt: missing
  letters/M3255.txt: differs
    line 13: expected 'Total: 115.00', got 'Total: 80.00'
  letters/M3535.txt: differs
    line 13: expected 'Total: 95.00', got 'Total: 60.00'
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M4330.txt: missing
  letters/M6182.txt: differs
    line 13: expected 'Total: 115.00', got 'Total: 80.00'
  letters/M6899.txt: missing
  letters/M8011.txt: differs
    line 13: expected 'Total: 155.00', got 'Total: 120.00'
  letters/M8996.txt: missing
  letters/M9383.txt: missing
  letters: unexpected files ['M2251.txt', 'M2643.txt', 'M7240.txt']
  journal.csv: 2 of 228 expected rows found, 242 unexpected rows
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
  trial_balance.csv: 6 of 14 expected rows found, 7 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3000,0.00,7230.00,-7230.00
    missing:    3200,0.00,965.00,-965.00
    missing:    3300,0.00,203.00,-203.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1020,19375.00,3346.85,16028.15
    unexpected: 1100,8795.00,6037.50,2757.50
    unexpected: 2000,0.00,17.50,-17.50
    unexpected: 2100,0.00,1452.50,-1452.50
    unexpected: 3000,0.00,7550.00,-7550.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8375.0, "expenses": 4111.58, "result": 4263.42, "balances": {"1000": "5057.27", "1020": "16028.15", "1100": "2757.50", "2000": "-17.50", "2100": "-1452.50"}}
  event_participants.csv: 0 of 51 expected rows found, 51 unexpected rows
    missing:    E01,G0012,M7430,,place,20.00
    missing:    E01,G0015,M7330,,cancelled,0.00
    missing:    E01,G0006,M2281,,place,20.00
    missing:    E01,G0003,M9978,,place,20.00
    missing:    E01,G0005,M9157,,place,0.00
    missing:    E01,G0007,M8285,,cancelled,0.00
    missing:    E01,G0002,M9312,,place,20.00
    missing:    E01,G0013,M2419,,cancelled,0.00
    unexpected: E01,G0001,M1645,,cancelled,0.0
    unexpected: E01,G0002,M9312,,place,20.0
    unexpected: E01,G0003,M9978,,place,20.0
    unexpected: E01,G0004,M9312,,cancelled,0.0
    unexpected: E01,G0005,M9157,,place,0
    unexpected: E01,G0006,M2281,,place,20.0
    unexpected: E01,G0007,M8285,,cancelled,0.0
    unexpected: E01,G0008,M4936,,place,20.0
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5220.0, "open_total": 3015.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 1452.5}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P004,2026-11-22,M7941,delete,done
    missing:    P003,2026-12-05,M9157,delete,done
    unexpected: P004,2026-11-22,M7941,delete,deleted
    unexpected: P003,2026-12-05,M9157,delete,deleted
  donations.csv: missing
ACCEPTANCE exact=0 of=3 mean=0.5060

```
