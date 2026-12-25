# Check (solo session 8)

Acceptance: 0 of 3 data sets exact, mean 0.7019

```
SET ds144: NOT OK (0.787) wrong outputs: journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  journal.csv: 93 of 200 expected rows found, 220 unexpected rows
    missing:    82,2026-01-21,1100,3200,20.00,Event E01 M0038
    missing:    83,2026-01-21,1100,3200,20.00,Event E01 M2477
    missing:    91,2026-02-14,1100,3200,35.00,Event E02 M6712
    missing:    92,2026-02-14,1100,3200,35.00,Event E02 M6874
    missing:    93,2026-02-14,1100,3200,35.00,Event E02 M7118
    missing:    94,2026-02-14,1100,3200,35.00,Event E02 M9629
    missing:    100,2026-02-28,1020,1100,210.00,Payment B1001
    missing:    101,2026-03-03,1100,3000,60.00,Fee 2026 M3153
    unexpected: 82,2026-01-21,1100,3200,20.00,Event E01 M2477
    unexpected: 83,2026-01-21,1100,3200,20.00,Event E01 M0038
    unexpected: 91,2026-02-14,1100,3200,35.00,Event E02 M7118
    unexpected: 92,2026-02-14,1100,3200,35.00,Event E02 M9629
    unexpected: 93,2026-02-14,1100,3200,35.00,Event E02 M6874
    unexpected: 94,2026-02-14,1100,3200,35.00,Event E02 M6712
    unexpected: 100,2026-02-28,1020,1100,80.00,Payment B1001
    unexpected: 101,2026-02-28,1020,1100,20.00,Payment B1001
  trial_balance.csv: 10 of 13 expected rows found, 3 unexpected rows
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    unexpected: 1020,19400.00,9776.40,9623.60
    unexpected: 1100,13065.00,5335.00,7730.00
    unexpected: 2000,95.00,100.00,-5.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 9623.6, "1100": 7730.0, "2000": -5.0, "2100": -1116.0}}
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2023-09-09', 'Laura Wenger', '')
    unexpected: ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2023-09-09', 'Andrea Keller', '')
    unexpected: ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', '')
    unexpected: ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2023-09-09', 'Clara Schneider', 'CH7112840819550603073')
    unexpected: ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2023-09-09', 'Martina Bösch', '')
  collections.csv: 5 of 5 expected rows found, 0 unexpected rows, order differs
  event_participants.csv: 55 of 55 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 27, "youth": 27, "student": 8, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 0, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
  privacy/M2026.json: differs
SET ds155: NOT OK (0.655) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 96 of 96 expected rows found, 9 unexpected rows
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1016,2026-05-17,M3823,R-43,2026,fee,120.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,fee,80.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,event,25.00
    unexpected: B1004,2026-08-08,M1070,R-41,2026,fee,100.00
    unexpected: B1004,2026-08-08,M1070,R-41,2026,event,20.00
    unexpected: B1004,2026-08-08,M1161,R-41,2026,fee,20.00
  unmatched.csv: 16 of 20 expected rows found, 0 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1016,2026-05-17,120.00,Postfinance,Beitrag Anna Mieer,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
  owed.csv: 25 of 32 expected rows found, 2 unexpected rows
    missing:    M0519,15.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M1321,80.00
    missing:    M3564,120.00
    missing:    M3823,120.00
    unexpected: M0519,35.00
    unexpected: M1321,65.00
  open_items.csv: 34 of 43 expected rows found, 2 unexpected rows
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,event,2026-03-13,20.00,20.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    missing:    M1321,2026,fee,2026-01-01,60.00,60.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M1321,2026,fee,2026-01-01,60.00,45.00
  reminders.csv: 14 of 20 expected rows found, 1 unexpected rows
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M3564,2026,1,120.00,0.00
    missing:    M3823,2026,1,120.00,0.00
    unexpected: M1321,2026,1,65.00,0.00
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 45.00'
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  journal.csv: 83 of 223 expected rows found, 278 unexpected rows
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
    unexpected: 90,2026-01-07,1020,1100,60.00,Payment B1012
    unexpected: 91,2026-01-16,4100,1020,61.87,Receipt R003 Trainer
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1020,18551.00,10736.87,7814.13
    unexpected: 1100,14465.00,6520.00,7945.00
    unexpected: 2000,600.00,685.00,-85.00
    unexpected: 2100,0.00,886.00,-886.00
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3200,0.00,910.00,-910.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7950.0, "expenses": 5746.0, "result": 2204.0, "balances": {"1000": 3773.87, "1020": 7814.13, "1100": 7945.0, "2000": -85.0, "2100": -886.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '180.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2023-04-09', 'David Bühler', 'CH7931028822818815072')
    unexpected: ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2023-04-09', 'Elena Frei', 'CH5895219598157129595')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
  event_participants.csv: 49 of 54 expected rows found, 5 unexpected rows
    missing:    E04,G0049,,Olivia Schneider,place,0.00
    missing:    E04,G0051,M8842,,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    missing:    E04,G0050,M0519,,waitlist,0.00
    missing:    E04,G0054,,Peter Bösch,waitlist,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0051,M8842,,waitlist,0.00
    unexpected: E04,G0053,M8843,,waitlist,0.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 25, "youth": 36, "student": 7, "pensioner": 18, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 0, "fees_billed": 7020.0, "fees_collected": 5910.0, "open_total": 1570.0, "open_previous_years": 40.0, "event_income": 910.0, "unassigned_receipts": 886.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.664) wrong outputs: fees.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 86 of 86 expected rows found, 3 unexpected rows
    unexpected: B1060,2026-04-21,M9772,R-43,2026,fee,60.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-43,2026,event,12.50
  unmatched.csv: 14 of 16 expected rows found, 0 unexpected rows
    missing:    B1060,2026-04-21,60.00,Postfinance,Mitgliedschaft Werner Egli,no_match
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
  owed.csv: 31 of 33 expected rows found, 2 unexpected rows
    missing:    M0200,92.50
    missing:    M9772,70.00
    unexpected: M0200,12.50
    unexpected: M1116,60.00
  open_items.csv: 40 of 44 expected rows found, 2 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M9772,2026,fee,2026-01-01,60.00,60.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M0200,2026,event,2026-04-04,25.00,12.50
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
  reminders.csv: 25 of 27 expected rows found, 0 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    missing:    M9772,2026,2,60.00,10.00
  letters/M0200.txt: missing
  letters/M9772.txt: missing
  journal.csv: 93 of 202 expected rows found, 225 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    90,2026-01-01,1100,3200,35.00,Event E03 M6549
    missing:    91,2026-01-01,1100,3200,35.00,Event E03 M8078
    missing:    100,2026-01-17,1020,1100,100.00,Payment B1015
    missing:    101,2026-01-17,1020,1100,120.00,Payment B1031
    unexpected: 86,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 87,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 88,2026-01-01,1100,3200,35.00,Event E03 M8078
    unexpected: 89,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 90,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 91,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 100,2026-01-17,1020,1100,20.00,Payment B1015
    unexpected: 101,2026-01-17,1020,1100,80.00,Payment B1015
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    unexpected: 1020,13991.00,8826.40,5164.60
    unexpected: 1100,12600.00,5202.50,7397.50
    unexpected: 2000,362.50,522.50,-160.00
    unexpected: 2100,0.00,848.00,-848.00
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3100,0.00,40.00,-40.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7330.0, "expenses": 5560.21, "result": 1769.79, "balances": {"1000": 3574.19, "1020": 5164.6, "1100": 7397.5, "2000": -160.0, "2100": -848.0}}
  pain008.xml: missing
  collections.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
  event_participants.csv: 42 of 42 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 7, "left_in_year": 0, "fees_billed": 6650.0, "fees_collected": 4880.0, "open_total": 2247.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 848.0}
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.7019

```
