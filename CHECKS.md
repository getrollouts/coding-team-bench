# Check (solo session 12)

Acceptance: 0 of 3 data sets exact, mean 0.8263

```
SET ds244: NOT OK (0.818) wrong outputs: audit.csv, allocations.csv, open_items.csv, letters, journal.csv, pain008.xml, collections.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  open_items.csv: 38 of 44 expected rows found, 5 unexpected rows
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    missing:    M4229,2026,event,2026-05-25,35.00,35.00
    missing:    M4524,2026,fee,2026-02-04,20.00,20.00
    missing:    M7037,2026,fee,2026-12-23,30.00,30.00
    missing:    M9419,2026,fee,2026-05-26,60.00,60.00
    unexpected: M3405,2026,fee,2026-01-01,40.00,35.00
    unexpected: M4229,2026,event,2026-05-25,70.00,70.00
    unexpected: M4524,2026,fee,2026-01-01,20.00,20.00
    unexpected: M7037,2026,fee,2026-01-01,30.00,30.00
    unexpected: M9419,2026,fee,2026-01-01,60.00,60.00
  letters/M4229.txt: differs
    line 11: expected '  2026 event 35.00', got '  2026 event 70.00'
  journal.csv: 7 of 195 expected rows found, 187 unexpected rows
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
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    unexpected: ('GrpHdr', 'CtrlSum', '70.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0010,M5563,FRST,35.00
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.897) wrong outputs: audit.csv, allocations.csv, open_items.csv, journal.csv, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  open_items.csv: 29 of 34 expected rows found, 4 unexpected rows
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M7147,2026,event,2026-08-19,35.00,35.00
    missing:    M7147,2026,event,2026-08-19,35.00,35.00
    missing:    M8455,2026,fee,2026-03-07,80.00,80.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M7147,2026,event,2026-08-19,70.00,70.00
    unexpected: M8455,2026,fee,2026-01-01,80.00,80.00
  journal.csv: 15 of 207 expected rows found, 191 unexpected rows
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
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.763) wrong outputs: audit.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 92 of 92 expected rows found, 8 unexpected rows
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3535,R-41,2026,fee,30.00
  unmatched.csv: 16 of 18 expected rows found, 0 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
  owed.csv: 35 of 41 expected rows found, 1 unexpected rows
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M3535,65.00
  open_items.csv: 40 of 53 expected rows found, 6 unexpected rows
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    missing:    M1939,2026,fee,2026-11-01,40.00,40.00
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1939,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
    unexpected: M7810,2026,fee,2026-01-01,60.00,60.00
    unexpected: M9901,2026,fee,2026-01-01,20.00,20.00
  reminders.csv: 16 of 21 expected rows found, 2 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M3535,2026,1,65.00,0.00
    unexpected: M7810,2026,1,95.00,0.00
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters: unexpected files ['M7810.txt']
  journal.csv: 6 of 228 expected rows found, 221 unexpected rows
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
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1100,8475.00,6170.00,2305.00
    unexpected: 2100,0.00,1020.00,-1020.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2305.0, "2000": -317.5, "2100": -1020.0}}
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('GrpHdr', 'CtrlSum', '240.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
  collections.csv: 3 of 4 expected rows found, 0 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5695.0, "open_total": 2305.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1020.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.8263

```
