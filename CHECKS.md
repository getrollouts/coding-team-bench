# Check (solo session 17)

Acceptance: 0 of 3 data sets exact, mean 0.8606

```
SET ds244: NOT OK (0.828) wrong outputs: allocations.csv, owed.csv, open_items.csv, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 93 of 93 expected rows found, 1 unexpected rows
    unexpected: ,2026-11-19,M1417,R-47,2026,event,5.00
  owed.csv: 32 of 33 expected rows found, 0 unexpected rows
    missing:    M1417,5.00
  open_items.csv: 43 of 44 expected rows found, 0 unexpected rows
    missing:    M1417,2026,event,2026-05-25,35.00,5.00
  journal.csv: 172 of 195 expected rows found, 23 unexpected rows
    missing:    71,2026-01-01,2000,1100,30.00,Credit used M1417
    missing:    89,2026-03-05,1100,3200,35.00,Event E02 M1891
    missing:    90,2026-03-05,1100,3200,35.00,Event E02 M3359
    missing:    91,2026-03-05,1100,3200,35.00,Event E02 M7439
    missing:    92,2026-03-05,1100,3200,35.00,Event E02 M7645
    missing:    93,2026-03-05,1100,3200,35.00,Event E02 M8042
    missing:    94,2026-03-05,1100,3200,35.00,Event E02 M9183
    missing:    95,2026-03-05,1000,3200,40.00,Event E02 guest G0012
    unexpected: 71,2026-01-01,2000,1100,35.00,Credit used M1417
    unexpected: 89,2026-03-05,1100,3200,40.00,Event E02 
    unexpected: 90,2026-03-05,1100,3200,35.00,Event E02 M1891
    unexpected: 91,2026-03-05,1100,3200,35.00,Event E02 M3359
    unexpected: 92,2026-03-05,1100,3200,35.00,Event E02 M7439
    unexpected: 93,2026-03-05,1100,3200,35.00,Event E02 M7645
    unexpected: 94,2026-03-05,1100,3200,35.00,Event E02 M8042
    unexpected: 95,2026-03-05,1100,3200,35.00,Event E02 M9183
  trial_balance.csv: 11 of 14 expected rows found, 3 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1100,7795.00,5780.00,2015.00
    unexpected: 2000,155.00,605.00,-450.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 1824.8, "1020": 16487.26, "1100": 2015.0, "2000": -450.0, "2100": -600.0}}
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1815.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.825) wrong outputs: journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  journal.csv: 74 of 207 expected rows found, 133 unexpected rows
    missing:    75,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    missing:    76,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    missing:    77,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    missing:    78,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    missing:    79,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    81,2026-01-18,1020,2100,20.00,Unassigned B1061
    missing:    82,2026-01-20,1020,1100,260.00,Payment B1041
    unexpected: 76,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    unexpected: 77,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    unexpected: 78,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    unexpected: 79,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    unexpected: 80,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    unexpected: 81,2026-01-14,1020,1100,200.00,Payment B1042
    unexpected: 82,2026-01-18,1020,2100,20.00,Unassigned B1061
    unexpected: 83,2026-01-20,1020,1100,260.00,Payment B1041
  trial_balance.csv: 11 of 13 expected rows found, 2 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1100,7855.00,5845.00,2010.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1100,8275.00,5845.00,2430.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3355.28, "1020": 10743.87, "1100": 2430.0, "2000": -585.0, "2100": -1060.0}}
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.929) wrong outputs: allocations.csv, journal.csv, trial_balance.csv, closing.json, event_participants.csv
  allocations.csv: 91 of 92 expected rows found, 2 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  journal.csv: 204 of 228 expected rows found, 24 unexpected rows
    missing:    90,2026-01-25,1100,3200,25.00,Event E02 M2419
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    missing:    92,2026-01-25,1000,3200,30.00,Event E02 guest G0019
    missing:    101,2026-02-24,1100,3200,35.00,Event E04 M0024
    missing:    102,2026-02-24,1100,3200,35.00,Event E04 M2251
    missing:    103,2026-02-24,1100,3200,35.00,Event E04 M3194
    missing:    104,2026-02-24,1100,3200,35.00,Event E04 M3255
    missing:    105,2026-02-24,1100,3200,35.00,Event E04 M3535
    unexpected: 90,2026-01-25,1100,3200,30.00,Event E02 
    unexpected: 91,2026-01-25,1100,3200,30.00,Event E02 
    unexpected: 92,2026-01-25,1100,3200,25.00,Event E02 M2419
    unexpected: 101,2026-02-24,1100,3200,40.00,Event E04 
    unexpected: 102,2026-02-24,1100,3200,35.00,Event E04 M0024
    unexpected: 103,2026-02-24,1100,3200,35.00,Event E04 M2251
    unexpected: 104,2026-02-24,1100,3200,35.00,Event E04 M3194
    unexpected: 105,2026-02-24,1100,3200,35.00,Event E04 M3255
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1100,8475.00,5650.00,2825.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1100,8625.00,5650.00,2975.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5057.27, "1020": 16231.15, "1100": 2975.0, "2000": -317.5, "2100": -1540.0}}
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
ACCEPTANCE exact=0 of=3 mean=0.8606

```
