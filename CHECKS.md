# Check (after 15 merges)

Acceptance: 0 of 3 data sets exact, mean 0.8214

```
SET ds244: NOT OK (0.806) wrong outputs: journal.csv, trial_balance.csv, closing.json, report.json, privacy
  journal.csv: 7 of 195 expected rows found, 216 unexpected rows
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
  trial_balance.csv: 8 of 14 expected rows found, 4 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1020,20111.00,3848.74,16262.26
    unexpected: 1100,7330.00,6150.00,1180.00
    unexpected: 3200,0.00,630.00,-630.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7303.0, "expenses": 6022.94, "result": 1280.06, "balances": {"1000": 1824.8, "1020": 16262.26, "1100": 1180.0, "2000": -455.0}}
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 20, "youth": 8, "student": 30, "pensioner": 32, "honorary": 2}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 0.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.810) wrong outputs: journal.csv, trial_balance.csv, closing.json, report.json, privacy
  journal.csv: 15 of 207 expected rows found, 193 unexpected rows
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
  trial_balance.csv: 8 of 13 expected rows found, 4 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3200,0.00,815.00,-815.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1020,15579.00,5630.13,9948.87
    unexpected: 1100,7765.00,6110.00,1655.00
    unexpected: 3200,0.00,305.00,-305.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 7565.0, "expenses": 6931.85, "result": 633.15, "balances": {"1000": 3355.28, "1020": 9948.87, "1100": 1655.0, "2000": -585.0}}
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 24, "youth": 21, "student": 28, "pensioner": 23, "honorary": 2}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 0.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.848) wrong outputs: journal.csv, trial_balance.csv, closing.json, report.json
  journal.csv: 0 of 228 expected rows found, 235 unexpected rows
    missing:    1,2026-01-01,1000,9100,5822.00,Opening balance
    missing:    2,2026-01-01,1020,9100,11885.00,Opening balance
    missing:    3,2026-01-01,1100,9100,420.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0024
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 1,2025-01-01,1100,3200,60.00,Event M0279
    unexpected: 2,2026-01-01,1000,9100,5822.00,Opening balance
    unexpected: 3,2026-01-01,1020,9100,11885.00,Opening balance
    unexpected: 4,2026-01-01,1100,9100,420.00,Opening balance
    unexpected: 5,2026-01-01,9100,2000,17.50,Opening balance
    unexpected: 6,2026-01-01,1100,3000,80.00,Fee 2026 M0024
    unexpected: 7,2026-01-01,1100,3000,40.00,Fee 2026 M0124
    unexpected: 8,2026-01-01,1100,3000,120.00,Fee 2026 M0175
  trial_balance.csv: 8 of 14 expected rows found, 4 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3100,0.00,10.00,-10.00
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1020,18355.50,3346.85,15008.65
    unexpected: 1100,8360.00,5967.50,2392.50
    unexpected: 3200,0.00,710.00,-710.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8143.0, "expenses": 4111.58, "result": 4031.42, "balances": {"1000": 5057.27, "1020": 15008.65, "1100": 2392.5, "2000": -317.5}}
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 26, "youth": 17, "student": 24, "pensioner": 29, "honorary": 0}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 0.0}
ACCEPTANCE exact=0 of=3 mean=0.8214

```
