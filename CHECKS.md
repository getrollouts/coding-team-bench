# Check (solo session 5)

Acceptance: 0 of 3 data sets exact, mean 0.3503

```
6,20.00
    missing:    M6457,60.00
    missing:    M6483,10.00
    unexpected: M0216,5.00
  owed.csv: 26 of 34 expected rows found, 39 unexpected rows
    missing:    M0637,50.00
    missing:    M2864,20.00
    missing:    M2922,25.00
    missing:    M3894,85.00
    missing:    M6534,30.00
    missing:    M6734,35.00
    missing:    M7263,85.00
    missing:    M8972,70.00
    unexpected: M0038,100.00
    unexpected: M0216,25.00
    unexpected: M0579,60.00
    unexpected: M0637,40.00
    unexpected: M0698,200.00
    unexpected: M0728,120.00
    unexpected: M0752,20.00
    unexpected: M1265,120.00
  open_items.csv: 27 of 43 expected rows found, 50 unexpected rows
    missing:    M0637,2026,fee,2026-01-01,40.00,15.00
    missing:    M0637,2026,event,2026-06-11,35.00,35.00
    missing:    M0988,2026,fee,2026-03-22,80.00,80.00
    missing:    M2864,2026,fee,2026-01-01,60.00,20.00
    missing:    M2922,2026,event,2026-09-15,25.00,25.00
    missing:    M3894,2026,event,2026-09-15,25.00,25.00
    missing:    M6501,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M6534,2026,fee,2026-01-01,30.00,30.00
    unexpected: M0038,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0038,2026,event,2026-01-21,20.00,20.00
    unexpected: M0216,2026,fee,2026-01-01,30.00,25.00
    unexpected: M0579,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0637,2026,fee,2026-01-01,40.00,40.00
    unexpected: M0698,2025,fee,2025-01-01,80.00,80.00
    unexpected: M0698,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0728,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 15 of 21 expected rows found, 48 unexpected rows
    missing:    M0637,2026,1,50.00,0.00
    missing:    M2864,2026,1,20.00,0.00
    missing:    M3894,2026,1,85.00,0.00
    missing:    M6534,2026,1,30.00,0.00
    missing:    M6734,2026,1,35.00,0.00
    missing:    M7263,2026,2,75.00,10.00
    unexpected: M0038,2026,1,100.00,0.00
    unexpected: M0216,2026,1,25.00,0.00
    unexpected: M0579,2026,1,60.00,0.00
    unexpected: M0637,2026,1,40.00,0.00
    unexpected: M0698,2026,1,200.00,0.00
    unexpected: M0728,2026,1,120.00,0.00
    unexpected: M0752,2026,1,20.00,0.00
    unexpected: M1115,2026,1,120.00,0.00
  letters/M0637.txt: differs
    line 10: expected '  2026 fee 15.00', got '  2026 fee 40.00'
  letters/M2864.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M3894.txt: differs
    line 11: expected '  2026 event 25.00', got ''
  letters/M6534.txt: missing
  letters/M6734.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M7263.txt: differs
    line 11: expected '  2026 event 35.00', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0038.txt', 'M0216.txt', 'M0579.txt', 'M0698.txt', 'M0728.txt', 'M0752.txt', 'M1115.txt', 'M1265.txt']
  journal.csv: 1 of 200 expected rows found, 192 unexpected rows
    missing:    1,2026-01-01,1000,9100,3719.00,Opening balance
    missing:    2,2026-01-01,1020,9100,12864.00,Opening balance
    missing:    3,2026-01-01,1100,9100,590.00,Opening balance
    missing:    4,2026-01-01,9100,2000,10.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0038
    missing:    6,2026-01-01,1100,3000,30.00,Fee 2026 M0216
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0579
    missing:    8,2026-01-01,1100,3000,40.00,Fee 2026 M0637
    unexpected: 1,2024-01-01,1100,3200,120.00,Event  M7118
    unexpected: 2,2024-01-01,1100,3200,60.00,Event  M3631
    unexpected: 3,2024-01-01,1100,3000,120.00,Fee 2024 M2477
    unexpected: 4,2024-01-01,1100,3000,10.00,Fee 2024 M1409
    unexpected: 5,2025-01-01,1100,3200,40.00,Event  M8972
    unexpected: 6,2025-01-01,1100,3200,40.00,Event  M7445
    unexpected: 7,2025-01-01,1100,3000,120.00,Fee 2025 M2922
    unexpected: 8,2025-01-01,1100,3000,80.00,Fee 2025 M0698
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3000,0.00,6650.00,-6650.00
    missing:    3100,0.00,40.00,-40.00
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1000,3719.00,1169.75,2549.25
    unexpected: 1020,19573.00,4356.40,15216.60
    unexpected: 1100,8145.00,5445.00,2700.00
    unexpected: 2100,0.00,1179.00,-1179.00
    unexpected: 3000,0.00,6980.00,-6980.00
    unexpected: 3100,0.00,50.00,-50.00
    unexpected: 3200,0.00,525.00,-525.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7555.0, "expenses": 5526.15, "result": 2028.85, "balances": {"1000": 2549.25, "1020": 15216.6, "1100": 2700.0, "2000": -95.0, "2100": -1179.0}}
    missing:    ('GrpHdr', 'CtrlSum', '360.00')
    missing:    ('GrpHdr', 'NbOfTxs', '5')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    unexpected: ('GrpHdr', 'CtrlSum', '485.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '7')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'RCUR', '')
    unexpected: ('Tx', 'FRST', 'M0038-2026', '100.00', None, None, 'Elena Brunner', 'CH0862750238655833334')
    unexpected: ('Tx', 'FRST', 'M9045-2026', '80.00', None, None, 'Laura Wenger', '')
    unexpected: ('Tx', 'RCUR', 'M0216-2026', '25.00', None, None, 'Yannick Brunner', '')
    unexpected: ('Tx', 'RCUR', 'M1115-2026', '120.00', None, None, 'Andrea Keller', '')
  collections.csv: 5 of 5 expected rows found, 2 unexpected rows
    unexpected: MD0001,M0038,FRST,100.00
    unexpected: MD0007,M0216,RCUR,25.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 28, "youth": 27, "student": 9, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4955.0, "open_total": 5030.0, "open_previous_years": 410.0, "event_income": 690.0, "unassigned_receipts": 1179.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M2026.json: differs
SET ds155: NOT OK (0.517) wrong outputs: members_current.csv, audit.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M0363,Elena,Ammann,2012-05-18,Kirchgasse 6,5400,Baden,,CH1929591324988045197,F001,student,2001-01-14,
    unexpected: M0363,Elena,Ammann,2012-05-18,Kirchgasse 6,5400,Baden,,CH9156485351549079130,F001,student,2001-01-14,
  audit.csv: 11 of 11 expected rows found, 2 unexpected rows
    unexpected: 2026-01-25,11,M5732,status,regular,passive
    unexpected: 2026-02-21,9,M5886,status,regular,student
  allocations.csv: 87 of 96 expected rows found, 16 unexpected rows
    missing:    B1074,2026-04-03,M8842,R-45,2026,credit,60.00
    missing:    B1001,2026-04-10,M0079,R-41,2026,event,25.00
    missing:    B1001,2026-04-10,M0213,R-41,2026,event,35.00
    missing:    B1001,2026-04-10,M0363,R-41,2024,reminder_fee,80.00
    missing:    B1046,2026-06-12,M7480,R-43,2026,credit,60.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
    missing:    B1049,2026-10-06,M7965,R-41,2026,event,35.00
    missing:    B1049,2026-10-06,M7984,R-41,2026,fee,25.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1074,2026-04-03,M8842,R-45,2026,fee,60.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,120.00
    unexpected: B1001,2026-04-10,M0079,R-41,2026,event,20.00
    unexpected: B1016,2026-05-17,M3823,R-43,2026,fee,120.00
    unexpected: B1039,2026-08-02,M7018,R-42,2026,fee,120.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,fee,80.00
  unmatched.csv: 15 of 20 expected rows found, 3 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1016,2026-05-17,120.00,Postfinance,Beitrag Anna Mieer,no_match
    missing:    B1039,2026-08-02,120.00,Unbekannt,Beitrag,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1019,2026-04-15,90.00,Online Payment,Jahresbeitrag,no_match
    unexpected: B1046,2026-06-12,60.00,Tina Kälin,Kaelin Tina Jahresbeitrag,no_match
    unexpected: B1060,2026-11-07,40.00,Jonas Suter,Suter Jonas Jahresbeitrag,no_match
  credits.csv: 0 of 9 expected rows found, 2 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9376,50.00
    missing:    M9505,50.00
    unexpected: M2930,200.00
    unexpected: M9637,30.00
  owed.csv: 23 of 32 expected rows found, 30 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M2335,25.00
    missing:    M3564,120.00
    missing:    M3823,120.00
    missing:    M7018,120.00
    missing:    M7984,35.00
    missing:    M9632,20.00
    unexpected: M0041,120.00
    unexpected: M0079,145.00
    unexpected: M0307,40.00
    unexpected: M0363,140.00
    unexpected: M0387,120.00
    unexpected: M0519,175.00
    unexpected: M1472,160.00
    unexpected: M1600,120.00
  open_items.csv: 30 of 43 expected rows found, 42 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    missing:    M3823,2026,fee,2026-01-01,120.00,120.00
    missing:    M4508,2026,fee,2026-08-20,40.00,40.00
    missing:    M6799,2026,fee,2026-06-07,60.00,60.00
    unexpected: M0041,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0079,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0079,2026,event,2026-06-26,25.00,25.00
    unexpected: M0307,2025,reminder_fee,2025-01-01,40.00,40.00
    unexpected: M0363,2024,reminder_fee,2024-01-01,120.00,120.00
    unexpected: M0387,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,event,2026-05-15,35.00,35.00
  reminders.csv: 15 of 20 expected rows found, 36 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M3564,2026,1,120.00,0.00
    missing:    M3823,2026,1,120.00,0.00
    missing:    M7018,2026,1,120.00,0.00
    missing:    M7984,2026,1,35.00,0.00
    unexpected: M0041,2026,1,120.00,0.00
    unexpected: M0079,2026,1,145.00,0.00
    unexpected: M0307,2026,1,40.00,0.00
    unexpected: M0363,2026,1,140.00,0.00
    unexpected: M0387,2026,1,120.00,0.00
    unexpected: M0519,2026,1,175.00,0.00
    unexpected: M1019,2026,1,60.00,0.00
    unexpected: M1472,2026,1,160.00,0.00
  letters/M0363.txt: differs
    line 10: expected '  2024 reminder_fee 40.00', got '  2024 reminder_fee 120.00'
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  letters/M7018.txt: missing
  letters/M7984.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters: unexpected files ['M0041.txt', 'M0079.txt', 'M0307.txt', 'M0387.txt', 'M0519.txt', 'M1019.txt', 'M1472.txt', 'M1600.txt']
  journal.csv: 0 of 223 expected rows found, 225 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
    unexpected: 1,2024-01-01,1100,3100,120.00,Reminder Fee M0363
    unexpected: 2,2024-01-01,1100,3000,80.00,Fee 2024 M2335
    unexpected: 3,2024-01-01,1100,3000,10.00,Fee 2024 M3897
    unexpected: 4,2024-01-01,1100,3100,40.00,Reminder Fee M8366
    unexpected: 5,2025-01-01,1100,3100,40.00,Reminder Fee M0307
    unexpected: 6,2025-01-01,1100,3000,20.00,Fee 2025 M7045
    unexpected: 7,2025-01-01,1100,3000,20.00,Fee 2025 M5410
    unexpected: 8,2025-01-01,1100,3100,80.00,Reminder Fee M1472
  trial_balance.csv: 5 of 13 expected rows found, 8 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1020,18621.00,3906.87,14714.13
    unexpected: 1100,8460.00,6680.00,1780.00
    unexpected: 2000,145.00,525.00,-380.00
    unexpected: 2100,0.00,956.00,-956.00
    unexpected: 3000,0.00,7150.00,-7150.00
    unexpected: 3100,0.00,330.00,-330.00
    unexpected: 3200,0.00,570.00,-570.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8050.0, "expenses": 5746.0, "result": 2304.0, "balances": {"1000": 3503.87, "1020": 14714.13, "1100": 1780.0, "2000": -380.0, "2100": -956.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '585.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '6')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'RCUR', '')
    unexpected: ('Tx', 'FRST', 'M3310-2026', '30.00', None, None, 'Renée Roth', 'CH5556013269242994645')
    unexpected: ('Tx', 'FRST', 'M6524-2026', '60.00', None, None, 'David Bühler', 'CH7931028822818815072')
    unexpected: ('Tx', 'FRST', 'M6823-2026', '120.00', None, None, 'Elena Frei', 'CH5895219598157129595')
    unexpected: ('Tx', 'FRST', 'M8838-2026', '80.00', None, None, 'Reto Brunner', 'CH7388471592722209752')
  collections.csv: 2 of 3 expected rows found, 4 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,175.00
    unexpected: MD0007,M3310,FRST,30.00
    unexpected: MD0005,M8768,RCUR,120.00
    unexpected: MD0001,M8838,FRST,80.00
  event_participants.csv: 49 of 54 expected rows found, 3 unexpected rows
    missing:    E04,G0049,,Olivia Schneider,place,0.00
    missing:    E04,G0051,M8842,,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    missing:    E04,G0050,M0519,,waitlist,0.00
    missing:    E04,G0054,,Peter Bösch,waitlist,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 28, "youth": 36, "student": 6, "pensioner": 18, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 6085.0, "open_total": 4270.0, "open_previous_years": 340.0, "event_income": 940.0, "unassigned_receipts": 956.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  run.sh exit code 1: Traceback (most recent call last):
  File "/work/repo/club_admin.py", line 1915, in <module>
    main()
    ~~~~^^
  File "/work/repo/club_admin.py", line 1672, in main
    run_batch(env_input, env_output)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 1816, in run_batch
    member_status = get_member_field_at(member_data, changes_by_member, 'status', check_date)
  File "/work/repo/club_admin.py", line 146, in get_member_field_at
    if change_date and change_date <= on_date:
                       ^^^^^^^^^^^^^^^^^^^^^^
TypeError: '<=' not supported between instances of 'datetime.date' and 'str'
  members_current.csv: missing
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0169.txt: missing
  letters/M0200.txt: missing
  letters/M0388.txt: missing
  letters/M0408.txt: missing
  letters/M0807.txt: missing
  letters/M1196.txt: missing
  letters/M2278.txt: missing
  letters/M2680.txt: missing
  letters/M3333.txt: missing
  letters/M3340.txt: missing
  letters/M4002.txt: missing
  letters/M4406.txt: missing
  letters/M5150.txt: missing
  letters/M5169.txt: missing
  letters/M5449.txt: missing
  letters/M5583.txt: missing
  letters/M5756.txt: missing
  letters/M5789.txt: missing
  letters/M6549.txt: missing
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M7674.txt: missing
  letters/M8179.txt: missing
  letters/M8342.txt: missing
  letters/M8774.txt: missing
  letters/M9772.txt: missing
  letters/M9902.txt: missing
  journal.csv: missing
  trial_balance.csv: missing
  closing.json: missing or not valid JSON
  pain008.xml: missing
  collections.csv: missing
  event_participants.csv: missing
  events_summary.csv: missing
  report.json: missing or not valid JSON
  privacy_log.csv: missing
  privacy/M1575.json: missing
  privacy/M6104.json: missing
ACCEPTANCE exact=0 of=3 mean=0.3503

```
