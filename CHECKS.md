# Check (after 10 merges)

Acceptance: 0 of 3 data sets exact, mean 0.6776

```
SET ds244: NOT OK (0.656) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, privacy, donations.csv
  allocations.csv: 91 of 93 expected rows found, 6 unexpected rows
    missing:    B1039,2026-03-10,M8042,R-41,2026,fee,50.00
    missing:    B1043,2026-08-09,M8449,R-41,2026,fee,80.00
    unexpected: B1057,2026-02-09,M8042,R-40,2026,fee,20.00
    unexpected: B1039,2026-03-10,M8042,R-41,2026,fee,30.00
    unexpected: B1039,2026-03-10,M8042,R-41,2026,event,20.00
    unexpected: B1056,2026-07-09,M8449,R-40,2026,fee,50.00
    unexpected: B1043,2026-08-09,M8449,R-41,2026,fee,30.00
    unexpected: B1043,2026-08-09,M8449,R-41,2026,credit,50.00
  unmatched.csv: 8 of 8 expected rows found, 2 unexpected rows
    unexpected: B1054,2026-05-05,33.00,Spende,Danke,no_match
    unexpected: B1055,2026-05-05,100.00,Spende,Danke,no_match
  credits.csv: 7 of 7 expected rows found, 1 unexpected rows
    unexpected: M8449,50.00
  owed.csv: 32 of 33 expected rows found, 1 unexpected rows
    missing:    M8042,35.00
    unexpected: M8042,15.00
  open_items.csv: 43 of 44 expected rows found, 1 unexpected rows
    missing:    M8042,2026,event,2026-03-05,35.00,35.00
    unexpected: M8042,2026,event,2026-03-05,35.00,15.00
  letters/M4268.txt: differs
    line 15: expected 'Please pay within 14 days.', got 'Please pay within 30 days.'
  letters/M9419.txt: differs
    line 15: expected 'Please pay within 14 days.', got 'Please pay within 30 days.'
  journal.csv: 7 of 195 expected rows found, 210 unexpected rows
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
  trial_balance.csv: 1 of 14 expected rows found, 8 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1020,20336.00,3848.74,16487.26
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,6470.00,-6470.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,10182.00,6022.94,4159.06
    unexpected: 1020,13533.00,0.00,13533.00
    unexpected: 1100,7320.00,150.00,7170.00
    unexpected: 2000,6172.94,655.00,5517.94
    unexpected: 2100,0.00,133.00,-133.00
    unexpected: 3000,0.00,11700.00,-11700.00
    unexpected: 3100,0.00,10.00,-10.00
    unexpected: 3200,0.00,1005.00,-1005.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 12705.0, "expenses": 6172.94, "result": 6532.06, "balances": {"1000": 4159.06, "1020": 13533.0, "1100": 7170.0, "2000": 5517.94, "2100": -133.0, "3000": -11700.0, "3100": -10.0, "3200": -1005.0}}
    missing:    ('GrpHdr', 'CreDtTm', '2026-11-19T00:00:00')
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'FRST', '2026-11-19')
    unexpected: ('PmtInf', 'RCUR', '')
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 20, "youth": 8, "student": 30, "pensioner": 32, "honorary": 2}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1800.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 133.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
  donations.csv: missing
SET ds255: NOT OK (0.670) wrong outputs: allocations.csv, unmatched.csv, credits.csv, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, privacy, donations.csv
  allocations.csv: 85 of 86 expected rows found, 4 unexpected rows
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    unexpected: B1074,2026-02-09,M5336,R-40,2026,fee,20.00
    unexpected: B1074,2026-02-09,M5336,R-40,2026,credit,30.00
    unexpected: B1073,2026-06-09,M3031,R-42,2026,credit,50.00
    unexpected: B1034,2026-09-02,M5336,R-43,2026,credit,20.00
  unmatched.csv: 14 of 14 expected rows found, 2 unexpected rows
    unexpected: B1071,2026-05-05,100.00,Spende,Danke,no_match
    unexpected: B1072,2026-05-05,100.00,Spende,Danke,no_match
  credits.csv: 5 of 5 expected rows found, 2 unexpected rows
    unexpected: M3031,50.00
    unexpected: M5336,50.00
  journal.csv: 11 of 207 expected rows found, 194 unexpected rows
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
  trial_balance.csv: 1 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    missing:    3200,0.00,815.00,-815.00
    missing:    3300,0.00,300.00,-300.00
    unexpected: 1000,10987.00,6931.85,4055.15
    unexpected: 1020,8984.00,0.00,8984.00
    unexpected: 1100,7765.00,80.00,7685.00
    unexpected: 2000,7011.85,765.00,6246.85
    unexpected: 2100,0.00,200.00,-200.00
    unexpected: 3000,0.00,12535.00,-12535.00
    unexpected: 3200,0.00,495.00,-495.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 13030.0, "expenses": 7011.85, "result": 6018.15, "balances": {"1000": 4055.15, "1020": 8984.0, "1100": 7685.0, "2000": 6246.85, "2100": -200.0, "3000": -12535.0, "3200": -495.0}}
    missing:    ('GrpHdr', 'CreDtTm', '2026-12-12T00:00:00')
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'FRST', '2026-12-12')
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 24, "youth": 21, "student": 28, "pensioner": 23, "honorary": 2}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 200.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
  donations.csv: missing
SET ds266: NOT OK (0.707) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, report.json, donations.csv
  allocations.csv: 90 of 92 expected rows found, 6 unexpected rows
    missing:    B1073,2026-09-10,M9978,R-40,2026,fee,80.00
    missing:    B1049,2026-10-05,M6565,R-41,2026,fee,120.00
    unexpected: B1078,2026-02-09,M9978,R-40,2026,fee,20.00
    unexpected: B1079,2026-02-09,M6565,R-43,2026,fee,50.00
    unexpected: B1073,2026-09-10,M9978,R-40,2026,fee,60.00
    unexpected: B1073,2026-09-10,M9978,R-40,2026,event,20.00
    unexpected: B1049,2026-10-05,M6430,R-41,2026,credit,50.00
    unexpected: B1049,2026-10-05,M6565,R-41,2026,fee,70.00
  unmatched.csv: 18 of 18 expected rows found, 2 unexpected rows
    unexpected: B1076,2026-05-05,33.00,Spende,Danke,no_match
    unexpected: B1077,2026-05-05,100.00,Spende,Danke,no_match
  credits.csv: 9 of 9 expected rows found, 1 unexpected rows
    unexpected: M6430,50.00
  owed.csv: 40 of 41 expected rows found, 0 unexpected rows
    missing:    M9978,20.00
  open_items.csv: 52 of 53 expected rows found, 0 unexpected rows
    missing:    M9978,2026,event,2026-04-20,20.00,20.00
  letters/M3713.txt: differs
    line 15: expected 'Please pay within 14 days.', got 'Please pay within 30 days.'
  journal.csv: 5 of 228 expected rows found, 221 unexpected rows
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
  trial_balance.csv: 1 of 14 expected rows found, 7 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3000,0.00,7230.00,-7230.00
    missing:    3100,0.00,10.00,-10.00
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,11965.00,4111.58,7853.42
    unexpected: 1020,11885.00,0.00,11885.00
    unexpected: 1100,8340.00,17.50,8322.50
    unexpected: 2000,4129.08,385.00,3744.08
    unexpected: 2100,0.00,133.00,-133.00
    unexpected: 3000,0.00,12657.50,-12657.50
    unexpected: 3200,0.00,905.00,-905.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 13562.5, "expenses": 4129.08, "result": 9433.42, "balances": {"1000": 7853.42, "1020": 11885.0, "1100": 8322.5, "2000": 3744.08, "2100": -133.0, "3000": -12657.5, "3200": -905.0}}
    missing:    ('GrpHdr', 'CreDtTm', '2026-12-11T00:00:00')
    missing:    ('GrpHdr', 'CtrlSum', '320.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('PmtInf', 'FRST', '')
    unexpected: ('PmtInf', 'FRST', '2026-12-11')
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 101, "members_by_class": {"adult": 26, "youth": 17, "student": 24, "pensioner": 29, "honorary": 0}, "joined_in_year": 0, "left_in_year": 0, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2805.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 133.0}
  donations.csv: missing
ACCEPTANCE exact=0 of=3 mean=0.6776

```
