# Check (solo session 4)

Acceptance: 0 of 3 data sets exact, mean 0.9167

```
SET ds244: NOT OK (0.907) wrong outputs: audit.csv, allocations.csv, pain008.xml, event_participants.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M7439.json: differs
SET ds255: NOT OK (0.921) wrong outputs: allocations.csv, journal.csv, pain008.xml, event_participants.csv, report.json, privacy
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  journal.csv: 205 of 207 expected rows found, 2 unexpected rows
    missing:    140,2026-06-12,1020,2100,80.00,Unassigned B1057
    missing:    141,2026-06-12,4000,1020,787.88,Receipt R003 Balls
    unexpected: 140,2026-06-12,4000,1020,787.88,Receipt R003 Balls
    unexpected: 141,2026-06-12,1020,2100,80.00,Unassigned B1057
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
  privacy/M6062.json: differs
SET ds266: NOT OK (0.922) wrong outputs: allocations.csv, journal.csv, pain008.xml, event_participants.csv, report.json
  allocations.csv: 91 of 92 expected rows found, 2 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  journal.csv: 218 of 228 expected rows found, 10 unexpected rows
    missing:    84,2026-01-01,1020,1100,70.00,Payment B1011
    missing:    85,2026-01-01,2000,1100,5.00,Credit used M4287
    missing:    86,2026-01-01,2000,1100,12.50,Credit used M7089
    missing:    190,2026-09-14,1020,2100,80.00,Unassigned B1022
    missing:    191,2026-09-14,4100,1020,109.16,Receipt R001 Balls
    missing:    214,2026-11-11,1020,2000,12.50,Credit B1051
    missing:    215,2026-11-11,4100,1020,897.10,Receipt R012 Hall rent
    missing:    223,2026-12-11,1100,3100,10.00,Reminder fee M3713
    unexpected: 84,2026-01-01,2000,1100,5.00,Credit used M4287
    unexpected: 85,2026-01-01,2000,1100,12.50,Credit used M7089
    unexpected: 86,2026-01-01,1020,1100,70.00,Payment B1011
    unexpected: 190,2026-09-14,4100,1020,109.16,Receipt R001 Balls
    unexpected: 191,2026-09-14,1020,2100,80.00,Unassigned B1022
    unexpected: 214,2026-11-11,4100,1020,897.10,Receipt R012 Hall rent
    unexpected: 215,2026-11-11,1020,2000,12.50,Credit B1051
    unexpected: 223,2026-12-11,1020,1100,40.00,Payment B1069
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.9167

```
