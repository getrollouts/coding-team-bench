# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.5194

```

    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M1115-2026', '120.00', '', '2025-04-20', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M3893-2026', '40.00', '', '2023-09-09', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M9006-2026', '80.00', '', '2026-07-20', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M9045-2026', '80.00', '', '2026-08-22', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M9849-2026', '40.00', '', '2025-10-16', 'SC Example', 'CH9300762011623852957')
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 27, "youth": 27, "student": 8, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 3815.0, "open_total": 3590.0, "open_previous_years": 320.0, "event_income": 1185.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-11-12,M7116,delete,deleted
    unexpected: P004,2026-11-12,M7116,delete,done
  privacy/M2026.json: differs
SET ds155: NOT OK (0.540) wrong outputs: duplicates.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  duplicates.csv: 1 of 1 expected rows found, 3 unexpected rows
    unexpected: M1070,M5912,email
    unexpected: M3823,M3894,email
    unexpected: M5509,M6524,email
  allocations.csv: 58 of 96 expected rows found, 30 unexpected rows
    missing:    B1063,2026-01-24,M9505,R-42,2026,credit,50.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1057,2026-02-25,M8768,R-41,2026,fee,120.00
    missing:    B1057,2026-02-25,M8838,R-41,2026,fee,80.00
    missing:    B1057,2026-02-25,M8842,R-41,2026,fee,60.00
    missing:    B1022,2026-03-01,M4915,R-43,2026,fee,80.00
    missing:    B1006,2026-03-20,M1856,R-40,2026,credit,50.00
    missing:    B1073,2026-04-03,M8366,R-45,2024,reminder_fee,40.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1063,2026-01-24,M9505,R-47,2026,credit,50.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1066,2026-02-13,M9637,R-47,2026,credit,10.00
    unexpected: B1057,2026-02-25,M1019,R-41,2026,fee,80.00
    unexpected: B1057,2026-02-25,M1019,R-41,2026,event,35.00
    unexpected: B1057,2026-02-25,M1019,R-41,2026,event,25.00
    unexpected: B1057,2026-02-25,M1019,R-47,2026,credit,120.00
  unmatched.csv: 17 of 20 expected rows found, 6 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1073,2026-04-03,120.00,Sammelzahlung,Beitraege M8366 und M5554,multi_member
    unexpected: B1074,2026-04-03,120.00,Sammelzahlung,Beitraege M7480 und M8842,multi_member
    unexpected: B1050,2026-06-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1051,2026-07-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1056,2026-11-08,80.00,Postfinance,Mitgliedschaft Yannick Baumgartier,no_match
  credits.csv: 6 of 9 expected rows found, 7 unexpected rows
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    unexpected: M0387,140.00
    unexpected: M1019,200.00
    unexpected: M1054,155.00
    unexpected: M2862,220.00
    unexpected: M5410,140.00
    unexpected: M5886,160.00
    unexpected: M8582,60.00
  owed.csv: 26 of 32 expected rows found, 17 unexpected rows
    missing:    M0519,15.00
    missing:    M1019,60.00
    missing:    M1054,105.00
    missing:    M3564,120.00
    missing:    M7984,35.00
    missing:    M9768,35.00
    unexpected: M0519,155.00
    unexpected: M4915,80.00
    unexpected: M5463,80.00
    unexpected: M5509,60.00
    unexpected: M5912,120.00
    unexpected: M6257,40.00
    unexpected: M7965,75.00
    unexpected: M7971,120.00
  open_items.csv: 36 of 43 expected rows found, 19 unexpected rows
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M1019,2026,event,2026-05-15,35.00,35.00
    missing:    M1019,2026,event,2026-06-26,25.00,25.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    missing:    M7984,2026,fee,2026-01-01,60.00,35.00
    unexpected: M0519,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,event,2026-05-15,35.00,35.00
    unexpected: M4915,2026,fee,2026-03-14,80.00,80.00
    unexpected: M5463,2026,fee,2026-01-01,80.00,80.00
    unexpected: M5509,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5912,2026,fee,2026-01-01,120.00,120.00
    unexpected: M6257,2026,fee,2026-01-01,40.00,40.00
    unexpected: M7965,2026,fee,2026-01-01,40.00,40.00
  reminders.csv: missing
  letters/M1054.txt: missing
  letters/M1070.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M3564.txt: missing
  letters/M7984.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M2335.txt', 'M4915.txt', 'M5068.txt', 'M5463.txt', 'M5509.txt', 'M5912.txt', 'M6257.txt', 'M7282.txt']
  journal.csv: 86 of 223 expected rows found, 160 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    85,2026-01-01,2000,1100,30.00,Credit used M9637
    missing:    86,2026-01-03,1020,1100,120.00,Payment B1048
    missing:    87,2026-01-04,1020,2100,50.00,Unassigned B1045
    unexpected: 1,2024-01-01,1100,3100,120.00,Reminder fee M0363
    unexpected: 2,2024-01-01,1100,3100,40.00,Reminder fee M8366
    unexpected: 3,2025-01-01,1100,3100,40.00,Reminder fee M0307
    unexpected: 4,2025-01-01,1100,3100,80.00,Reminder fee M1472
    unexpected: 84,2026-01-01,1000,9100,5343.00,Opening balance
    unexpected: 85,2026-01-01,1020,9100,10835.00,Opening balance
    unexpected: 86,2026-01-01,1100,9100,410.00,Opening balance
    unexpected: 87,2026-01-01,9100,2000,230.00,Opening balance
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5813.00,1839.13,3973.87
    unexpected: 1020,17065.00,3906.87,13158.13
    unexpected: 1100,8380.00,7630.00,750.00
    unexpected: 2000,1400.00,230.00,1170.00
    unexpected: 3100,0.00,330.00,-330.00
    unexpected: 3200,0.00,1090.00,-1090.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8440.0, "expenses": 5746.0, "result": 2694.0, "balances": {"1000": 3973.87, "1020": 13158.13, "1100": 750.0, "2000": 1170.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '535.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '5')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M0519-2026', '155.00', '', '2025-03-19', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M6524-2026', '60.00', '', '2026-05-18', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M6823-2026', '120.00', '', '2025-08-15', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M8768-2026', '120.00', '', '2026-06-23', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M8838-2026', '80.00', '', '2026-01-01', 'SC Example', 'CH9300762011623852957')
  collections.csv: 2 of 3 expected rows found, 3 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,155.00
    unexpected: MD0005,M8768,RCUR,120.00
    unexpected: MD0001,M8838,FRST,80.00
  event_participants.csv: 52 of 54 expected rows found, 2 unexpected rows
    missing:    E04,G0049,,Olivia Schneider,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0053,M8843,,place,20.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,3,20.00,50.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 25, "youth": 36, "student": 7, "pensioner": 18, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 4490.0, "open_total": 3040.0, "open_previous_years": 40.0, "event_income": 1090.0, "unassigned_receipts": 0.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.486) wrong outputs: duplicates.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  duplicates.csv: 2 of 2 expected rows found, 7 unexpected rows
    unexpected: M0388,M1575,email
    unexpected: M0388,M5789,email
    unexpected: M1116,M3248,email
    unexpected: M1575,M5789,email
    unexpected: M2332,M2604,email
    unexpected: M3001,M3265,email
    unexpected: M4392,M4406,email
  allocations.csv: 48 of 86 expected rows found, 19 unexpected rows
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1066,2026-04-03,M1876,R-45,2026,fee,80.00
    missing:    B1066,2026-04-03,M1966,R-45,2026,fee,120.00
    missing:    B1067,2026-04-03,M4730,R-45,2026,credit,120.00
    missing:    B1067,2026-04-03,M6948,R-45,2026,fee,40.00
    missing:    B1058,2026-05-17,M9015,R-43,2026,fee,90.00
    unexpected: B1012,2026-01-17,M1740,R-47,2026,credit,40.00
    unexpected: B1036,2026-03-16,M5227,R-44,2026,fee,80.00
    unexpected: B1060,2026-04-21,M9772,R-43,2026,fee,60.00
    unexpected: B1005,2026-05-09,M0200,R-44,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-44,2026,event,12.50
    unexpected: B1025,2026-06-12,M3001,R-42,2026,fee,40.00
    unexpected: B1025,2026-06-12,M3001,R-47,2026,credit,220.00
    unexpected: B1014,2026-06-20,M1966,R-43,2026,fee,120.00
  unmatched.csv: 14 of 16 expected rows found, 7 unexpected rows
    missing:    B1060,2026-04-21,60.00,Postfinance,Mitgliedschaft Werner Egli,no_match
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1066,2026-04-03,200.00,Sammelzahlung,Beitraege M1966 und M1876,multi_member
    unexpected: B1067,2026-04-03,160.00,Sammelzahlung,Beitraege M6948 und M4730,multi_member
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
    unexpected: B1033,2026-12-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 3 of 5 expected rows found, 6 unexpected rows
    missing:    M1966,120.00
    missing:    M4730,120.00
    unexpected: M0027,260.00
    unexpected: M0200,247.50
    unexpected: M0575,140.00
    unexpected: M3001,220.00
    unexpected: M4750,260.00
    unexpected: M7674,140.00
  owed.csv: 27 of 33 expected rows found, 24 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M0807,35.00
    missing:    M4406,20.00
    missing:    M7674,120.00
    missing:    M9772,70.00
    unexpected: M0075,175.00
    unexpected: M0614,115.00
    unexpected: M0807,60.00
    unexpected: M1824,60.00
    unexpected: M1876,80.00
    unexpected: M3096,120.00
    unexpected: M3248,60.00
    unexpected: M3266,40.00
  open_items.csv: 37 of 44 expected rows found, 28 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M7674,2026,fee,2026-01-01,120.00,120.00
    missing:    M9772,2026,fee,2026-01-01,60.00,60.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0614,2026,fee,2026-06-22,80.00,80.00
    unexpected: M0614,2026,event,2026-01-01,35.00,35.00
    unexpected: M0807,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1876,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3096,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3248,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: missing
  letters/M0200.txt: missing
  letters/M0807.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M4002.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M4406.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M5789.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M7674.txt: missing
  letters/M9772.txt: missing
  letters/M9902.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M0075.txt', 'M0614.txt', 'M1824.txt', 'M1876.txt', 'M2332.txt', 'M3096.txt', 'M3248.txt', 'M3266.txt']
  journal.csv: 3 of 202 expected rows found, 203 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,2024-01-01,1100,3200,20.00,Event  M6290
    unexpected: 2,2024-01-01,1100,3100,120.00,Reminder fee M6475
    unexpected: 3,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 4,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 5,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 6,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 7,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 8,2026-01-01,1100,3200,35.00,Event E03 M8078
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5848.00,2193.81,3654.19
    unexpected: 1020,12473.00,3366.40,9106.60
    unexpected: 1100,7555.00,6287.50,1267.50
    unexpected: 2000,1497.50,212.50,1285.00
    unexpected: 3100,0.00,160.00,-160.00
    unexpected: 3200,0.00,765.00,-765.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7515.0, "expenses": 5560.21, "result": 1954.79, "balances": {"1000": 3654.19, "1020": 9106.6, "1100": 1267.5, "2000": 1285.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '110.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M2619-2026', '20.00', '', '2026-04-09', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M9015-2026', '90.00', '', '2025-07-13', 'SC Example', 'CH9300762011623852957')
  collections.csv: 1 of 1 expected rows found, 1 unexpected rows
    unexpected: MD0006,M9015,RCUR,90.00
  event_participants.csv: 41 of 42 expected rows found, 1 unexpected rows
    missing:    E01,G0005,M8445,,place,0.00
    unexpected: E01,G0005,M8445,,place,25.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E01,Tournament,2026-04-04,4,4,0,50.00,0.00
    unexpected: E01,Tournament,2026-04-04,4,4,0,75.00,0.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 3285.0, "open_total": 3910.0, "open_previous_years": 245.0, "event_income": 765.0, "unassigned_receipts": 0.0}
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5194

```
