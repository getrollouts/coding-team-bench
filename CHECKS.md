# Check (solo session 17)

Acceptance: 2 of 3 data sets exact, mean 0.9855

```
SET ds244: OK (1.000)
SET ds255: NOT OK (0.957) wrong outputs: report.json
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 32, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
SET ds266: OK (1.000)
ACCEPTANCE exact=2 of=3 mean=0.9855

```
