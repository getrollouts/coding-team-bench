# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.4473

```
-41,2026,fee,60.00
    missing:    B1032,2026-01-09,M5292,R-41,2026,fee,60.00
    missing:    B1039,2026-01-23,M6648,R-40,2026,fee,60.00
    missing:    B1018,2026-02-04,M3363,R-41,2026,fee,80.00
    missing:    B1018,2026-02-04,M3431,R-41,2026,fee,120.00
  unmatched.csv: 7 of 8 expected rows found, 5 unexpected rows
    missing:    B1003,2026-07-07,80.00,Simon Bühler,Beitrag Simon Bühler,no_match
    unexpected: B1038,2026-02-06,60.00,Postfinance,Mitgliedschaft Chloé Meyar,no_match
    unexpected: B1055,2026-04-03,200.00,Sammelzahlung,Beitraege M6859 und M7696,no_match
    unexpected: B1056,2026-04-03,240.00,Sammelzahlung,Beitraege M0860 und M0137,no_match
    unexpected: B1034,2026-06-01,60.00,Postfinance,Mitgliedschaft Laura Moer,no_match
    unexpected: B1054,2026-09-27,80.00,Postfinance,Baohmann Olivia Jahresbeitrag,no_match
  credits.csv: 1 of 8 expected rows found, 36 unexpected rows
    missing:    M0137,130.00
    missing:    M0673,30.00
    missing:    M3328,50.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    missing:    M9162,10.00
    missing:    M9345,50.00
    unexpected: M0137,170.00
    unexpected: M0665,80.00
    unexpected: M0673,210.00
    unexpected: M0919,120.00
    unexpected: M0936,380.00
    unexpected: M1451,80.00
    unexpected: M1452,520.00
    unexpected: M2057,120.00
  owed.csv: 16 of 26 expected rows found, 75 unexpected rows
    missing:    M3197,20.00
    missing:    M3216,20.00
    missing:    M3680,20.00
    missing:    M3779,25.00
    missing:    M4167,40.00
    missing:    M4422,20.00
    missing:    M4887,40.00
    missing:    M7393,20.00
    unexpected: M0137,120.00
    unexpected: M0673,60.00
    unexpected: M0860,160.00
    unexpected: M0919,120.00
    unexpected: M0936,120.00
    unexpected: M1124,80.00
    unexpected: M1293,60.00
    unexpected: M1452,100.00
  open_items.csv: 27 of 33 expected rows found, 98 unexpected rows
    missing:    M3197,2026,fee,2026-01-01,60.00,20.00
    missing:    M3680,2025,fee,2025-01-01,60.00,20.00
    missing:    M4167,2026,fee,2026-01-01,60.00,20.00
    missing:    M4422,2026,fee,2026-01-01,60.00,20.00
    missing:    M8405,2026,fee,2026-01-01,40.00,20.00
    missing:    M9078,2026,fee,2026-01-01,60.00,20.00
    unexpected: M0137,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0673,2026,fee,2026-10-04,40.00,40.00
    unexpected: M0673,2026,event,2026-03-22,20.00,20.00
    unexpected: M0860,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0860,2026,event,2026-03-08,20.00,20.00
    unexpected: M0860,2026,event,2026-03-22,20.00,20.00
    unexpected: M0919,2025,fee,2025-01-01,40.00,40.00
    unexpected: M0919,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 0 of 17 expected rows found, 76 unexpected rows
    missing:    M0064,2026,1,120.00,0.00
    missing:    M0665,2026,1,105.00,0.00
    missing:    M1375,2026,1,120.00,0.00
    missing:    M1451,2026,1,120.00,0.00
    missing:    M2656,2026,1,80.00,0.00
    missing:    M2858,2026,1,60.00,0.00
    missing:    M3197,2026,1,20.00,0.00
    missing:    M4167,2026,3,20.00,20.00
    unexpected: M0064,2026,1,120.0,0.0
    unexpected: M0137,2026,1,120.0,0.0
    unexpected: M0665,2026,1,80.0,0.0
    unexpected: M0860,2026,1,120.0,0.0
    unexpected: M0919,2026,1,80.0,0.0
    unexpected: M0936,2026,1,120.0,0.0
    unexpected: M1124,2026,1,80.0,0.0
    unexpected: M1293,2026,1,60.0,0.0
  letters/M0665.txt: differs
    line 13: expected 'Total: 105.00', got 'Total: 80.00'
  letters/M3197.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M4167.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2025 event 10.00'
  letters/M4422.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M6356.txt: differs
    line 13: expected 'Total: 140.00', got 'Total: 120.00'
  letters/M8405.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 40.00'
  letters/M9078.txt: differs
    line 13: expected 'Total: 40.00', got 'Total: 20.00'
  letters/M9875.txt: differs
    line 13: expected 'Total: 140.00', got 'Total: 60.00'
  letters: unexpected files ['M0137.txt', 'M0860.txt', 'M0919.txt', 'M0936.txt', 'M1124.txt', 'M1293.txt', 'M1452.txt', 'M1753.txt']
  journal.csv: 72 of 198 expected rows found, 109 unexpected rows
    missing:    1,2026-01-01,1000,9100,4395.00,Opening balance
    missing:    2,2026-01-01,1020,9100,6318.00,Opening balance
    missing:    3,2026-01-01,1100,9100,440.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    30,2026-01-01,1100,3000,60.00,Fee 2026 M3666
    missing:    60,2026-01-01,1100,3000,20.00,Fee 2026 M6802
    missing:    75,2026-01-01,1100,3000,20.00,Fee 2026 M8990
    missing:    76,2026-01-01,1100,3000,60.00,Fee 2026 M9078
    unexpected: 1,2024-01-01,1100,3100,10.00,Reminder fee M7977
    unexpected: 2,2025-01-01,1100,3200,80.00,Event M2787
    unexpected: 3,2025-01-01,1100,3200,10.00,Event M4167
    unexpected: 4,2025-01-01,1100,3200,80.00,Event M9875
    unexpected: 30,2026-01-01,1100,3000,60.00,Fee 2026 M3622
    unexpected: 60,2026-01-01,1100,3000,20.00,Fee 2026 M6724
    unexpected: 75,2026-01-01,1100,3000,60.00,Fee 2026 M8990
    unexpected: 76,2026-01-01,1100,3000,20.00,Fee 2026 M9078
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1020,13868.00,3851.30,10016.70
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
    unexpected: 1000,4665.00,2045.67,2619.33
    unexpected: 1020,6318.00,3851.30,2466.70
    unexpected: 1100,8620.00,6620.00,2000.00
    unexpected: 2000,6620.00,230.00,6390.00
    unexpected: 3100,0.00,80.00,-80.00
    unexpected: 3200,0.00,900.00,-900.00
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {"year": 2026, "income": 8450.0, "expenses": 5896.97, "result": 2553.03, "balances": {"1000": 2619.33, "1020": 2466.7, "1100": 2000.0, "2000": 6390.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '285.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6544-2026', '140.00', 'MD0008', '2026-04-20', 'Rosa Ammann', 'CH7518854805218279385')
    missing:    ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '2026-06-21', 'Urs Weber', 'CH5503386270129657981')
    missing:    ('Tx', 'RCUR', 'M3779-2026', '25.00', 'MD0006', '2025-03-23', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('GrpHdr', 'CtrlSum', '675.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '7')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M0673-2026', '60.00', '', '2023-08-24', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M3431-2026', '140.00', '', '2023-06-20', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M3714-2026', '120.00', '', '2026-06-21', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M3779-2026', '105.00', '', '2025-03-23', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M6544-2026', '140.00', '', '2026-04-20', 'SC Example', 'CH9300762011623852957')
  collections.csv: 2 of 3 expected rows found, 5 unexpected rows
    missing:    MD0006,M3779,RCUR,25.00
    unexpected: MD0007,M0673,FRST,60.00
    unexpected: MD0003,M3431,FRST,140.00
    unexpected: MD0006,M3779,RCUR,105.00
    unexpected: MD0004,M6724,RCUR,20.00
    unexpected: MD0010,M7977,RCUR,90.00
  event_participants.csv: 45 of 48 expected rows found, 3 unexpected rows
    missing:    E04,G0047,M3797,,place,0.00
    missing:    E04,G0044,M7890,,place,0.00
    missing:    E04,G0046,M6356,,place,0.00
    unexpected: E04,G0044,M7890,,place,20.00
    unexpected: E04,G0046,M6356,,place,20.00
    unexpected: E04,G0047,M3797,,place,20.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-11,5,5,0,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-11,5,5,0,60.00,0.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 31, "youth": 29, "student": 10, "pensioner": 23, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 0.0, "open_total": 8440.0, "open_previous_years": 440.0, "event_income": 900.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
    unexpected: P003,2026-12-02,M9205,delete,refused_open_items
    unexpected: P004,2026-12-06,M2458,delete,refused_open_items
SET ds66: NOT OK (0.464) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  fees.csv: 89 of 97 expected rows found, 8 unexpected rows
    missing:    M0928,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    missing:    M1139,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M6655,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M6675,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    missing:    M6982,2026,youth,youth,30.00,30.00,0.00,50.00,10.00
    missing:    M7303,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M8657,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M8770,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M0928,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M1139,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M6655,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M6675,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    unexpected: M6982,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M7303,2026,youth,youth,30.00,30.00,0.00,50.00,10.00
    unexpected: M8657,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M8770,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  allocations.csv: 0 of 82 expected rows found, 3 unexpected rows
    missing:    ,2026-01-01,M3019,R-47,2025,event,12.50
    missing:    ,2026-01-01,M5112,R-47,2024,fee,5.00
    missing:    B1027,2026-01-02,M3580,R-43,2026,fee,20.00
    missing:    B1006,2026-01-08,M0391,R-40,2026,fee,120.00
    missing:    B1032,2026-01-09,M4951,R-43,2026,fee,80.00
    missing:    B1001,2026-01-13,M0075,R-43,2026,fee,60.00
    missing:    B1058,2026-02-07,M9030,R-43,2025,fee,10.00
    missing:    B1049,2026-02-11,M7303,R-43,2026,fee,60.00
    unexpected: B1006,2026-01-08,M0391,R-40,2025,event,107.50
    unexpected: B1006,2026-01-08,M0391,R-40,2026,fee,12.50
    unexpected: B1032,2026-01-09,M2739,R-44,2026,fee,47.50
  unmatched.csv: 16 of 19 expected rows found, 4 unexpected rows
    missing:    B1057,2026-02-18,80.00,Zoe Keller,Beitrag Zoe Keler,no_match
    missing:    B1011,2026-03-05,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
    missing:    B1012,2026-04-04,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
    unexpected: B1027,2026-01-02,20.00,Postfinance,Msoer Simon Jahresbeitrag,no_match
    unexpected: B1063,2026-04-03,150.00,Sammelzahlung,Beitraege M5089 und M5020,no_match
    unexpected: B1064,2026-04-03,180.00,Sammelzahlung,Beitraege M5954 und M7669,no_match
    unexpected: B1034,2026-08-26,100.00,Postfinance,Beitrag Noah Gsiler,no_match
  credits.csv: 0 of 6 expected rows found, 34 unexpected rows
    missing:    M3367,20.00
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    missing:    M8109,30.00
    missing:    M8273,25.00
    unexpected: M0075,60.00
    unexpected: M0156,90.00
    unexpected: M0201,60.00
    unexpected: M0928,260.00
    unexpected: M1146,110.00
    unexpected: M1631,120.00
    unexpected: M1640,80.00
    unexpected: M1659,60.00
  owed.csv: 30 of 40 expected rows found, 59 unexpected rows
    missing:    M0156,20.00
    missing:    M1631,25.00
    missing:    M1640,25.00
    missing:    M3019,32.50
    missing:    M4634,15.00
    missing:    M6084,20.00
    missing:    M6982,10.00
    missing:    M7762,20.00
    unexpected: M0075,60.00
    unexpected: M0156,110.00
    unexpected: M0201,60.00
    unexpected: M0281,60.00
    unexpected: M0391,120.00
    unexpected: M0508,20.00
    unexpected: M0570,120.00
    unexpected: M0928,60.00
  open_items.csv: 50 of 56 expected rows found, 70 unexpected rows
    missing:    M1139,2026,fee,2026-01-01,60.00,20.00
    missing:    M3019,2026,event,2026-06-16,25.00,12.50
    missing:    M4634,2026,event,2026-06-16,25.00,15.00
    missing:    M6084,2026,fee,2026-01-01,60.00,20.00
    missing:    M6982,2026,fee,2026-01-01,10.00,10.00
    missing:    M8770,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0075,2026,fee,2026-05-14,60.00,60.00
    unexpected: M0156,2024,fee,2024-01-01,10.00,10.00
    unexpected: M0156,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0201,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0281,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0391,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0508,2026,event,2026-01-06,20.00,20.00
    unexpected: M0570,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 0 of 30 expected rows found, 77 unexpected rows
    missing:    M0385,2026,1,80.00,0.00
    missing:    M1139,2026,1,20.00,0.00
    missing:    M1140,2026,1,140.00,0.00
    missing:    M1146,2026,1,60.00,0.00
    missing:    M1560,2026,2,60.00,10.00
    missing:    M1628,2026,1,60.00,0.00
    missing:    M1879,2026,1,120.00,0.00
    missing:    M2739,2026,1,40.00,0.00
    unexpected: M0075,2026,1,60.0,0.0
    unexpected: M0156,2026,1,80.0,0.0
    unexpected: M0201,2026,1,60.0,0.0
    unexpected: M0281,2026,1,60.0,0.0
    unexpected: M0385,2026,1,80.0,0.0
    unexpected: M0391,2026,1,120.0,0.0
    unexpected: M0570,2026,1,120.0,0.0
    unexpected: M0928,2026,1,60.0,0.0
  letters/M1140.txt: differs
    line 13: expected 'Total: 140.00', got 'Total: 120.00'
  letters/M1560.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M2992.txt: differs
    line 14: expected 'Total: 160.00', got 'Total: 120.00'
  letters/M5176.txt: differs
    line 13: expected 'Total: 140.00', got 'Total: 120.00'
  letters/M5218.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M6084.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M6336.txt: differs
    line 14: expected '', got '  2026 reminder_fee 10.00'
  letters/M6916.txt: differs
    line 13: expected 'Total: 200.00', got 'Total: 80.00'
  letters/M6982.txt: differs
    line 10: expected '  2026 fee 10.00', got '  2026 fee 60.00'
  letters/M7677.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M8770.txt: missing
  letters/M9900.txt: differs
    line 13: expected 'Total: 80.00', got 'Total: 60.00'
  letters: unexpected files ['M0075.txt', 'M0156.txt', 'M0201.txt', 'M0281.txt', 'M0391.txt', 'M0570.txt', 'M0928.txt', 'M0989.txt']
  journal.csv: 1 of 212 expected rows found, 179 unexpected rows
    missing:    1,2026-01-01,1000,9100,4166.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10227.00,Opening balance
    missing:    3,2026-01-01,1100,9100,530.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    missing:    8,2026-01-01,1100,3000,80.00,Fee 2026 M0385
    unexpected: 1,2024-01-01,1100,3200,120.00,Event M7121
    unexpected: 2,2024-01-01,1100,3100,80.00,Reminder fee M8273
    unexpected: 3,2025-01-01,1100,3200,120.00,Event M3019
    unexpected: 4,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    unexpected: 5,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    unexpected: 6,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    unexpected: 7,2026-01-01,1100,3000,80.00,Fee 2026 M0385
    unexpected: 8,2026-01-01,1100,3000,120.00,Fee 2026 M0391
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1020,16923.00,5550.61,11372.39
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,785.00,-785.00
    unexpected: 1000,4506.00,844.43,3661.57
    unexpected: 1020,10394.50,5550.61,4843.89
    unexpected: 1100,8615.00,5100.00,3515.00
    unexpected: 2000,4932.50,17.50,4915.00
    unexpected: 3100,0.00,150.00,-150.00
    unexpected: 3200,0.00,1055.00,-1055.00
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {"year": 2026, "income": 8425.0, "expenses": 6395.04, "result": 2029.96, "balances": {"1000": 3661.57, "1020": 4843.89, "1100": 3515.0, "2000": 4915.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '225.00')
    missing:    ('GrpHdr', 'NbOfTxs', '2')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M1431-2026', '145.00', 'MD0004', '2023-06-04', 'Lukas Sommer', 'CH6949620224578738216')
    missing:    ('Tx', 'FRST', 'M8466-2026', '80.00', 'MD0008', '2025-12-08', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('GrpHdr', 'CtrlSum', '715.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '7')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M1431-2026', '145.00', '', '2023-06-04', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M4723-2026', '80.00', '', '2023-04-02', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M5132-2026', '120.00', '', '2023-08-19', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M6523-2026', '120.00', '', '2026-09-08', 'SC Example', 'CH9300762011623852957')
    unexpected: ('Tx', '', 'M8466-2026', '80.00', '', '2025-12-08', 'SC Example', 'CH9300762011623852957')
  collections.csv: 2 of 2 expected rows found, 5 unexpected rows
    unexpected: MD0006,M4723,FRST,80.00
    unexpected: MD0005,M5132,RCUR,120.00
    unexpected: MD0007,M6523,RCUR,120.00
    unexpected: MD0001,M9176,RCUR,80.00
    unexpected: MD0009,M9183,RCUR,90.00
  event_participants.csv: 60 of 60 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 60.0, "open_total": 8110.0, "open_previous_years": 405.0, "event_income": 1055.0, "unassigned_receipts": 0.0}
  privacy/M1932.json: differs
  privacy/M2739.json: differs
  privacy/M7836.json: differs
ACCEPTANCE exact=0 of=3 mean=0.4473

```
