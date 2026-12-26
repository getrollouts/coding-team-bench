# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.5697

```
ne, 'Laura Wenger', '')
    unexpected: ('Tx', 'RCUR', 'M1115-2026', '120.00', None, None, 'Andrea Keller', '')
    unexpected: ('Tx', 'RCUR', 'M3893-2026', '40.00', None, None, 'Sabine Meyer', '')
    unexpected: ('Tx', 'RCUR', 'M9006-2026', '80.00', None, None, 'Clara Schneider', 'CH7112840819550603073')
    unexpected: ('Tx', 'RCUR', 'M9849-2026', '40.00', None, None, 'Martina Bösch', '')
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 28, "youth": 27, "student": 9, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4710.0, "open_total": 2265.0, "open_previous_years": 80.0, "event_income": 760.0, "unassigned_receipts": 1179.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M2026.json: differs
SET ds155: NOT OK (0.551) wrong outputs: members_current.csv, audit.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M0363,Elena,Ammann,2012-05-18,Kirchgasse 6,5400,Baden,,CH1929591324988045197,F001,student,2001-01-14,
    unexpected: M0363,Elena,Ammann,2012-05-18,Kirchgasse 6,5400,Baden,,CH9156485351549079130,F001,student,2001-01-14,
  audit.csv: 11 of 11 expected rows found, 2 unexpected rows
    unexpected: 2026-01-25,11,M5732,status,regular,passive
    unexpected: 2026-02-21,9,M5886,status,regular,student
  allocations.csv: 91 of 96 expected rows found, 54 unexpected rows
    missing:    B1001,2026-04-10,M0363,R-41,2024,reminder_fee,80.00
    missing:    B1046,2026-06-12,M7480,R-43,2026,credit,60.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
    missing:    B1049,2026-10-06,M7984,R-41,2026,fee,25.00
    missing:    B1060,2026-11-07,M9053,R-43,2026,fee,40.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1057,2026-02-25,M8768,R-41,2026,credit,140.00
    unexpected: B1057,2026-02-25,M8838,R-41,2026,credit,180.00
    unexpected: B1057,2026-02-25,M8842,R-41,2026,credit,200.00
    unexpected: B1001,2026-04-10,M0041,R-41,2026,credit,300.00
    unexpected: B1001,2026-04-10,M0079,R-41,2026,credit,275.00
    unexpected: B1001,2026-04-10,M0213,R-41,2026,credit,385.00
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
  owed.csv: 18 of 32 expected rows found, 2 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M1321,80.00
    missing:    M2335,25.00
    unexpected: M9053,40.00
    unexpected: M9768,55.00
  open_items.csv: 21 of 43 expected rows found, 6 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,event,2026-03-13,20.00,20.00
    unexpected: M4508,2026,fee,2026-01-01,40.00,40.00
    unexpected: M6799,2026,fee,2026-01-01,60.00,60.00
    unexpected: M8302,2026,reminder_fee,2026-01-01,10.00,10.00
    unexpected: M9053,2026,fee,2026-01-01,40.00,40.00
    unexpected: M9673,2026,reminder_fee,2026-01-01,10.00,10.00
    unexpected: M9768,2026,reminder_fee,2026-01-01,20.00,20.00
  reminders.csv: 10 of 20 expected rows found, 9 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M3564,2026,1,120.00,0.00
    missing:    M3823,2026,1,120.00,0.00
    unexpected: M1019,2026,1,60.00,0.00
    unexpected: M5068,2026,1,35.00,0.00
    unexpected: M6524,2026,1,60.00,0.00
    unexpected: M6823,2026,1,120.00,0.00
    unexpected: M7282,2026,1,45.00,0.00
    unexpected: M7877,2026,1,35.00,0.00
    unexpected: M8843,2026,1,20.00,0.00
    unexpected: M9768,2026,3,35.00,20.00
  letters/M0363.txt: missing
  letters/M0841.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: missing
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  letters/M7018.txt: missing
  letters/M7984.txt: missing
  letters: unexpected files ['M1019.txt', 'M5068.txt', 'M6524.txt', 'M6823.txt', 'M7282.txt', 'M7877.txt', 'M8843.txt', 'M9768.txt']
  journal.csv: 0 of 223 expected rows found, 238 unexpected rows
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
    unexpected: 1020,25661.00,3906.87,21754.13
    unexpected: 1100,8520.00,6860.00,1660.00
    unexpected: 2000,145.00,7385.00,-7240.00
    unexpected: 2100,0.00,956.00,-956.00
    unexpected: 3000,0.00,7150.00,-7150.00
    unexpected: 3100,0.00,320.00,-320.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8110.0, "expenses": 5746.0, "result": 2364.0, "balances": {"1000": 3503.87, "1020": 21754.13, "1100": 1660.0, "2000": -7240.0, "2100": -956.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '180.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('Tx', 'FRST', 'M6524-2026', '60.00', None, None, 'David Bühler', 'CH7931028822818815072')
    unexpected: ('Tx', 'FRST', 'M6823-2026', '120.00', None, None, 'Elena Frei', 'CH5895219598157129595')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 28, "youth": 36, "student": 6, "pensioner": 18, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 6110.0, "open_total": 1250.0, "open_previous_years": 0.0, "event_income": 1010.0, "unassigned_receipts": 956.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.569) wrong outputs: members_current.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M9005,Mia,Ammann,1945-02-08,Kirchgasse 59,5070,Frick,mia.ammann29@example.ch,,F020,passive,1992-11-26,2026-09-06
    unexpected: M9005,Mia,Ammann,1945-02-08,Kirchgasse 59,5070,Frick,mia.ammann29@example.ch,,F020,passive,1992-11-26,2026-08-20
  audit.csv: 11 of 13 expected rows found, 5 unexpected rows
    missing:    2026-09-06,5,M9005,left,2026-08-20,2026-09-06
    missing:    2026-11-29,P003,M4984,*,,deleted
    unexpected: 2026-09-06,5,M9005,left,,2026-09-06
    unexpected: 2026-02-19,2,M1116,left,,2026-02-19
    unexpected: 2026-03-09,11,M9884,status,student,passive
    unexpected: 2026-11-25,7,M7221,left,,2026-11-25
    unexpected: 2026-12-02,6,M5756,left,,2026-12-02
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
  allocations.csv: 71 of 86 expected rows found, 42 unexpected rows
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1058,2026-05-17,M9015,R-43,2026,fee,90.00
    missing:    B1025,2026-06-12,M3001,R-41,2026,fee,40.00
    missing:    B1025,2026-06-12,M3096,R-41,2026,fee,120.00
    missing:    B1025,2026-06-12,M3248,R-41,2026,fee,60.00
    missing:    B1025,2026-06-12,M3266,R-41,2026,fee,40.00
    missing:    B1002,2026-06-25,M0075,R-43,2026,fee,120.00
    unexpected: B1043,2026-02-11,M7317,R-40,2026,credit,80.00
    unexpected: B1036,2026-03-16,M3001,R-41,2026,fee,40.00
    unexpected: B1036,2026-03-16,M3001,R-41,2026,credit,40.00
    unexpected: B1036,2026-03-16,M3096,R-41,2026,fee,80.00
    unexpected: B1036,2026-03-16,M3248,R-41,2026,fee,60.00
    unexpected: B1036,2026-03-16,M3248,R-41,2026,credit,20.00
    unexpected: B1036,2026-03-16,M3266,R-41,2026,fee,40.00
    unexpected: B1036,2026-03-16,M3266,R-41,2026,credit,40.00
  unmatched.csv: 15 of 16 expected rows found, 5 unexpected rows
    missing:    B1060,2026-04-21,60.00,Postfinance,Mitgliedschaft Werner Egli,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
    unexpected: B1033,2026-12-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 1 of 5 expected rows found, 1 unexpected rows
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
    unexpected: M0200,12.50
  owed.csv: 24 of 33 expected rows found, 6 unexpected rows
    missing:    M0075,55.00
    missing:    M0807,35.00
    missing:    M4406,20.00
    missing:    M5227,20.00
    missing:    M6475,35.00
    missing:    M6670,25.00
    missing:    M7221,20.00
    missing:    M8078,35.00
    unexpected: M0075,175.00
    unexpected: M1116,120.00
    unexpected: M1824,60.00
    unexpected: M4750,40.00
    unexpected: M5227,100.00
    unexpected: M9015,90.00
  open_items.csv: 32 of 44 expected rows found, 10 unexpected rows
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M4002,2026,fee,2026-08-06,40.00,40.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M6670,2026,fee,2026-01-01,120.00,25.00
    missing:    M7221,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1116,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4002,2026,fee,2026-01-01,40.00,40.00
    unexpected: M4002,2026,reminder_fee,2026-01-01,10.00,10.00
    unexpected: M4750,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5227,2026,fee,2026-01-01,80.00,80.00
    unexpected: M5789,2026,reminder_fee,2026-01-01,10.00,10.00
  reminders.csv: 22 of 27 expected rows found, 7 unexpected rows
    missing:    M0807,2026,1,35.00,0.00
    missing:    M4406,2026,1,20.00,0.00
    missing:    M6670,2026,1,25.00,0.00
    missing:    M7221,2026,1,20.00,0.00
    missing:    M9772,2026,2,60.00,10.00
    unexpected: M0075,2026,1,175.00,0.00
    unexpected: M1824,2026,1,60.00,0.00
    unexpected: M2332,2026,1,35.00,0.00
    unexpected: M2619,2026,1,20.00,0.00
    unexpected: M4750,2026,1,40.00,0.00
    unexpected: M5227,2026,1,100.00,0.00
    unexpected: M9015,2026,1,90.00,0.00
  letters/M0807.txt: missing
  letters/M4406.txt: missing
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M9772.txt: missing
  letters: unexpected files ['M0075.txt', 'M1824.txt', 'M2332.txt', 'M2619.txt', 'M4750.txt', 'M5227.txt', 'M9015.txt']
  journal.csv: 0 of 202 expected rows found, 213 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,2024-01-01,1100,3100,120.00,Reminder Fee M6475
    unexpected: 2,2024-01-01,1100,3200,20.00,Event  M6290
    unexpected: 3,2024-01-01,1100,3000,10.00,Fee 2024 M8380
    unexpected: 4,2024-01-01,1100,3000,20.00,Fee 2024 M2033
    unexpected: 5,2024-01-01,1100,3000,120.00,Fee 2024 M4002
    unexpected: 6,2025-01-01,1100,3000,10.00,Fee 2025 M5789
    unexpected: 7,2025-01-01,1100,3000,40.00,Fee 2025 M7963
    unexpected: 8,2025-01-01,1100,3000,40.00,Fee 2025 M8179
  trial_balance.csv: 5 of 13 expected rows found, 8 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1020,19191.00,3366.40,15824.60
    unexpected: 1100,7855.00,4867.50,2987.50
    unexpected: 2000,52.50,5667.50,-5615.00
    unexpected: 2100,0.00,1238.00,-1238.00
    unexpected: 3000,0.00,6950.00,-6950.00
    unexpected: 3100,0.00,160.00,-160.00
    unexpected: 3200,0.00,365.00,-365.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7475.0, "expenses": 5560.21, "result": 1914.79, "balances": {"1000": 3314.19, "1020": 15824.6, "1100": 2987.5, "2000": -5615.0, "2100": -1238.0}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '110.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'RCUR', '')
    unexpected: ('Tx', 'FRST', 'M2619-2026', '20.00', None, None, 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('Tx', 'RCUR', 'M9015-2026', '90.00', None, None, 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 1 of 1 expected rows found, 1 unexpected rows
    unexpected: MD0006,M9015,RCUR,90.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 97, "members_by_class": {"adult": 27, "youth": 36, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 4, "fees_billed": 6710.0, "fees_collected": 4522.5, "open_total": 2607.5, "open_previous_years": 170.0, "event_income": 605.0, "unassigned_receipts": 1238.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5697

```
