# Check (solo session 11)

Acceptance: 0 of 3 data sets exact, mean 0.7561

```
SET ds244: NOT OK (0.697) wrong outputs: audit.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 84 of 93 expected rows found, 0 unexpected rows
    missing:    B1007,2026-05-10,M0635,R-41,2026,fee,80.00
    missing:    B1007,2026-05-10,M0635,R-41,2026,credit,60.00
    missing:    B1007,2026-05-10,M0703,R-41,2025,reminder_fee,10.00
    missing:    B1007,2026-05-10,M0703,R-41,2026,fee,120.00
    missing:    B1016,2026-06-12,M3066,R-41,2026,fee,40.00
    missing:    B1016,2026-06-12,M3155,R-41,2026,fee,120.00
    missing:    B1016,2026-06-12,M3359,R-41,2026,fee,60.00
    missing:    B1016,2026-06-12,M3359,R-41,2026,event,35.00
  unmatched.csv: 8 of 8 expected rows found, 2 unexpected rows
    unexpected: B1007,2026-05-10,270.00,Jürg Marti,Familie Marti Beitrag 2026,no_match
    unexpected: B1016,2026-06-12,260.00,Stefan Sommer,Familie Sommer Beitrag 2026,no_match
  credits.csv: 6 of 7 expected rows found, 0 unexpected rows
    missing:    M0635,60.00
  owed.csv: 32 of 33 expected rows found, 6 unexpected rows
    missing:    M3405,35.00
    unexpected: M0635,80.00
    unexpected: M0703,150.00
    unexpected: M3066,40.00
    unexpected: M3155,120.00
    unexpected: M3359,95.00
    unexpected: M3405,40.00
  open_items.csv: 38 of 44 expected rows found, 13 unexpected rows
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    missing:    M4524,2026,fee,2026-02-04,20.00,20.00
    missing:    M7037,2026,fee,2026-12-23,30.00,30.00
    missing:    M9419,2026,fee,2026-05-26,60.00,60.00
    unexpected: M0635,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0703,2025,reminder_fee,2025-01-01,10.00,10.00
    unexpected: M0703,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0703,2026,reminder_fee,2026-11-19,20.00,20.00
    unexpected: M3066,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3155,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3359,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3359,2026,event,2026-03-05,35.00,35.00
  reminders.csv: 17 of 18 expected rows found, 5 unexpected rows
    missing:    M3405,2026,1,35.00,0.00
    unexpected: M0635,2026,1,80.00,0.00
    unexpected: M0703,2026,3,130.00,20.00
    unexpected: M3066,2026,1,40.00,0.00
    unexpected: M3359,2026,1,95.00,0.00
    unexpected: M3405,2026,1,40.00,0.00
  letters/M3405.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 40.00'
  letters/M4229.txt: differs
    line 11: expected '  2026 event 35.00', got '  2026 event 70.00'
  letters: unexpected files ['M0635.txt', 'M0703.txt', 'M3066.txt', 'M3359.txt']
  journal.csv: 7 of 195 expected rows found, 271 unexpected rows
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0541
    missing:    9,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    missing:    10,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    missing:    13,2026-01-01,1100,3000,80.00,Fee 2026 M1228
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1262
    missing:    15,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    unexpected: 8,2026-01-01,1100,3000,60.00,Fee 2026 M0232
    unexpected: 9,2026-01-01,1100,3000,120.00,Fee 2026 M0541
    unexpected: 10,2026-01-01,1100,3000,40.00,Fee 2026 M0556
    unexpected: 11,2026-01-01,1100,3000,80.00,Fee 2026 M0635
    unexpected: 12,2026-01-01,1100,3000,120.00,Fee 2026 M0703
    unexpected: 13,2026-01-01,1100,3000,60.00,Fee 2026 M1043
    unexpected: 14,2026-01-01,1100,3000,120.00,Fee 2026 M1159
    unexpected: 15,2026-01-01,1100,3000,80.00,Fee 2026 M1228
  trial_balance.csv: 9 of 14 expected rows found, 5 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3100,0.00,20.00,-20.00
    unexpected: 1020,20469.00,9318.74,11150.26
    unexpected: 1100,12770.00,5305.00,7465.00
    unexpected: 2000,465.00,545.00,-80.00
    unexpected: 2100,0.00,1263.00,-1263.00
    unexpected: 3100,0.00,40.00,-40.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7788.0, "expenses": 6022.94, "result": 1765.06, "balances": {"1000": 2024.8, "1020": 11150.26, "1100": 7465.0, "2000": -80.0, "2100": -1263.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    unexpected: ('GrpHdr', 'CtrlSum', '190.00')
    unexpected: ('Tx', 'FRST', 'M3155-2026', '120.00', 'MD0002', '2025-07-17', 'Simon Sommer', 'CH1963749199633127176')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0010,M5563,FRST,35.00
    unexpected: MD0002,M3155,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 4885.0, "open_total": 2310.0, "open_previous_years": 20.0, "event_income": 1075.0, "unassigned_receipts": 1263.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.762) wrong outputs: audit.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, report.json, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 82 of 86 expected rows found, 0 unexpected rows
    missing:    B1004,2026-11-21,M0382,R-41,2024,fee,120.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,fee,120.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,event,20.00
    missing:    B1004,2026-11-21,M0646,R-41,2026,fee,120.00
  unmatched.csv: 14 of 14 expected rows found, 1 unexpected rows
    unexpected: B1004,2026-11-21,380.00,Olivia Baumgartner,Familie Baumgartner Beitrag 2026,no_match
  owed.csv: 29 of 29 expected rows found, 2 unexpected rows
    unexpected: M0382,260.00
    unexpected: M0646,120.00
  open_items.csv: 29 of 34 expected rows found, 8 unexpected rows
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M7147,2026,event,2026-08-19,35.00,35.00
    missing:    M7147,2026,event,2026-08-19,35.00,35.00
    missing:    M8455,2026,fee,2026-03-07,80.00,80.00
    unexpected: M0382,2024,fee,2024-01-01,120.00,120.00
    unexpected: M0382,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0382,2026,event,2026-08-26,20.00,20.00
    unexpected: M0646,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M7147,2026,event,2026-08-19,70.00,70.00
    unexpected: M8455,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 21 of 21 expected rows found, 2 unexpected rows
    unexpected: M0382,2026,1,260.00,0.00
    unexpected: M0646,2026,1,120.00,0.00
  letters: unexpected files ['M0382.txt', 'M0646.txt']
  journal.csv: 11 of 207 expected rows found, 279 unexpected rows
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1094
    missing:    13,2026-01-01,1100,3000,80.00,Fee 2026 M1260
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1379
    missing:    15,2026-01-01,1100,3000,120.00,Fee 2026 M1541
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1567
    missing:    17,2026-01-01,1100,3000,80.00,Fee 2026 M1842
    missing:    18,2026-01-01,1100,3000,80.00,Fee 2026 M1876
    missing:    19,2026-01-01,1100,3000,60.00,Fee 2026 M2605
    unexpected: 12,2026-01-01,1100,3000,60.00,Fee 2026 M1051
    unexpected: 13,2026-01-01,1100,3000,120.00,Fee 2026 M1094
    unexpected: 14,2026-01-01,1100,3000,80.00,Fee 2026 M1260
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1379
    unexpected: 16,2026-01-01,1100,3000,120.00,Fee 2026 M1541
    unexpected: 17,2026-01-01,1100,3000,120.00,Fee 2026 M1567
    unexpected: 18,2026-01-01,1100,3000,80.00,Fee 2026 M1842
    unexpected: 19,2026-01-01,1100,3000,80.00,Fee 2026 M1876
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    unexpected: 1020,16624.00,11280.13,5343.87
    unexpected: 1100,13240.00,5465.00,7775.00
    unexpected: 2000,345.00,665.00,-320.00
    unexpected: 2100,0.00,1690.00,-1690.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 5343.87, "1100": 7775.0, "2000": -320.0, "2100": -1690.0}}
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5035.0, "open_total": 2390.0, "open_previous_years": 140.0, "event_income": 815.0, "unassigned_receipts": 1690.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.809) wrong outputs: audit.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, report.json
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 90 of 92 expected rows found, 0 unexpected rows
    missing:    B1027,2026-08-26,M2525,R-41,2026,fee,80.00
    missing:    B1027,2026-08-26,M2643,R-41,2026,fee,80.00
  unmatched.csv: 18 of 18 expected rows found, 1 unexpected rows
    unexpected: B1027,2026-08-26,160.00,Yannick Fischer,Familie Fischer Beitrag 2026,no_match
  owed.csv: 41 of 41 expected rows found, 2 unexpected rows
    unexpected: M2525,80.00
    unexpected: M2643,80.00
  open_items.csv: 48 of 53 expected rows found, 7 unexpected rows
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    missing:    M1939,2026,fee,2026-11-01,40.00,40.00
    missing:    M7810,2026,fee,2026-11-07,60.00,60.00
    missing:    M9901,2026,fee,2026-12-27,20.00,20.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1939,2026,fee,2026-01-01,40.00,40.00
    unexpected: M2525,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M7810,2026,fee,2026-01-01,60.00,60.00
    unexpected: M9901,2026,fee,2026-01-01,20.00,20.00
  reminders.csv: 21 of 21 expected rows found, 3 unexpected rows
    unexpected: M2525,2026,1,80.00,0.00
    unexpected: M2643,2026,1,80.00,0.00
    unexpected: M7810,2026,1,95.00,0.00
  letters: unexpected files ['M2525.txt', 'M2643.txt', 'M7810.txt']
  journal.csv: 5 of 228 expected rows found, 313 unexpected rows
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    missing:    9,2026-01-01,1100,3000,60.00,Fee 2026 M0655
    missing:    10,2026-01-01,1100,3000,60.00,Fee 2026 M0908
    missing:    11,2026-01-01,1100,3000,120.00,Fee 2026 M1282
    missing:    12,2026-01-01,1100,3000,120.00,Fee 2026 M1317
    missing:    13,2026-01-01,1100,3000,120.00,Fee 2026 M1377
    unexpected: 6,2026-01-01,1100,3000,40.00,Fee 2026 M0124
    unexpected: 7,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    unexpected: 8,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    unexpected: 9,2026-01-01,1100,3000,30.00,Fee 2026 M0279
    unexpected: 10,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 11,2026-01-01,1100,3000,60.00,Fee 2026 M0544
    unexpected: 12,2026-01-01,1100,3000,120.00,Fee 2026 M0605
    unexpected: 13,2026-01-01,1100,3000,60.00,Fee 2026 M0655
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1020,19761.00,9136.85,10624.15
    unexpected: 1100,13947.50,5490.00,8457.50
    unexpected: 2000,335.00,335.00,0.00
    unexpected: 2100,0.00,1883.00,-1883.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 10624.15, "1100": 8457.5, "2000": 0.0, "2100": -1883.0}}
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5085.0, "open_total": 2985.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1883.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7561

```
