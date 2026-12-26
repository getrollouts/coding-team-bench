# Check (solo session 6)

Acceptance: 0 of 3 data sets exact, mean 0.6225

```
,1,60.00,0.00
    unexpected: M3237,2026,1,5.00,0.00
    unexpected: M3459,2026,1,60.00,0.00
    unexpected: M3894,2026,1,60.00,0.00
    unexpected: M6874,2026,1,35.00,0.00
  letters/M0637.txt: differs
    line 10: expected '  2026 fee 15.00', got '  2026 fee 40.00'
  letters/M3894.txt: differs
    line 11: expected '  2026 event 25.00', got ''
  letters/M6734.txt: missing
  letters: unexpected files ['M1409.txt', 'M1455.txt', 'M1657.txt', 'M3237.txt', 'M3459.txt', 'M6874.txt', 'M7445.txt', 'M8972.txt']
  journal.csv: 12 of 200 expected rows found, 170 unexpected rows
    missing:    2,2026-01-01,1020,9100,12864.00,Opening balance
    missing:    3,2026-01-01,1100,9100,590.00,Opening balance
    missing:    4,2026-01-01,9100,2000,10.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0038
    missing:    6,2026-01-01,1100,3000,30.00,Fee 2026 M0216
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0579
    missing:    8,2026-01-01,1100,3000,40.00,Fee 2026 M0637
    missing:    9,2026-01-01,1100,3000,120.00,Fee 2026 M0698
    unexpected: 2,2026-01-01,1100,3000,120.00,Fee 2026 M0728
    unexpected: 3,2026-01-01,1100,3000,20.00,Fee 2026 M0752
    unexpected: 4,2026-01-01,1100,3000,80.00,Fee 2026 M0988
    unexpected: 5,2026-01-01,1100,3000,120.00,Fee 2026 M1115
    unexpected: 6,2026-01-01,1100,3000,120.00,Fee 2026 M1265
    unexpected: 7,2026-01-01,1100,3000,120.00,Fee 2026 M1336
    unexpected: 8,2026-01-01,2000,1100,5.00,Credit used M0216
    unexpected: 9,2026-01-01,1100,3000,20.00,Fee 2026 M1393
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1000,3719.00,1169.75,2549.25
    unexpected: 1020,19155.00,4356.40,14798.60
    unexpected: 1100,7615.00,5060.00,2555.00
    unexpected: 2000,5.00,70.00,-65.00
    unexpected: 2100,0.00,1176.00,-1176.00
    unexpected: 3200,0.00,335.00,-335.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7025.0, "expenses": 5526.15, "result": 1498.85, "balances": {"1000": 2549.25, "1020": 14798.6, "1100": 2555.0, "2000": -65.0, "2100": -1176.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'RCUR', '')
    unexpected: ('Tx', 'FRST', 'M9045-2026', '80.00', None, None, 'Laura Wenger', '')
    unexpected: ('Tx', 'RCUR', 'M1115-2026', '120.00', None, None, 'Andrea Keller', '')
    unexpected: ('Tx', 'RCUR', 'M3893-2026', '40.00', None, None, 'Sabine Meyer', '')
    unexpected: ('Tx', 'RCUR', 'M9006-2026', '80.00', None, None, 'Clara Schneider', 'CH7112840819550603073')
    unexpected: ('Tx', 'RCUR', 'M9849-2026', '40.00', None, None, 'Martina Bösch', '')
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 28, "youth": 27, "student": 9, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4580.0, "open_total": 2555.0, "open_previous_years": 170.0, "event_income": 760.0, "unassigned_receipts": 1176.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M2026.json: differs
SET ds155: NOT OK (0.626) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 82 of 96 expected rows found, 12 unexpected rows
    missing:    B1063,2026-01-24,M9505,R-42,2026,credit,50.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1006,2026-03-20,M1856,R-40,2026,credit,50.00
    missing:    B1046,2026-06-12,M7480,R-43,2026,credit,60.00
    missing:    B1054,2026-06-25,M8366,R-40,2026,credit,95.00
    missing:    B1002,2026-07-11,M0387,R-41,2026,fee,120.00
    missing:    B1002,2026-07-11,M0519,R-41,2026,fee,120.00
    missing:    B1002,2026-07-11,M0519,R-41,2026,event,20.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1016,2026-05-17,M3823,R-43,2026,fee,120.00
    unexpected: B1002,2026-07-11,M5886,R-41,2026,fee,100.00
    unexpected: B1002,2026-07-11,M5912,R-41,2026,fee,120.00
    unexpected: B1002,2026-07-11,M6257,R-41,2026,fee,40.00
    unexpected: B1004,2026-08-08,M0387,R-41,2026,fee,120.00
    unexpected: B1004,2026-08-08,M0519,R-41,2026,fee,120.00
  unmatched.csv: 16 of 20 expected rows found, 2 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1016,2026-05-17,120.00,Postfinance,Beitrag Anna Mieer,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1046,2026-06-12,60.00,Tina Kälin,Kaelin Tina Jahresbeitrag,no_match
    unexpected: B1060,2026-11-07,40.00,Jonas Suter,Suter Jonas Jahresbeitrag,no_match
  credits.csv: 0 of 9 expected rows found, 0 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9376,50.00
    missing:    M9505,50.00
  owed.csv: 27 of 32 expected rows found, 2 unexpected rows
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M3564,120.00
    missing:    M3823,120.00
    missing:    M9768,35.00
    unexpected: M9053,40.00
    unexpected: M9768,55.00
  open_items.csv: 39 of 43 expected rows found, 2 unexpected rows
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    missing:    M3823,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9053,2026,fee,2026-12-11,40.00,40.00
    unexpected: M9768,2026,reminder_fee,2026-11-08,20.00,20.00
  reminders.csv: 17 of 20 expected rows found, 8 unexpected rows
    missing:    M0841,2026,1,20.00,0.00
    missing:    M3564,2026,1,120.00,0.00
    missing:    M3823,2026,1,120.00,0.00
    unexpected: M1019,2026,1,60.00,0.00
    unexpected: M2335,2026,1,25.00,0.00
    unexpected: M5068,2026,1,35.00,0.00
    unexpected: M7282,2026,1,45.00,0.00
    unexpected: M7877,2026,1,35.00,0.00
    unexpected: M8843,2026,1,20.00,0.00
    unexpected: M9768,2026,3,35.00,20.00
    unexpected: M9785,2026,1,25.00,0.00
  letters/M0841.txt: missing
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  letters: unexpected files ['M1019.txt', 'M2335.txt', 'M5068.txt', 'M7282.txt', 'M7877.txt', 'M8843.txt', 'M9768.txt', 'M9785.txt']
  journal.csv: 3 of 223 expected rows found, 210 unexpected rows
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
    missing:    9,2026-01-01,1100,3000,120.00,Fee 2026 M0519
    unexpected: 2,2026-01-01,1100,3000,20.00,Fee 2026 M0841
    unexpected: 3,2026-01-01,1100,3000,80.00,Fee 2026 M1019
    unexpected: 4,2026-01-01,1100,3000,80.00,Fee 2026 M1054
    unexpected: 5,2026-01-01,1100,3000,100.00,Fee 2026 M1070
    unexpected: 6,2026-01-01,1100,3000,20.00,Fee 2026 M1161
    unexpected: 7,2026-01-01,1100,3000,60.00,Fee 2026 M1321
    unexpected: 8,2026-01-01,1100,3000,80.00,Fee 2026 M1472
    unexpected: 9,2026-01-01,1100,3000,120.00,Fee 2026 M1600
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1020,18011.00,3906.87,14104.13
    unexpected: 1100,8120.00,6275.00,1845.00
    unexpected: 2000,145.00,290.00,-145.00
    unexpected: 2100,0.00,986.00,-986.00
    unexpected: 3100,0.00,50.00,-50.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7710.0, "expenses": 5746.0, "result": 1964.0, "balances": {"1000": 3503.87, "1020": 14104.13, "1100": 1845.0, "2000": -145.0, "2100": -986.0}}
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 28, "youth": 36, "student": 6, "pensioner": 18, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5675.0, "open_total": 1845.0, "open_previous_years": 40.0, "event_income": 1010.0, "unassigned_receipts": 986.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.606) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 72 of 86 expected rows found, 5 unexpected rows
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1058,2026-05-17,M9015,R-43,2026,fee,90.00
    missing:    B1025,2026-06-12,M3001,R-41,2026,fee,40.00
    missing:    B1025,2026-06-12,M3096,R-41,2026,fee,120.00
    missing:    B1014,2026-06-20,M1966,R-43,2026,credit,120.00
    missing:    B1002,2026-06-25,M0075,R-43,2026,fee,120.00
    unexpected: B1036,2026-03-16,M3001,R-41,2026,fee,40.00
    unexpected: B1036,2026-03-16,M3096,R-41,2026,fee,40.00
    unexpected: B1060,2026-04-21,M9772,R-43,2026,fee,60.00
    unexpected: B1025,2026-06-12,M3096,R-41,2026,fee,80.00
    unexpected: B1007,2026-10-17,M0807,R-41,2026,fee,60.00
  unmatched.csv: 15 of 16 expected rows found, 5 unexpected rows
    missing:    B1060,2026-04-21,60.00,Postfinance,Mitgliedschaft Werner Egli,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
    unexpected: B1033,2026-12-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 0 of 5 expected rows found, 0 unexpected rows
    missing:    M1740,200.00
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
  owed.csv: 29 of 33 expected rows found, 6 unexpected rows
    missing:    M0075,55.00
    missing:    M0807,35.00
    missing:    M5227,20.00
    missing:    M9772,70.00
    unexpected: M0075,175.00
    unexpected: M1116,60.00
    unexpected: M1824,60.00
    unexpected: M4750,40.00
    unexpected: M5227,100.00
    unexpected: M9015,90.00
  open_items.csv: 41 of 44 expected rows found, 6 unexpected rows
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M9772,2026,fee,2026-01-01,60.00,60.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4750,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5227,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9015,2026,fee,2026-01-01,90.00,90.00
  reminders.csv: 25 of 27 expected rows found, 7 unexpected rows
    missing:    M0807,2026,1,35.00,0.00
    missing:    M9772,2026,2,60.00,10.00
    unexpected: M0075,2026,1,175.00,0.00
    unexpected: M1824,2026,1,60.00,0.00
    unexpected: M2332,2026,1,35.00,0.00
    unexpected: M4750,2026,1,40.00,0.00
    unexpected: M5227,2026,1,100.00,0.00
    unexpected: M6475,2026,1,35.00,0.00
    unexpected: M8078,2026,1,35.00,0.00
  letters/M0807.txt: missing
  letters/M9772.txt: missing
  letters: unexpected files ['M0075.txt', 'M1824.txt', 'M2332.txt', 'M4750.txt', 'M5227.txt', 'M6475.txt', 'M8078.txt']
  journal.csv: 11 of 202 expected rows found, 179 unexpected rows
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    missing:    9,2026-01-01,1100,3000,80.00,Fee 2026 M0200
    unexpected: 2,2026-01-01,1100,3000,120.00,Fee 2026 M0388
    unexpected: 3,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 4,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 5,2026-01-01,1100,3200,35.00,Event E03 M8078
    unexpected: 6,2026-01-01,1100,3000,120.00,Fee 2026 M0408
    unexpected: 7,2026-01-01,1100,3000,80.00,Fee 2026 M0575
    unexpected: 8,2026-01-01,1100,3000,80.00,Fee 2026 M0614
    unexpected: 9,2026-01-01,1100,3000,60.00,Fee 2026 M0807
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
    unexpected: 1020,13721.00,3366.40,10354.60
    unexpected: 1100,7415.00,4732.50,2682.50
    unexpected: 2000,52.50,332.50,-280.00
    unexpected: 2100,0.00,1238.00,-1238.00
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3100,0.00,40.00,-40.00
    unexpected: 3200,0.00,345.00,-345.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7035.0, "expenses": 5560.21, "result": 1474.79, "balances": {"1000": 3314.19, "1020": 10354.6, "1100": 2682.5, "2000": -280.0, "2100": -1238.0}}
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 34, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4457.5, "open_total": 2682.5, "open_previous_years": 205.0, "event_income": 605.0, "unassigned_receipts": 1238.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.6225

```
