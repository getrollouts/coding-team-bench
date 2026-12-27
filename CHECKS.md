# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.7959

```
SET ds144: NOT OK (0.859) wrong outputs: audit.csv, allocations.csv, journal.csv, pain008.xml, event_participants.csv, report.json, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 82 of 82 expected rows found, 0 unexpected rows, order differs
  journal.csv: 183 of 200 expected rows found, 17 unexpected rows
    missing:    95,2026-02-14,1020,2100,60.00,Unassigned B1051
    missing:    96,2026-02-14,1000,3200,40.00,Event E02 guest G0018
    missing:    97,2026-02-14,1000,3200,40.00,Event E02 guest G0019
    missing:    139,2026-06-11,1020,2100,40.00,Unassigned B1039
    missing:    140,2026-06-11,1000,3200,40.00,Event E03 guest G0025
    missing:    141,2026-06-11,1000,3200,40.00,Event E03 guest G0030
    missing:    142,2026-06-11,1000,3200,40.00,Event E03 guest G0037
    missing:    143,2026-06-11,1000,3200,40.00,Event E03 guest G0039
    unexpected: 95,2026-02-14,1000,3200,40.00,Event E02 guest G0018
    unexpected: 96,2026-02-14,1000,3200,40.00,Event E02 guest G0019
    unexpected: 97,2026-02-14,1020,2100,60.00,Unassigned B1051
    unexpected: 139,2026-06-11,1000,3200,40.00,Event E03 guest G0025
    unexpected: 140,2026-06-11,1000,3200,40.00,Event E03 guest G0030
    unexpected: 141,2026-06-11,1000,3200,40.00,Event E03 guest G0037
    unexpected: 142,2026-06-11,1000,3200,40.00,Event E03 guest G0039
    unexpected: 143,2026-06-11,1020,2100,40.00,Unassigned B1039
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', '', '2027-01-15')
  event_participants.csv: 55 of 55 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
  privacy/M2026.json: differs
SET ds155: NOT OK (0.720) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 95 of 96 expected rows found, 7 unexpected rows
    missing:    B1074,2026-04-03,M8842,R-45,2026,credit,60.00
    unexpected: B1074,2026-04-03,M7480,R-45,2026,credit,60.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,fee,80.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,event,25.00
    unexpected: B1004,2026-08-08,M1070,R-41,2026,fee,100.00
    unexpected: B1004,2026-08-08,M1070,R-41,2026,event,20.00
    unexpected: B1004,2026-08-08,M1161,R-41,2026,fee,20.00
    unexpected: B1004,2026-08-08,M1321,R-41,2026,fee,15.00
  unmatched.csv: 19 of 20 expected rows found, 0 unexpected rows
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
  credits.csv: 7 of 9 expected rows found, 1 unexpected rows
    missing:    M7480,60.00
    missing:    M8842,60.00
    unexpected: M7480,120.00
  owed.csv: 27 of 32 expected rows found, 2 unexpected rows
    missing:    M0519,15.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M1321,80.00
    unexpected: M0519,35.00
    unexpected: M1321,65.00
  open_items.csv: 36 of 43 expected rows found, 2 unexpected rows
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,event,2026-03-13,20.00,20.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    missing:    M1321,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M1321,2026,fee,2026-01-01,60.00,45.00
  reminders.csv: 16 of 20 expected rows found, 1 unexpected rows
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    unexpected: M1321,2026,1,65.00,0.00
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 45.00'
  journal.csv: 212 of 223 expected rows found, 13 unexpected rows
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    185,2026-08-08,1020,2100,260.00,Unassigned B1004
    missing:    215,2026-11-08,1100,3100,10.00,Reminder fee M1070
    missing:    216,2026-11-08,1100,3100,10.00,Reminder fee M8302
    missing:    217,2026-11-08,1100,3100,10.00,Reminder fee M9673
    missing:    218,2026-11-08,1020,1100,80.00,Payment B1056
    missing:    219,2026-11-08,1020,2100,30.00,Unassigned B1037
    missing:    220,2026-11-08,1020,2100,20.00,Unassigned B1068
    unexpected: 84,2026-01-01,2000,1100,200.00,Credit used M2930
    unexpected: 185,2026-08-08,1020,1100,260.00,Payment B1004
    unexpected: 215,2026-11-08,1020,1100,80.00,Payment B1056
    unexpected: 216,2026-11-08,1020,2100,30.00,Unassigned B1037
    unexpected: 217,2026-11-08,1020,2100,20.00,Unassigned B1068
    unexpected: 218,2026-11-08,1100,3100,10.00,Reminder fee M8302
    unexpected: 219,2026-11-08,1100,3100,10.00,Reminder fee M9673
    unexpected: 220,2026-12-11,1100,3000,40.00,Fee 2026 M9053
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5713.00,1839.13,3873.87
    unexpected: 1100,8090.00,6365.00,1725.00
    unexpected: 2000,230.00,685.00,-455.00
    unexpected: 2100,0.00,1126.00,-1126.00
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3200,0.00,1010.00,-1010.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8050.0, "expenses": 5746.0, "result": 2304.0, "balances": {"1000": 3873.87, "1020": 14644.13, "1100": 1725.0, "2000": -455.0, "2100": -1126.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '215.00')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,35.00
  event_participants.csv: 49 of 54 expected rows found, 5 unexpected rows
    missing:    E04,G0049,,Olivia Schneider,place,0.00
    missing:    E04,G0051,M8842,,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    missing:    E04,G0050,M0519,,waitlist,0.00
    missing:    E04,G0054,,Peter Bösch,waitlist,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0051,M8842,,cancelled,0.00
    unexpected: E04,G0053,M8843,,cancelled,0.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 0, "open_total": 1810.0, "open_previous_years": 40.0, "event_income": 1010.0, "unassigned_receipts": 1126.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.809) wrong outputs: audit.csv, fees.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json
  audit.csv: 13 of 13 expected rows found, 0 unexpected rows, order differs
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 86 of 86 expected rows found, 2 unexpected rows
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-43,2026,event,12.50
  unmatched.csv: 15 of 16 expected rows found, 0 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
  owed.csv: 32 of 33 expected rows found, 2 unexpected rows
    missing:    M0200,92.50
    unexpected: M0200,12.50
    unexpected: M1116,60.00
  open_items.csv: 42 of 44 expected rows found, 2 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    unexpected: M0200,2026,event,2026-04-04,25.00,12.50
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
  reminders.csv: 26 of 27 expected rows found, 0 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
  letters/M0200.txt: missing
  journal.csv: 124 of 202 expected rows found, 79 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    90,2026-01-01,1100,3200,35.00,Event E03 M6549
    missing:    91,2026-01-01,1100,3200,35.00,Event E03 M8078
    missing:    92,2026-01-01,2000,1100,12.50,Credit used M0200
    missing:    93,2026-01-01,2000,1100,40.00,Credit used M1740
    unexpected: 86,2026-01-01,2000,1100,12.50,Credit used M0200
    unexpected: 87,2026-01-01,2000,1100,200.00,Credit used M1740
    unexpected: 88,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 89,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 90,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 91,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 92,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 93,2026-01-01,1100,3200,35.00,Event E03 M8078
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    unexpected: 1100,7460.00,5302.50,2157.50
    unexpected: 2000,212.50,522.50,-310.00
    unexpected: 2100,0.00,908.00,-908.00
    unexpected: 3000,0.00,6650.00,-6650.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7340.0, "expenses": 5560.21, "result": 1779.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2157.5, "2000": -310.0, "2100": -908.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('PmtInf', '', '2027-01-15')
  event_participants.csv: 42 of 42 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 0, "open_total": 2317.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 908.0}
ACCEPTANCE exact=0 of=3 mean=0.7959

```
