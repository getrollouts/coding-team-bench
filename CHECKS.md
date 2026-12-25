# Check (solo session 9)

Acceptance: 0 of 3 data sets exact, mean 0.7308

```
SET ds244: NOT OK (0.695) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  allocations.csv: 86 of 93 expected rows found, 12 unexpected rows
    missing:    B1016,2026-06-12,M3066,R-41,2026,fee,40.00
    missing:    B1016,2026-06-12,M3155,R-41,2026,fee,120.00
    missing:    B1016,2026-06-12,M3359,R-41,2026,fee,60.00
    missing:    B1016,2026-06-12,M3405,R-41,2026,fee,5.00
    missing:    B1050,2026-10-02,M9484,R-41,2026,fee,120.00
    missing:    B1050,2026-10-02,M9712,R-41,2026,fee,80.00
    missing:    B1050,2026-10-02,M9779,R-41,2026,fee,60.00
    unexpected: B1020,2026-05-07,M3066,R-41,2026,fee,40.00
    unexpected: B1020,2026-05-07,M3155,R-41,2026,fee,120.00
    unexpected: B1020,2026-05-07,M3359,R-41,2026,fee,40.00
    unexpected: B1016,2026-06-12,M3359,R-41,2026,fee,20.00
    unexpected: B1016,2026-06-12,M3405,R-41,2026,fee,40.00
    unexpected: B1016,2026-06-12,M3066,R-41,2026,credit,165.00
    unexpected: B1034,2026-07-21,M1907,R-43,2026,fee,20.00
    unexpected: B1034,2026-07-21,M1907,R-43,2026,credit,40.00
  unmatched.csv: 4 of 8 expected rows found, 0 unexpected rows
    missing:    B1020,2026-05-07,200.00,Ben Sommer,Familie Sommer Beitrag 2026,no_match
    missing:    B1034,2026-07-21,60.00,Stefan Huber,Mitgliedschaft Stefan Huber,no_match
    missing:    B1040,2026-08-04,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
    missing:    B1041,2026-09-03,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
  credits.csv: 7 of 7 expected rows found, 4 unexpected rows
    unexpected: M1826,80.00
    unexpected: M1907,40.00
    unexpected: M3066,165.00
    unexpected: M5754,225.00
  owed.csv: 30 of 33 expected rows found, 3 unexpected rows
    missing:    M1907,20.00
    missing:    M3405,35.00
    missing:    M5807,35.00
    unexpected: M9484,120.00
    unexpected: M9712,80.00
    unexpected: M9779,60.00
  open_items.csv: 41 of 44 expected rows found, 3 unexpected rows
    missing:    M1907,2026,fee,2026-01-01,20.00,20.00
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M5807,2026,event,2026-05-25,35.00,35.00
    unexpected: M9484,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9712,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9779,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 16 of 18 expected rows found, 2 unexpected rows
    missing:    M1907,2026,1,20.00,0.00
    missing:    M3405,2026,1,35.00,0.00
    unexpected: M9712,2026,1,80.00,0.00
    unexpected: M9779,2026,1,60.00,0.00
  letters/M1907.txt: missing
  letters/M3405.txt: missing
  letters: unexpected files ['M9712.txt', 'M9779.txt']
  journal.csv: 74 of 195 expected rows found, 257 unexpected rows
    missing:    75,2026-01-17,1020,1100,260.00,Payment B1028
    missing:    76,2026-01-19,1020,1100,260.00,Payment B1008
    missing:    77,2026-01-28,4200,1020,785.04,Receipt R012 Balls
    missing:    78,2026-02-02,4500,1020,65.48,Receipt R011 Insurance
    missing:    79,2026-02-04,1100,3000,20.00,Fee 2026 M4524
    missing:    80,2026-02-07,1100,3000,40.00,Fee 2026 M4818
    missing:    81,2026-02-08,4500,1000,203.12,Receipt R010 Hall rent
    missing:    82,2026-02-09,1100,3000,90.00,Fee 2026 M8034
    unexpected: 75,2026-01-17,1020,1100,120.00,Payment B1028
    unexpected: 76,2026-01-17,1020,1100,120.00,Payment B1028
    unexpected: 77,2026-01-17,1020,1100,20.00,Payment B1028
    unexpected: 78,2026-01-19,1020,1100,120.00,Payment B1008
    unexpected: 79,2026-01-19,1020,1100,80.00,Payment B1008
    unexpected: 80,2026-01-19,1020,1100,60.00,Payment B1008
    unexpected: 81,2026-01-28,4200,1020,785.04,Receipt R012 Balls
    unexpected: 82,2026-02-02,4500,1020,65.48,Receipt R011 Insurance
  trial_balance.csv: 9 of 14 expected rows found, 4 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3300,0.00,203.00,-203.00
    unexpected: 1020,20266.00,10188.74,10077.26
    unexpected: 1100,13050.00,5605.00,7445.00
    unexpected: 2000,1035.00,1115.00,-80.00
    unexpected: 2100,0.00,393.00,-393.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7565.0, "expenses": 6022.94, "result": 1542.06, "balances": {"1000": 2024.8, "1020": 10077.26, "1100": 7445.0, "2000": -80.0, "2100": -393.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('GrpHdr', 'CtrlSum', '190.00')
    unexpected: ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2025-06-15', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', 'FRST', 'M9484-2026', '120.00', 'MD0008', '2025-06-15', 'Peter Roth', 'CH8838370773109003227')
    unexpected: ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-06-15', 'Paul Huber', 'CH8009206916906833156')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0010,M5563,FRST,35.00
    unexpected: MD0008,M9484,FRST,120.00
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 17, "left_in_year": 0, "fees_billed": 6470.0, "fees_collected": 5105.0, "open_total": 1990.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 393.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.754) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy
  allocations.csv: 86 of 86 expected rows found, 3 unexpected rows
    unexpected: B1026,2026-03-22,M4537,R-43,2026,fee,80.00
    unexpected: B1017,2026-05-10,M3313,R-43,2026,fee,80.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
  unmatched.csv: 11 of 14 expected rows found, 0 unexpected rows
    missing:    B1026,2026-03-22,80.00,Postfinance,Beitrag Xenia Bauigartner,no_match
    missing:    B1017,2026-05-10,80.00,Stefan Steiner,Steiner Stefan Jahresbeitrag,no_match
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
  owed.csv: 26 of 29 expected rows found, 0 unexpected rows
    missing:    M1567,120.00
    missing:    M3313,80.00
    missing:    M4537,80.00
  open_items.csv: 31 of 34 expected rows found, 0 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    missing:    M3313,2026,fee,2026-01-01,80.00,80.00
    missing:    M4537,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 18 of 21 expected rows found, 0 unexpected rows
    missing:    M1567,2026,1,120.00,0.00
    missing:    M3313,2026,1,80.00,0.00
    missing:    M4537,2026,1,80.00,0.00
  letters/M1567.txt: missing
  letters/M3313.txt: missing
  letters/M4537.txt: missing
  journal.csv: 79 of 207 expected rows found, 241 unexpected rows
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    81,2026-01-18,1020,2100,20.00,Unassigned B1061
    missing:    82,2026-01-20,1020,1100,260.00,Payment B1041
    missing:    83,2026-01-20,1020,1100,80.00,Payment B1054
    missing:    84,2026-01-24,4200,1020,861.39,Receipt R001 Balls
    missing:    85,2026-01-26,1020,1100,30.00,Payment B1013
    missing:    86,2026-01-27,1100,3000,120.00,Fee 2026 M5795
    missing:    87,2026-02-01,4500,1000,607.18,Receipt R012 Insurance
    unexpected: 80,2026-01-14,1020,1100,120.00,Payment B1042
    unexpected: 81,2026-01-14,1020,1100,80.00,Payment B1042
    unexpected: 82,2026-01-18,1020,2100,20.00,Unassigned B1061
    unexpected: 83,2026-01-20,1020,1100,120.00,Payment B1041
    unexpected: 84,2026-01-20,1020,1100,120.00,Payment B1041
    unexpected: 85,2026-01-20,1020,1100,20.00,Payment B1041
    unexpected: 86,2026-01-20,1020,1100,80.00,Payment B1054
    unexpected: 87,2026-01-24,4200,1020,861.39,Receipt R001 Balls
  trial_balance.csv: 8 of 13 expected rows found, 4 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3300,0.00,300.00,-300.00
    unexpected: 1020,16324.00,11940.13,4383.87
    unexpected: 1100,13900.00,6125.00,7775.00
    unexpected: 2000,345.00,665.00,-320.00
    unexpected: 2100,0.00,1030.00,-1030.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 7775.0, "expenses": 6931.85, "result": 843.15, "balances": {"1000": 3775.28, "1020": 4383.87, "1100": 7775.0, "2000": -320.0, "2100": -1030.0}}
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2023-12-14', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 21, "left_in_year": 0, "fees_billed": 6960.0, "fees_collected": 5555.0, "open_total": 1730.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1030.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.743) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json
  allocations.csv: 88 of 92 expected rows found, 11 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1049,2026-10-05,M6430,R-41,2026,fee,120.00
    missing:    B1049,2026-10-05,M6565,R-41,2026,fee,120.00
    missing:    B1049,2026-10-05,M6681,R-41,2026,fee,20.00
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
  credits.csv: 9 of 9 expected rows found, 1 unexpected rows
    unexpected: M4330,260.00
  owed.csv: 35 of 41 expected rows found, 4 unexpected rows
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M3535,65.00
    unexpected: M6430,120.00
    unexpected: M6565,120.00
    unexpected: M6681,20.00
  open_items.csv: 45 of 53 expected rows found, 4 unexpected rows
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M4333,2026,fee,2026-01-01,80.00,80.00
    missing:    M4383,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
    unexpected: M6430,2026,fee,2026-01-01,120.00,120.00
    unexpected: M6565,2026,fee,2026-01-01,120.00,120.00
    unexpected: M6681,2026,fee,2026-01-01,20.00,20.00
  reminders.csv: 16 of 21 expected rows found, 5 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M3535,2026,1,65.00,0.00
    unexpected: M6430,2026,1,120.00,0.00
    unexpected: M6565,2026,1,120.00,0.00
    unexpected: M6681,2026,1,20.00,0.00
    unexpected: M7810,2026,1,95.00,0.00
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters: unexpected files ['M6430.txt', 'M6565.txt', 'M6681.txt', 'M7810.txt']
  journal.csv: 83 of 228 expected rows found, 271 unexpected rows
    missing:    84,2026-01-01,1020,1100,70.00,Payment B1011
    missing:    85,2026-01-01,2000,1100,5.00,Credit used M4287
    missing:    86,2026-01-01,2000,1100,12.50,Credit used M7089
    missing:    87,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    missing:    88,2026-01-12,1020,2100,60.00,Unassigned B1057
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    90,2026-01-25,1100,3200,25.00,Event E02 M2419
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    unexpected: 84,2026-01-01,1020,1100,10.00,Payment B1011
    unexpected: 85,2026-01-01,1020,1100,60.00,Payment B1011
    unexpected: 86,2026-01-01,2000,1100,5.00,Credit used M4287
    unexpected: 87,2026-01-01,2000,1100,12.50,Credit used M7089
    unexpected: 88,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    unexpected: 89,2026-01-12,1020,2100,60.00,Unassigned B1057
    unexpected: 90,2026-01-19,1020,1100,120.00,Payment B1038
    unexpected: 91,2026-01-19,1020,1100,80.00,Payment B1038
  trial_balance.csv: 9 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3300,0.00,203.00,-203.00
    unexpected: 1020,19558.00,9816.85,9741.15
    unexpected: 1100,14367.50,5910.00,8457.50
    unexpected: 2000,595.00,595.00,0.00
    unexpected: 2100,0.00,1203.00,-1203.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8205.0, "expenses": 4111.58, "result": 4093.42, "balances": {"1000": 5207.27, "1020": 9741.15, "1100": 8457.5, "2000": 0.0, "2100": -1203.0}}
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('GrpHdr', 'CtrlSum', '240.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2025-09-10', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2025-09-10', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-09-10', 'David Studer', 'CH2890720038647320602')
  collections.csv: 3 of 4 expected rows found, 0 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 14, "left_in_year": 0, "fees_billed": 7230.0, "fees_collected": 5435.0, "open_total": 2565.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1203.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7308

```
