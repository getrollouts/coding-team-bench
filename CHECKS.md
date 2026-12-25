# Check (solo session 10)

Acceptance: 0 of 3 data sets exact, mean 0.7972

```
SET ds244: NOT OK (0.766) wrong outputs: audit.csv, fees.csv, allocations.csv, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M0551,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M2167,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9172,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  journal.csv: 116 of 195 expected rows found, 172 unexpected rows
    missing:    117,2026-05-07,1020,2100,200.00,Unassigned B1020
    missing:    118,2026-05-10,1020,1100,210.00,Payment B1007
    missing:    119,2026-05-10,1020,2000,60.00,Credit B1007
    missing:    120,2026-05-12,1020,1100,60.00,Payment B1036
    missing:    121,2026-05-13,1020,1100,80.00,Payment B1019
    missing:    122,2026-05-20,1100,3000,120.00,Fee 2026 M3431
    missing:    123,2026-05-25,1100,3200,35.00,Event E04 M1417
    missing:    124,2026-05-25,1100,3200,35.00,Event E04 M1978
    unexpected: 117,2026-05-05,1020,2100,33.00,Unassigned B1054
    unexpected: 118,2026-05-05,1020,2100,100.00,Unassigned B1055
    unexpected: 119,2026-05-07,1020,2100,200.00,Unassigned B1020
    unexpected: 120,2026-05-10,1020,1100,210.00,Payment B1007
    unexpected: 121,2026-05-10,1020,2000,60.00,Credit B1007
    unexpected: 122,2026-05-12,1020,1100,60.00,Payment B1036
    unexpected: 123,2026-05-13,1020,1100,80.00,Payment B1019
    unexpected: 124,2026-05-20,1100,3000,120.00,Fee 2026 M3431
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    unexpected: 1020,20469.00,9848.74,10620.26
    unexpected: 1100,13220.00,5775.00,7445.00
    unexpected: 2000,525.00,605.00,-80.00
    unexpected: 2100,0.00,733.00,-733.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 10620.26, "1100": 7445.0, "2000": -80.0, "2100": -733.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('GrpHdr', 'CtrlSum', '70.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2025-06-15', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-06-15', 'Paul Huber', 'CH8009206916906833156')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0010,M5563,FRST,35.00
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 17, "left_in_year": 0, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 733.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.801) wrong outputs: audit.csv, fees.csv, allocations.csv, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy
  audit.csv: 12 of 12 expected rows found, 0 unexpected rows, order differs
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M4890,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5778,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9125,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 86 of 86 expected rows found, 0 unexpected rows, order differs
  journal.csv: 129 of 207 expected rows found, 166 unexpected rows
    missing:    130,2026-05-10,1020,2100,80.00,Unassigned B1017
    missing:    131,2026-05-16,1020,1100,320.00,Payment B1011
    missing:    132,2026-05-17,1020,2100,80.00,Unassigned B1045
    missing:    133,2026-05-21,1020,1100,250.00,Payment B1025
    missing:    134,2026-05-21,1020,1100,60.00,Payment B1048
    missing:    135,2026-05-26,1020,1100,80.00,Payment B1007
    missing:    136,2026-06-02,1020,1100,60.00,Payment B1020
    missing:    137,2026-06-09,1020,3300,50.00,Donation B1073
    unexpected: 130,2026-05-05,1020,2100,100.00,Unassigned B1071
    unexpected: 131,2026-05-05,1020,2100,100.00,Unassigned B1072
    unexpected: 132,2026-05-10,1020,2100,80.00,Unassigned B1017
    unexpected: 133,2026-05-16,1020,1100,320.00,Payment B1011
    unexpected: 134,2026-05-17,1020,2100,80.00,Unassigned B1045
    unexpected: 135,2026-05-21,1020,1100,250.00,Payment B1025
    unexpected: 136,2026-05-21,1020,1100,60.00,Payment B1048
    unexpected: 137,2026-05-26,1020,1100,80.00,Payment B1007
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    unexpected: 1020,16624.00,11660.13,4963.87
    unexpected: 1100,13620.00,5845.00,7775.00
    unexpected: 2000,345.00,665.00,-320.00
    unexpected: 2100,0.00,1310.00,-1310.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 4963.87, "1100": 7775.0, "2000": -320.0, "2100": -1310.0}}
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2023-12-14', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 21, "left_in_year": 0, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1310.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.825) wrong outputs: audit.csv, allocations.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json
  audit.csv: 14 of 14 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 91 of 92 expected rows found, 2 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  reminders.csv: 21 of 21 expected rows found, 1 unexpected rows
    unexpected: M7810,2026,1,95.00,0.00
  letters: unexpected files ['M7810.txt']
  journal.csv: 97 of 228 expected rows found, 225 unexpected rows
    missing:    97,2026-02-13,1020,1100,120.00,Payment B1023
    missing:    98,2026-02-21,1020,1100,40.00,Payment B1001
    missing:    99,2026-02-22,4500,1020,639.84,Receipt R005 Balls
    missing:    100,2026-02-24,1100,3000,120.00,Fee 2026 M4983
    missing:    101,2026-02-24,1100,3200,35.00,Event E04 M0024
    missing:    102,2026-02-24,1100,3200,35.00,Event E04 M2251
    missing:    103,2026-02-24,1100,3200,35.00,Event E04 M3194
    missing:    104,2026-02-24,1100,3200,35.00,Event E04 M3255
    unexpected: 97,2026-02-09,1020,2100,50.00,Unassigned B1079
    unexpected: 98,2026-02-13,1020,1100,120.00,Payment B1023
    unexpected: 99,2026-02-21,1020,1100,40.00,Payment B1001
    unexpected: 100,2026-02-22,4500,1020,639.84,Receipt R005 Balls
    unexpected: 101,2026-02-24,1100,3000,120.00,Fee 2026 M4983
    unexpected: 102,2026-02-24,1100,3200,35.00,Event E04 M0024
    unexpected: 103,2026-02-24,1100,3200,35.00,Event E04 M2251
    unexpected: 104,2026-02-24,1100,3200,35.00,Event E04 M3194
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1020,19761.00,9296.85,10464.15
    unexpected: 1100,14107.50,5650.00,8457.50
    unexpected: 2000,335.00,335.00,0.00
    unexpected: 2100,0.00,1723.00,-1723.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 10464.15, "1100": 8457.5, "2000": 0.0, "2100": -1723.0}}
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2025-09-10', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2025-09-10', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-10', 'Nina Bühler', 'CH2676911455480117065')
    unexpected: ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-09-10', 'David Studer', 'CH2890720038647320602')
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 14, "left_in_year": 0, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1723.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7972

```
