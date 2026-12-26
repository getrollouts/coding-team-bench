# Check (solo session 5)

Acceptance: 0 of 3 data sets exact, mean 0.7222

```
SET ds144: NOT OK (0.709) wrong outputs: audit.csv, allocations.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  audit.csv: 12 of 12 expected rows found, 1 unexpected rows
    unexpected: 2026-11-12,P004,M7116,*,,deleted
  allocations.csv: 81 of 82 expected rows found, 2 unexpected rows
    missing:    B1005,2026-08-04,M1393,R-41,2026,fee,20.00
    unexpected: B1005,2026-08-04,M1336,R-41,2026,reminder_fee,10.00
    unexpected: B1005,2026-08-04,M1393,R-41,2026,fee,10.00
  owed.csv: 34 of 34 expected rows found, 2 unexpected rows
    unexpected: M1393,10.00
    unexpected: M7665,20.00
  open_items.csv: 43 of 43 expected rows found, 3 unexpected rows
    unexpected: M1393,2026,fee,2026-01-01,20.00,10.00
    unexpected: M2199,2026,credit,2026-01-01,5.00,5.00
    unexpected: M7665,2026,reminder_fee,2026-11-17,20.00,20.00
  reminders.csv: 21 of 21 expected rows found, 6 unexpected rows
    unexpected: M1115,2026,1,120.00,0.00
    unexpected: M1393,2026,1,10.00,0.00
    unexpected: M3893,2026,1,40.00,0.00
    unexpected: M9006,2026,1,80.00,0.00
    unexpected: M9045,2026,1,80.00,0.00
    unexpected: M9849,2026,1,40.00,0.00
  letters/M6501.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M7263.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M9561.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M1115.txt', 'M1393.txt', 'M3893.txt', 'M9006.txt', 'M9045.txt', 'M9849.txt']
  journal.csv: 9 of 200 expected rows found, 176 unexpected rows
    missing:    10,2026-01-01,1100,3000,20.00,Fee 2026 M0752
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M1115
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1265
    missing:    13,2026-01-01,1100,3000,120.00,Fee 2026 M1336
    missing:    14,2026-01-01,1100,3000,20.00,Fee 2026 M1393
    missing:    15,2026-01-01,1100,3000,80.00,Fee 2026 M1409
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1637
    missing:    17,2026-01-01,1100,3000,60.00,Fee 2026 M1657
    unexpected: 10,2026-01-01,1100,3000,120.00,Fee 2026 M0728
    unexpected: 11,2026-01-01,1100,3000,20.00,Fee 2026 M0752
    unexpected: 12,2026-01-01,1100,3000,80.00,Fee 2026 M0988
    unexpected: 13,2026-01-01,1100,3000,120.00,Fee 2026 M1115
    unexpected: 14,2026-01-01,1100,3000,120.00,Fee 2026 M1265
    unexpected: 15,2026-01-01,1100,3000,120.00,Fee 2026 M1336
    unexpected: 16,2026-01-01,1100,3000,20.00,Fee 2026 M1393
    unexpected: 17,2026-01-01,1100,3000,80.00,Fee 2026 M1409
  trial_balance.csv: 9 of 13 expected rows found, 3 unexpected rows
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3100,0.00,40.00,-40.00
    unexpected: 1020,18284.00,4356.40,13927.60
    unexpected: 1100,7765.00,5335.00,2430.00
    unexpected: 3100,0.00,70.00,-70.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7565.0, "expenses": 5526.15, "result": 2038.85, "balances": {"1000": 2939.25, "1020": 13927.6, "1100": 2430.0, "2000": -95.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '360.00')
    missing:    ('GrpHdr', 'NbOfTxs', '5')
    unexpected: ('GrpHdr', 'CtrlSum', '380.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '6')
    unexpected: ('Tx', 'FRST', 'M7665-2026', '20.00', 'MD0008', '2026-02-18', 'Zoe Weber', 'CH4168688019616824608')
  collections.csv: 5 of 5 expected rows found, 1 unexpected rows
    unexpected: MD0008,M7665,FRST,20.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4800.0, "open_total": 2270.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-11-12,M7116,delete,deleted
    unexpected: P004,2026-11-12,M7116,delete,done
  privacy/M2026.json: differs
SET ds155: NOT OK (0.689) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 94 of 96 expected rows found, 2 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
    unexpected: B1010,2026-08-26,M2930,R-41,2026,event,35.00
    unexpected: B1010,2026-08-26,M3310,R-41,2026,credit,45.00
  credits.csv: 7 of 9 expected rows found, 2 unexpected rows
    missing:    M2922,80.00
    missing:    M2930,85.00
    unexpected: M2930,120.00
    unexpected: M3310,45.00
  owed.csv: 30 of 32 expected rows found, 2 unexpected rows
    missing:    M0519,15.00
    missing:    M9768,35.00
    unexpected: M0519,35.00
    unexpected: M9768,55.00
  open_items.csv: 42 of 43 expected rows found, 4 unexpected rows
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M0841,2026,fee,2025-09-14,20.00,20.00
    unexpected: M2930,2026,credit,2026-01-01,120.00,120.00
    unexpected: M9768,2026,reminder_fee,2026-11-08,20.00,20.00
  reminders.csv: 19 of 20 expected rows found, 3 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    unexpected: M0363,2026,1,20.00,0.00
    unexpected: M6524,2026,1,60.00,0.00
    unexpected: M6823,2026,1,120.00,0.00
  letters/M0363.txt: differs
    line 13: expected 'Total: 60.00', got 'Total: 20.00'
  letters/M1070.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M6524.txt', 'M6823.txt']
  journal.csv: 12 of 223 expected rows found, 197 unexpected rows
    missing:    12,2026-01-01,1100,3000,100.00,Fee 2026 M1070
    missing:    13,2026-01-01,1100,3000,20.00,Fee 2026 M1161
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1321
    missing:    15,2026-01-01,1100,3000,80.00,Fee 2026 M1472
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1600
    missing:    17,2026-01-01,1100,3000,60.00,Fee 2026 M1733
    missing:    18,2026-01-01,1100,3000,120.00,Fee 2026 M1845
    missing:    19,2026-01-01,1100,3000,80.00,Fee 2026 M1856
    unexpected: 12,2026-01-01,1100,3000,80.00,Fee 2026 M1054
    unexpected: 13,2026-01-01,1100,3000,100.00,Fee 2026 M1070
    unexpected: 14,2026-01-01,1100,3000,20.00,Fee 2026 M1161
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1321
    unexpected: 16,2026-01-01,1100,3000,80.00,Fee 2026 M1472
    unexpected: 17,2026-01-01,1100,3000,120.00,Fee 2026 M1600
    unexpected: 18,2026-01-01,1100,3000,60.00,Fee 2026 M1733
    unexpected: 19,2026-01-01,1100,3000,120.00,Fee 2026 M1845
  trial_balance.csv: 7 of 13 expected rows found, 5 unexpected rows
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1020,17165.00,3906.87,13258.13
    unexpected: 1100,8400.00,6020.00,2380.00
    unexpected: 2000,110.00,650.00,-540.00
    unexpected: 3100,0.00,330.00,-330.00
    unexpected: 3200,0.00,910.00,-910.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8260.0, "expenses": 5746.0, "result": 2514.0, "balances": {"1000": 3773.87, "1020": 13258.13, "1100": 2380.0, "2000": -540.0, "2100": 0.0}}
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
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 0.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.768) wrong outputs: fees.csv, owed.csv, open_items.csv, letters, journal.csv, trial_balance.csv, closing.json, report.json, privacy_log.csv, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  owed.csv: 33 of 33 expected rows found, 3 unexpected rows
    unexpected: M0027,10.00
    unexpected: M1116,60.00
    unexpected: M9005,10.00
  open_items.csv: 44 of 44 expected rows found, 4 unexpected rows
    unexpected: M0027,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1740,2026,credit,2026-01-01,160.00,160.00
    unexpected: M9005,2026,reminder_fee,2026-12-04,10.00,10.00
  letters/M4002.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M5789.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M9772.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9902.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  journal.csv: 13 of 202 expected rows found, 177 unexpected rows
    missing:    13,2026-01-01,1100,3000,60.00,Fee 2026 M0807
    missing:    14,2026-01-01,1100,3000,120.00,Fee 2026 M1196
    missing:    15,2026-01-01,1100,3000,60.00,Fee 2026 M1326
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    missing:    17,2026-01-01,1100,3000,60.00,Fee 2026 M1824
    missing:    18,2026-01-01,1100,3000,80.00,Fee 2026 M1876
    missing:    19,2026-01-01,1100,3000,120.00,Fee 2026 M1966
    missing:    20,2026-01-01,1100,3000,80.00,Fee 2026 M2033
    unexpected: 13,2026-01-01,1100,3000,80.00,Fee 2026 M0614
    unexpected: 14,2026-01-01,1100,3000,60.00,Fee 2026 M0807
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1116
    unexpected: 16,2026-01-01,1100,3000,120.00,Fee 2026 M1196
    unexpected: 17,2026-01-01,1100,3000,60.00,Fee 2026 M1326
    unexpected: 18,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    unexpected: 19,2026-01-01,1100,3000,40.00,Fee 2026 M1740
    unexpected: 20,2026-01-01,1100,3000,60.00,Fee 2026 M1824
  trial_balance.csv: 8 of 13 expected rows found, 4 unexpected rows
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    unexpected: 1020,13003.00,3366.40,9636.60
    unexpected: 1100,7600.00,5062.50,2537.50
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3100,0.00,190.00,-190.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7480.0, "expenses": 5560.21, "result": 1919.79, "balances": {"1000": 3574.19, "1020": 9636.6, "1100": 2537.5, "2000": -470.0, "2100": 0.0}}
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4752.5, "open_total": 2212.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.7222

```
