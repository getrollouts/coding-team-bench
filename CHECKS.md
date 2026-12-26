# Check (solo session 8)

Acceptance: 0 of 3 data sets exact, mean 0.7114

```
SET ds144: NOT OK (0.688) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, privacy_log.csv, privacy
  allocations.csv: 73 of 82 expected rows found, 2 unexpected rows
    missing:    B1062,2026-04-03,M6457,R-45,2026,credit,60.00
    missing:    B1034,2026-04-11,M6554,R-41,2026,fee,120.00
    missing:    B1034,2026-04-11,M6712,R-41,2026,fee,40.00
    missing:    B1034,2026-04-11,M6712,R-41,2026,event,35.00
    missing:    B1034,2026-04-11,M6734,R-41,2026,fee,25.00
    missing:    B1036,2026-06-20,M7072,R-43,2026,fee,60.00
    missing:    B1037,2026-07-20,M7072,R-43,2026,fee,60.00
    missing:    B1018,2026-08-03,M3631,R-43,2024,event,60.00
    unexpected: B1034,2026-04-11,M2864,R-41,2026,fee,20.00
    unexpected: B1034,2026-04-11,M2477,R-41,2026,credit,200.00
  unmatched.csv: 17 of 17 expected rows found, 3 unexpected rows
    unexpected: B1036,2026-06-20,60.00,Zoe Baumgartner,Beitrag Zoe Baumgartner,no_match
    unexpected: B1037,2026-07-20,60.00,Zoe Baumgartner,Beitrag Zoe Baumgartner,no_match
    unexpected: B1018,2026-08-03,100.00,Reto Meyer,Mitgliedschaft Reto Meyer,no_match
  credits.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    M6457,60.00
    unexpected: M2477,200.00
  owed.csv: 31 of 34 expected rows found, 6 unexpected rows
    missing:    M2864,20.00
    missing:    M6734,35.00
    missing:    M8972,70.00
    unexpected: M3631,100.00
    unexpected: M6554,120.00
    unexpected: M6712,75.00
    unexpected: M6734,60.00
    unexpected: M7072,120.00
    unexpected: M8972,35.00
  open_items.csv: 40 of 43 expected rows found, 7 unexpected rows
    missing:    M2864,2026,fee,2026-01-01,60.00,20.00
    missing:    M6734,2026,fee,2026-01-01,60.00,35.00
    missing:    M8972,2026,event,2026-06-11,35.00,35.00
    unexpected: M3631,2024,event,2024-01-01,60.00,60.00
    unexpected: M3631,2026,fee,2026-01-01,40.00,40.00
    unexpected: M6554,2026,fee,2026-01-01,120.00,120.00
    unexpected: M6712,2026,fee,2026-12-08,40.00,40.00
    unexpected: M6712,2026,event,2026-02-14,35.00,35.00
    unexpected: M6734,2026,fee,2026-01-01,60.00,60.00
    unexpected: M7072,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 19 of 21 expected rows found, 12 unexpected rows
    missing:    M2864,2026,1,20.00,0.00
    missing:    M6734,2026,1,35.00,0.00
    unexpected: M2922,2026,1,25.00,0.00
    unexpected: M3237,2026,1,5.00,0.00
    unexpected: M3631,2026,1,100.00,0.00
    unexpected: M6554,2026,1,120.00,0.00
    unexpected: M6734,2026,1,60.00,0.00
    unexpected: M6874,2026,1,35.00,0.00
    unexpected: M7072,2026,1,120.00,0.00
    unexpected: M7445,2026,1,40.00,0.00
  letters/M2864.txt: missing
  letters/M6734.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters: unexpected files ['M2922.txt', 'M3237.txt', 'M3631.txt', 'M6554.txt', 'M6874.txt', 'M7072.txt', 'M7445.txt', 'M8972.txt']
  journal.csv: 83 of 200 expected rows found, 105 unexpected rows
    missing:    82,2026-01-21,1100,3200,20.00,Event E01 M0038
    missing:    83,2026-01-21,1100,3200,20.00,Event E01 M2477
    missing:    84,2026-01-21,1000,3200,30.00,Event E01 guest G0002
    missing:    85,2026-01-26,1020,1100,60.00,Payment B1028
    missing:    86,2026-01-28,1020,1100,40.00,Payment B1025
    missing:    87,2026-02-04,4100,1000,95.98,Receipt R008 Insurance
    missing:    88,2026-02-05,1020,2100,80.00,Unassigned B1048
    missing:    89,2026-02-11,1020,1100,40.00,Payment B1023
    unexpected: 82,2026-01-21,1100,3200,20.00,Event E01 M2477
    unexpected: 83,2026-01-21,1100,3200,20.00,Event E01 M0038
    unexpected: 84,2026-01-26,1020,1100,60.00,Payment B1028
    unexpected: 85,2026-01-28,1020,1100,40.00,Payment B1025
    unexpected: 86,2026-02-04,4100,1000,95.98,Receipt R008 Insurance
    unexpected: 87,2026-02-05,1020,2100,80.00,Unassigned B1048
    unexpected: 88,2026-02-11,1020,1100,40.00,Payment B1023
    unexpected: 89,2026-02-14,1100,3000,80.00,Fee 2026 M9006
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1000,3719.00,1169.75,2549.25
    unexpected: 1020,19340.00,4356.40,14983.60
    unexpected: 1100,7700.00,4915.00,2785.00
    unexpected: 2000,5.00,240.00,-235.00
    unexpected: 2100,0.00,1336.00,-1336.00
    unexpected: 3200,0.00,420.00,-420.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7110.0, "expenses": 5526.15, "result": 1583.85, "balances": {"1000": 2549.25, "1020": 14983.6, "1100": 2785.0, "2000": -235.0, "2100": -1336.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'RCUR', '')
    unexpected: ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', '')
    unexpected: ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', '')
    unexpected: ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', '')
    unexpected: ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', '')
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 28, "youth": 27, "student": 9, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4485.0, "open_total": 2785.0, "open_previous_years": 220.0, "event_income": 845.0, "unassigned_receipts": 1336.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M2026.json: differs
SET ds155: NOT OK (0.699) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 86 of 96 expected rows found, 10 unexpected rows
    missing:    B1041,2026-02-17,M7282,R-43,2026,fee,120.00
    missing:    B1046,2026-06-12,M7480,R-43,2026,credit,60.00
    missing:    B1002,2026-07-11,M0387,R-41,2026,fee,120.00
    missing:    B1002,2026-07-11,M0519,R-41,2026,fee,120.00
    missing:    B1002,2026-07-11,M0519,R-41,2026,event,20.00
    missing:    B1035,2026-09-04,M6593,R-43,2026,fee,80.00
    missing:    B1029,2026-10-19,M5886,R-41,2026,fee,100.00
    missing:    B1029,2026-10-19,M5912,R-41,2026,fee,120.00
    unexpected: B1002,2026-07-11,M5886,R-41,2026,fee,100.00
    unexpected: B1002,2026-07-11,M5912,R-41,2026,fee,120.00
    unexpected: B1002,2026-07-11,M6257,R-41,2026,fee,40.00
    unexpected: B1004,2026-08-08,M0387,R-41,2026,fee,120.00
    unexpected: B1004,2026-08-08,M0519,R-41,2026,fee,120.00
    unexpected: B1004,2026-08-08,M0519,R-41,2026,event,20.00
    unexpected: B1029,2026-10-19,M0519,R-41,2026,event,15.00
    unexpected: B1029,2026-10-19,M0519,R-41,2026,event,20.00
  unmatched.csv: 19 of 20 expected rows found, 4 unexpected rows
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1041,2026-02-17,120.00,Mia Sommer,Beitrag Mia Sommer,no_match
    unexpected: B1046,2026-06-12,60.00,Tina Kälin,Kaelin Tina Jahresbeitrag,no_match
    unexpected: B1035,2026-09-04,80.00,Laura Bühler,Beitrag Laura Bühler,no_match
    unexpected: B1060,2026-11-07,40.00,Jonas Suter,Suter Jonas Jahresbeitrag,no_match
  credits.csv: 8 of 9 expected rows found, 1 unexpected rows
    missing:    M7480,60.00
    unexpected: M0387,205.00
  owed.csv: 28 of 32 expected rows found, 4 unexpected rows
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M7282,45.00
    missing:    M9768,35.00
    unexpected: M6593,80.00
    unexpected: M7282,165.00
    unexpected: M9053,40.00
    unexpected: M9768,55.00
  open_items.csv: 41 of 43 expected rows found, 4 unexpected rows
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    unexpected: M6593,2026,fee,2026-01-01,80.00,80.00
    unexpected: M7282,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9053,2026,fee,2026-12-11,40.00,40.00
    unexpected: M9768,2026,reminder_fee,2026-11-08,20.00,20.00
  reminders.csv: 19 of 20 expected rows found, 9 unexpected rows
    missing:    M0841,2026,1,20.00,0.00
    unexpected: M1019,2026,1,60.00,0.00
    unexpected: M2335,2026,1,25.00,0.00
    unexpected: M5068,2026,1,35.00,0.00
    unexpected: M6593,2026,1,80.00,0.00
    unexpected: M7282,2026,1,165.00,0.00
    unexpected: M7877,2026,1,35.00,0.00
    unexpected: M8843,2026,1,20.00,0.00
    unexpected: M9768,2026,3,35.00,20.00
  letters/M0841.txt: missing
  letters: unexpected files ['M1019.txt', 'M2335.txt', 'M5068.txt', 'M6593.txt', 'M7282.txt', 'M7877.txt', 'M8843.txt', 'M9768.txt']
  journal.csv: 83 of 223 expected rows found, 137 unexpected rows
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    85,2026-01-01,2000,1100,30.00,Credit used M9637
    missing:    86,2026-01-03,1020,1100,120.00,Payment B1048
    missing:    87,2026-01-04,1020,2100,50.00,Unassigned B1045
    missing:    88,2026-01-05,1020,2100,40.00,Unassigned B1032
    missing:    89,2026-01-07,1020,2100,60.00,Unassigned B1012
    missing:    90,2026-01-16,4100,1020,61.87,Receipt R003 Trainer
    missing:    91,2026-01-19,1020,1100,60.00,Payment B1017
    unexpected: 84,2026-01-01,2000,1100,80.00,Credit used M2930
    unexpected: 85,2026-01-01,2000,1100,35.00,Credit used M2930
    unexpected: 86,2026-01-01,2000,1100,30.00,Credit used M9637
    unexpected: 87,2026-01-03,1020,1100,120.00,Payment B1048
    unexpected: 88,2026-01-04,1020,2100,50.00,Unassigned B1045
    unexpected: 89,2026-01-05,1020,2100,40.00,Unassigned B1032
    unexpected: 90,2026-01-07,1020,2100,60.00,Unassigned B1012
    unexpected: 91,2026-01-16,4100,1020,61.87,Receipt R003 Trainer
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1100,8120.00,5835.00,2285.00
    unexpected: 2000,145.00,830.00,-685.00
    unexpected: 2100,0.00,1426.00,-1426.00
    unexpected: 3100,0.00,50.00,-50.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7710.0, "expenses": 5746.0, "result": 1964.0, "balances": {"1000": 3503.87, "1020": 14644.13, "1100": 2285.0, "2000": -685.0, "2100": -1426.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '300.00')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('Tx', 'FRST', 'M3823-2026', '120.00', 'MD0006', '2023-09-10', 'Anna Meier', '')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0006,M3823,FRST,120.00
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 28, "youth": 36, "student": 6, "pensioner": 18, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5235.0, "open_total": 2285.0, "open_previous_years": 40.0, "event_income": 1010.0, "unassigned_receipts": 1426.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.747) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, privacy_log.csv, privacy
  allocations.csv: 83 of 86 expected rows found, 6 unexpected rows
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1025,2026-06-12,M3001,R-41,2026,fee,40.00
    missing:    B1025,2026-06-12,M3096,R-41,2026,fee,120.00
    unexpected: B1036,2026-03-16,M3001,R-41,2026,fee,40.00
    unexpected: B1036,2026-03-16,M3096,R-41,2026,fee,40.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-43,2026,event,12.50
    unexpected: B1025,2026-06-12,M3096,R-41,2026,fee,80.00
    unexpected: B1025,2026-06-12,M3001,R-41,2026,credit,80.00
  unmatched.csv: 15 of 16 expected rows found, 0 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
  credits.csv: 5 of 5 expected rows found, 1 unexpected rows
    unexpected: M3001,80.00
  owed.csv: 31 of 33 expected rows found, 2 unexpected rows
    missing:    M0200,92.50
    missing:    M5227,20.00
    unexpected: M0200,12.50
    unexpected: M5227,100.00
  open_items.csv: 42 of 44 expected rows found, 2 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    unexpected: M0200,2026,event,2026-04-04,25.00,12.50
    unexpected: M5227,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 26 of 27 expected rows found, 6 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    unexpected: M0075,2026,1,55.00,0.00
    unexpected: M0200,2026,1,12.50,0.00
    unexpected: M2332,2026,1,35.00,0.00
    unexpected: M5227,2026,1,100.00,0.00
    unexpected: M6475,2026,1,35.00,0.00
    unexpected: M8078,2026,1,35.00,0.00
  letters/M0200.txt: differs
    line 10: expected '  2026 fee 67.50', got '  2026 event 12.50'
  letters: unexpected files ['M0075.txt', 'M2332.txt', 'M5227.txt', 'M6475.txt', 'M8078.txt']
  journal.csv: 89 of 202 expected rows found, 107 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    94,2026-01-01,1000,3200,30.00,Event E03 guest G0021
    missing:    95,2026-01-01,1000,3200,30.00,Event E03 guest G0025
    missing:    96,2026-01-01,1000,3200,30.00,Event E03 guest G0030
    missing:    97,2026-01-01,1000,3200,30.00,Event E03 guest G0038
    unexpected: 86,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 87,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 88,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 89,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 94,2026-01-13,1020,2100,50.00,Unassigned B1038
    unexpected: 95,2026-01-15,1020,1100,120.00,Payment B1011
    unexpected: 96,2026-01-17,1020,2000,40.00,Credit B1012
    unexpected: 97,2026-01-17,1020,1100,100.00,Payment B1015
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 2000,52.50,602.50,-550.00
    unexpected: 2100,0.00,908.00,-908.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7020.0, "expenses": 5560.21, "result": 1459.79, "balances": {"1000": 3314.19, "1020": 10624.6, "1100": 2337.5, "2000": -550.0, "2100": -908.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    unexpected: ('PmtInf', 'FRST', '')
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 34, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4740.0, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 908.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.7114

```
