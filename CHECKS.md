# Check (solo session 15)

Acceptance: 0 of 3 data sets exact, mean 0.9478

```
SET ds244: NOT OK (0.948) wrong outputs: audit.csv, allocations.csv, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.904) wrong outputs: audit.csv, allocations.csv, report.json, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 32, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.991) wrong outputs: audit.csv, allocations.csv
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 92 of 92 expected rows found, 0 unexpected rows, order differs
ACCEPTANCE exact=0 of=3 mean=0.9478

```
