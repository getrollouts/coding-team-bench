# Check (solo session 5)

Acceptance: 0 of 3 data sets exact, mean 0.7400

```
SET ds144: NOT OK (0.808) wrong outputs: allocations.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 82 of 82 expected rows found, 0 unexpected rows, order differs
  letters/M6501.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M7263.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M9561.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  journal.csv: 86 of 200 expected rows found, 135 unexpected rows
    missing:    79,2026-01-07,1020,1100,80.00,Payment B1050
    missing:    80,2026-01-13,1020,1100,80.00,Payment B1044
    missing:    81,2026-01-18,1020,2100,80.00,Unassigned B1058
    missing:    82,2026-01-21,1100,3200,20.00,Event E01 M0038
    missing:    84,2026-01-21,1000,3200,30.00,Event E01 guest G0002
    missing:    91,2026-02-14,1100,3200,35.00,Event E02 M6712
    missing:    92,2026-02-14,1100,3200,35.00,Event E02 M6874
    missing:    93,2026-02-14,1100,3200,35.00,Event E02 M7118
    unexpected: 80,2026-01-07,1020,1100,80.00,Payment B1050
    unexpected: 81,2026-01-13,1020,1100,80.00,Payment B1044
    unexpected: 82,2026-01-18,1020,2100,80.00,Unassigned B1058
    unexpected: 84,2026-01-21,1100,3200,20.00,Event E01 M0038
    unexpected: 91,2026-02-14,1100,3200,35.00,Event E02 M7118
    unexpected: 92,2026-02-14,1100,3200,35.00,Event E02 M9629
    unexpected: 93,2026-02-14,1100,3200,35.00,Event E02 M6874
    unexpected: 94,2026-02-14,1100,3200,35.00,Event E02 M6712
  trial_balance.csv: 11 of 13 expected rows found, 2 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1000,3719.00,1169.75,2549.25
    unexpected: 3200,0.00,455.00,-455.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7145.0, "expenses": 5526.15, "result": 1618.85, "balances": {"1000": "2549.25", "1020": "15043.60", "1100": "2400.00", "2000": "-95.00", "2100": "-1116.00"}}
  event_participants.csv: 55 of 55 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 28, "youth": 26, "student": 8, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 455.0, "unassigned_receipts": 1116.0}
  privacy/M2026.json: differs
SET ds155: NOT OK (0.662) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 94 of 96 expected rows found, 11 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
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
  credits.csv: 7 of 9 expected rows found, 2 unexpected rows
    missing:    M2922,80.00
    missing:    M2930,85.00
    unexpected: M2922,45.00
    unexpected: M2930,120.00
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
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  journal.csv: 94 of 223 expected rows found, 158 unexpected rows
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    85,2026-01-01,2000,1100,30.00,Credit used M9637
    missing:    89,2026-01-07,1020,2100,60.00,Unassigned B1012
    missing:    96,2026-02-06,1020,2100,60.00,Unassigned B1013
    missing:    98,2026-02-13,1020,1100,50.00,Payment B1066
    missing:    99,2026-02-13,1020,2000,10.00,Credit B1066
    missing:    100,2026-02-17,1020,1100,120.00,Payment B1041
    missing:    101,2026-02-20,1020,1100,80.00,Payment B1069
    unexpected: 84,2026-01-01,2000,1100,30.00,Credit used M9637
    unexpected: 85,2026-01-01,2000,1100,80.00,Credit used M2930
    unexpected: 89,2026-01-07,1020,1100,60.00,Payment B1012
    unexpected: 96,2026-02-06,1020,1100,60.00,Payment B1013
    unexpected: 98,2026-02-13,1020,1100,30.00,Payment B1066
    unexpected: 99,2026-02-13,1020,1100,20.00,Payment B1066
    unexpected: 100,2026-02-13,1020,2000,10.00,Credit B1066
    unexpected: 101,2026-02-17,1020,1100,120.00,Payment B1041
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1100,8090.00,6520.00,1570.00
    unexpected: 2000,110.00,650.00,-540.00
    unexpected: 2100,0.00,886.00,-886.00
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7680.0, "expenses": 5746.0, "result": 1934.0, "balances": {"1000": "3503.87", "1020": "14644.13", "1100": "1570.00", "2000": "-540.00", "2100": "-886.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '215.00')
    unexpected: ('Tx', 'RCUR', 'M0519-2026', '35.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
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
    unexpected: E04,G0051,M8842,,cancelled,0.00
    unexpected: E04,G0053,M8843,,cancelled,0.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 36, "student": 5, "pensioner": 17, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5910.0, "open_total": 1570.0, "open_previous_years": 40.0, "event_income": 640.0, "unassigned_receipts": 886.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.751) wrong outputs: fees.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 86 of 86 expected rows found, 4 unexpected rows
    unexpected: B1060,2026-04-21,M9772,R-43,2026,fee,60.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-43,2026,event,12.50
    unexpected: ,2026-12-04,M0200,R-47,2026,event,12.50
  unmatched.csv: 14 of 16 expected rows found, 0 unexpected rows
    missing:    B1060,2026-04-21,60.00,Postfinance,Mitgliedschaft Werner Egli,no_match
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
  owed.csv: 31 of 33 expected rows found, 1 unexpected rows
    missing:    M0200,92.50
    missing:    M9772,70.00
    unexpected: M1116,60.00
  open_items.csv: 40 of 44 expected rows found, 1 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M9772,2026,fee,2026-01-01,60.00,60.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
  reminders.csv: 25 of 27 expected rows found, 0 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    missing:    M9772,2026,2,60.00,10.00
  letters/M0200.txt: missing
  letters/M4002.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M5789.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M9772.txt: missing
  letters/M9902.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  journal.csv: 86 of 202 expected rows found, 138 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    90,2026-01-01,1100,3200,35.00,Event E03 M6549
    missing:    91,2026-01-01,1100,3200,35.00,Event E03 M8078
    missing:    92,2026-01-01,2000,1100,12.50,Credit used M0200
    missing:    94,2026-01-01,1000,3200,30.00,Event E03 guest G0021
    unexpected: 86,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 87,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 88,2026-01-01,1100,3200,35.00,Event E03 M8078
    unexpected: 89,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 90,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 91,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 92,2026-01-01,2000,1100,25.00,Credit used M0200
    unexpected: 94,2026-01-13,1020,2100,50.00,Unassigned B1038
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1100,7450.00,5215.00,2235.00
    unexpected: 2000,65.00,522.50,-457.50
    unexpected: 2100,0.00,848.00,-848.00
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3100,0.00,40.00,-40.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7070.0, "expenses": 5560.21, "result": 1509.79, "balances": {"1000": "3314.19", "1020": "10624.60", "1100": "2235.00", "2000": "-457.50", "2100": "-848.00"}}
  event_participants.csv: 42 of 42 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 34, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4880.0, "open_total": 2235.0, "open_previous_years": 205.0, "event_income": 380.0, "unassigned_receipts": 848.0}
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.7400

```
