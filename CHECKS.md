# Check (solo session 13)

Acceptance: 0 of 3 data sets exact, mean 0.7676

```
SET ds244: NOT OK (0.841) wrong outputs: allocations.csv, journal.csv, trial_balance.csv, closing.json, report.json, privacy
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  journal.csv: 147 of 195 expected rows found, 46 unexpected rows
    missing:    148,2026-07-19,1020,2000,140.00,Credit B1044
    missing:    149,2026-07-21,1020,2100,60.00,Unassigned B1034
    missing:    150,2026-07-24,1100,3200,35.00,Event E01 M4524
    missing:    151,2026-07-24,1100,3200,35.00,Event E01 M7540
    missing:    152,2026-07-24,1020,1100,60.00,Payment B1047
    missing:    153,2026-07-24,1000,3200,30.00,Event E01 guest G0001
    missing:    154,2026-07-24,1000,3200,30.00,Event E01 guest G0005
    missing:    155,2026-07-26,1020,1100,40.00,Payment B1012
    unexpected: 148,2026-07-21,1020,2100,60.00,Unassigned B1034
    unexpected: 149,2026-07-24,1100,3200,35.00,Event E01 M4524
    unexpected: 150,2026-07-24,1100,3200,35.00,Event E01 M7540
    unexpected: 151,2026-07-24,1000,3200,30.00,Event E01 guest G0001
    unexpected: 152,2026-07-24,1000,3200,30.00,Event E01 guest G0005
    unexpected: 153,2026-07-24,1020,1100,60.00,Payment B1047
    unexpected: 154,2026-07-26,1020,1100,40.00,Payment B1012
    unexpected: 155,2026-08-04,1020,1100,60.00,Payment B1004
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1020,20336.00,3848.74,16487.26
    missing:    2000,150.00,605.00,-455.00
    unexpected: 1020,20076.00,3848.74,16227.26
    unexpected: 2000,150.00,345.00,-195.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16227.26, "1100": 1820.0, "2000": -195.0, "2100": -600.0}}
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 25, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.685) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  allocations.csv: 75 of 86 expected rows found, 2 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1062,2026-02-17,M9170,R-43,2026,fee,80.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1024,2026-06-10,M4212,R-43,2026,fee,20.00
    missing:    B1066,2026-06-27,M9583,R-43,2026,fee,60.00
    missing:    B1067,2026-07-27,M9583,R-43,2026,fee,60.00
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    unexpected: B1069,2026-04-03,M7640,R-45,2026,credit,60.00
    unexpected: B1009,2026-10-06,M1567,R-43,2026,fee,120.00
  unmatched.csv: 13 of 14 expected rows found, 9 unexpected rows
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
    unexpected: B1042,2026-01-14,200.00,Postfinance,Beitrag Katrin Bühler,no_match
    unexpected: B1062,2026-02-17,80.00,Postfinance,Beitrag Peter Bachmann,no_match
    unexpected: B1024,2026-06-10,20.00,Greta Steiner,Mitgliedschaft Greta Steiaer,no_match
    unexpected: B1066,2026-06-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1067,2026-07-27,60.00,Postfinance,Mitgliedschaft Rosa Muelller,no_match
    unexpected: B1034,2026-09-02,20.00,Postfinance,Brunner Olivia Jahresbeitrag,no_match
    unexpected: B1008,2026-09-23,60.00,Postfinance,Graf Olivia Jahresbeitrag,no_match
    unexpected: B1044,2026-10-09,40.00,Postfinance,Mitgliedschaft Anna Bueler,no_match
  credits.csv: 4 of 5 expected rows found, 1 unexpected rows
    missing:    M2399,60.00
    unexpected: M7640,60.00
  owed.csv: 27 of 29 expected rows found, 8 unexpected rows
    missing:    M1567,120.00
    missing:    M9170,25.00
    unexpected: M1379,60.00
    unexpected: M4212,20.00
    unexpected: M5336,20.00
    unexpected: M6577,200.00
    unexpected: M6847,40.00
    unexpected: M9170,105.00
    unexpected: M9304,120.00
    unexpected: M9583,120.00
  open_items.csv: 33 of 34 expected rows found, 9 unexpected rows
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4212,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5336,2026,fee,2026-03-17,20.00,20.00
    unexpected: M6577,2025,fee,2025-01-01,120.00,120.00
    unexpected: M6577,2026,fee,2026-01-13,80.00,80.00
    unexpected: M6847,2026,fee,2026-01-01,40.00,40.00
    unexpected: M9170,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9304,2026,fee,2026-02-25,120.00,120.00
  reminders.csv: 20 of 21 expected rows found, 6 unexpected rows
    missing:    M1567,2026,1,120.00,0.00
    unexpected: M1379,2026,1,60.00,0.00
    unexpected: M4212,2026,1,20.00,0.00
    unexpected: M5336,2026,1,20.00,0.00
    unexpected: M6847,2026,1,40.00,0.00
    unexpected: M9170,2026,1,105.00,0.00
    unexpected: M9583,2026,1,120.00,0.00
  letters/M1567.txt: missing
  letters: unexpected files ['M1379.txt', 'M4212.txt', 'M5336.txt', 'M6847.txt', 'M9170.txt', 'M9583.txt']
  journal.csv: 110 of 207 expected rows found, 96 unexpected rows
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    94,2026-02-17,1020,1100,80.00,Payment B1062
    missing:    111,2026-04-03,1020,2000,60.00,Credit B1069
    missing:    112,2026-04-04,4000,1000,183.05,Receipt R008 Drinks
    missing:    113,2026-04-05,1020,1100,60.00,Payment B1050
    missing:    114,2026-04-06,1020,1100,120.00,Payment B1023
    missing:    115,2026-04-23,1100,3200,25.00,Event E02 M5034
    missing:    116,2026-04-23,1100,3200,25.00,Event E02 M8851
    unexpected: 80,2026-01-14,1020,2100,200.00,Unassigned B1042
    unexpected: 94,2026-02-17,1020,2100,80.00,Unassigned B1062
    unexpected: 111,2026-04-04,4000,1000,183.05,Receipt R008 Drinks
    unexpected: 112,2026-04-05,1020,1100,60.00,Payment B1050
    unexpected: 113,2026-04-06,1020,1100,120.00,Payment B1023
    unexpected: 114,2026-04-23,1100,3200,25.00,Event E02 M5034
    unexpected: 115,2026-04-23,1100,3200,25.00,Event E02 M8851
    unexpected: 116,2026-04-23,1100,3200,25.00,Event E02 M9170
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    unexpected: 1020,16314.00,5630.13,10683.87
    unexpected: 1100,7855.00,5305.00,2550.00
    unexpected: 2000,80.00,605.00,-525.00
    unexpected: 2100,0.00,1600.00,-1600.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10683.87, "1100": 2550.0, "2000": -525.0, "2100": -1600.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    unexpected: ('GrpHdr', 'CtrlSum', '405.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M9304-2026', '120.00', 'MD0010', '2023-12-14', 'Laura Müller', '')
    unexpected: ('Tx', 'RCUR', 'M6577-2026', '200.00', 'MD0006', '2025-01-24', 'Katrin Bühler', '')
  collections.csv: 1 of 1 expected rows found, 2 unexpected rows
    unexpected: MD0006,M6577,RCUR,200.00
    unexpected: MD0010,M9304,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 5, "fees_billed": 6960.0, "fees_collected": 4855.0, "open_total": 2550.0, "open_previous_years": 140.0, "event_income": 815.0, "unassigned_receipts": 1600.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.777) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json
  allocations.csv: 82 of 92 expected rows found, 10 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1032,2026-06-03,M3861,R-43,2024,event,20.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,fee,60.00
    missing:    B1032,2026-06-03,M3861,R-43,2026,credit,20.00
    missing:    B1013,2026-09-04,M1317,R-43,2026,fee,120.00
    missing:    B1015,2026-11-01,M1433,R-43,2026,fee,20.00
    missing:    B1012,2026-11-16,M0908,R-43,2025,event,10.00
    missing:    B1012,2026-11-16,M0908,R-43,2026,fee,60.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,event,35.00
    unexpected: B1029,2026-07-14,M3194,R-41,2026,fee,80.00
    unexpected: B1029,2026-07-14,M3255,R-41,2026,event,35.00
  unmatched.csv: 16 of 18 expected rows found, 5 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1013,2026-09-04,120.00,Rosa Suter,Mitgliedschaft Rosa Suter,no_match
    unexpected: B1015,2026-11-01,20.00,Postfinance,Beitrag Stefan Suter,no_match
    unexpected: B1012,2026-11-16,70.00,Hans Fischer,Fsicher Hans Jahresbeitrag,no_match
    unexpected: B1062,2026-11-16,110.00,Ben Moser,Mitgliedschaft Ben Moier,no_match
  credits.csv: 7 of 9 expected rows found, 0 unexpected rows
    missing:    M3861,20.00
    missing:    M8123,50.00
  owed.csv: 35 of 41 expected rows found, 6 unexpected rows
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M0908,70.00
    unexpected: M1317,120.00
    unexpected: M1433,20.00
    unexpected: M3535,65.00
    unexpected: M3861,80.00
    unexpected: M8123,60.00
  open_items.csv: 45 of 53 expected rows found, 8 unexpected rows
    missing:    M3194,2026,fee,2026-01-01,80.00,80.00
    missing:    M3194,2026,event,2026-02-24,35.00,35.00
    missing:    M3255,2026,fee,2026-01-01,80.00,80.00
    missing:    M3255,2026,event,2026-02-24,35.00,35.00
    missing:    M3535,2026,fee,2026-01-01,60.00,60.00
    missing:    M4330,2026,fee,2026-01-01,120.00,120.00
    missing:    M4333,2026,fee,2026-01-01,80.00,80.00
    missing:    M4383,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0908,2025,event,2025-01-01,10.00,10.00
    unexpected: M0908,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1317,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1433,2026,fee,2026-01-01,20.00,20.00
    unexpected: M3535,2026,fee,2026-01-01,60.00,30.00
    unexpected: M3861,2024,event,2024-01-01,20.00,20.00
    unexpected: M3861,2026,fee,2026-01-01,60.00,60.00
    unexpected: M8123,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 16 of 21 expected rows found, 5 unexpected rows
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M0908,2026,1,70.00,0.00
    unexpected: M1317,2026,1,120.00,0.00
    unexpected: M1433,2026,1,20.00,0.00
    unexpected: M3535,2026,1,65.00,0.00
    unexpected: M8123,2026,1,60.00,0.00
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters: unexpected files ['M0908.txt', 'M1317.txt', 'M1433.txt', 'M8123.txt']
  journal.csv: 147 of 228 expected rows found, 78 unexpected rows
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    112,2026-02-24,1020,1100,60.00,Payment B1065
    missing:    113,2026-02-24,1000,3200,40.00,Event E04 guest G0043
    missing:    151,2026-06-03,1020,1100,80.00,Payment B1032
    missing:    152,2026-06-03,1020,2000,20.00,Credit B1032
    missing:    153,2026-06-05,1020,2100,40.00,Unassigned B1046
    missing:    154,2026-06-07,1100,3200,35.00,Event E03 M0124
    missing:    155,2026-06-07,1100,3200,35.00,Event E03 M0175
    unexpected: 89,2026-01-19,1020,1100,260.00,Payment B1038
    unexpected: 112,2026-02-24,1000,3200,40.00,Event E04 guest G0043
    unexpected: 113,2026-02-24,1020,1100,60.00,Payment B1065
    unexpected: 151,2026-06-03,1020,2100,100.00,Unassigned B1032
    unexpected: 152,2026-06-05,1020,2100,40.00,Unassigned B1046
    unexpected: 153,2026-06-07,1100,3200,35.00,Event E03 M0124
    unexpected: 154,2026-06-07,1100,3200,35.00,Event E03 M0175
    unexpected: 155,2026-06-07,1100,3200,35.00,Event E03 M1645
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    unexpected: 1020,19488.00,3346.85,16141.15
    unexpected: 1100,8475.00,5820.00,2655.00
    unexpected: 2000,17.50,175.00,-157.50
    unexpected: 2100,0.00,1440.00,-1440.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16141.15, "1100": 2655.0, "2000": -157.5, "2100": -1440.0}}
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'RCUR', 'M3861-2026', '80.00', 'MD0008', '2023-08-21', 'Xenia Moser', '')
  collections.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
    unexpected: MD0008,M3861,RCUR,80.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 33, "student": 5, "pensioner": 19, "honorary": 0, "passive": 4}, "joined_in_year": 14, "left_in_year": 3, "fees_billed": 7230.0, "fees_collected": 5375.0, "open_total": 2655.0, "open_previous_years": 210.0, "event_income": 965.0, "unassigned_receipts": 1440.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7676

```
