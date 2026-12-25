# Check (solo session 13)

Acceptance: 0 of 3 data sets exact, mean 0.8748

```
SET ds244: NOT OK (0.872) wrong outputs: audit.csv, allocations.csv, pain008.xml, collections.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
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
SET ds255: NOT OK (0.948) wrong outputs: audit.csv, allocations.csv, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.804) wrong outputs: audit.csv, allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 91 of 92 expected rows found, 10 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,fee,80.00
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
  open_items.csv: 45 of 53 expected rows found, 1 unexpected rows
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M4333,2026,fee,2026-01-01,80.00,80.00
    missing:    M4383,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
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
  journal.csv: 226 of 228 expected rows found, 2 unexpected rows
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    175,2026-07-14,1020,2100,260.00,Unassigned B1029
    unexpected: 89,2026-01-19,1020,1100,260.00,Payment B1038
    unexpected: 175,2026-07-14,1020,1100,260.00,Payment B1029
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
ACCEPTANCE exact=0 of=3 mean=0.8748

```
