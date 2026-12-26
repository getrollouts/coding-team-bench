# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.5278

```
nd, 0 unexpected rows
    missing:    M0665,M7538,name_birth
  audit.csv: 11 of 13 expected rows found, 2 unexpected rows
    missing:    2026-12-02,P003,M9205,*,,deleted
    missing:    2026-12-06,P004,M2458,*,,deleted
    unexpected: 2026-12-10,M2458,M2458,*,,deleted
    unexpected: 2026-12-10,M9205,M9205,*,,deleted
  fees.csv: 97 of 98 expected rows found, 1 unexpected rows
    missing:    M6428,2026,adult,adult,60.00,60.00,0.00,100.00,20.00
    unexpected: M6428,2026,youth,adult,30.00,60.00,0.00,70.00,20.00
  allocations.csv: 77 of 103 expected rows found, 15 unexpected rows
    missing:    ,2026-01-01,M9162,R-47,2026,event,20.00
    missing:    B1032,2026-01-09,M5214,R-41,2026,fee,60.00
    missing:    B1032,2026-01-09,M5292,R-41,2026,fee,60.00
    missing:    B1022,2026-02-16,M4271,R-41,2026,fee,120.00
    missing:    B1022,2026-02-16,M4422,R-41,2026,fee,40.00
    missing:    B1015,2026-03-08,M2871,R-41,2026,fee,80.00
    missing:    B1015,2026-03-08,M2871,R-41,2026,event,20.00
    missing:    B1015,2026-03-08,M3011,R-41,2026,fee,60.00
    unexpected: B1032,2026-01-09,M4271,R-41,2026,fee,120.00
    unexpected: B1022,2026-02-16,M4271,R-41,2026,credit,100.00
    unexpected: B1022,2026-02-16,M4422,R-41,2026,fee,60.00
    unexpected: B1015,2026-03-08,M0673,R-41,2026,fee,40.00
    unexpected: B1015,2026-03-08,M0673,R-41,2026,event,20.00
    unexpected: B1015,2026-03-08,M0860,R-41,2026,fee,120.00
    unexpected: B1015,2026-03-08,M0860,R-41,2026,event,20.00
    unexpected: B1056,2026-04-03,M0137,R-45,2026,credit,185.00
  unmatched.csv: 7 of 8 expected rows found, 1 unexpected rows
    missing:    B1003,2026-07-07,80.00,Simon Bühler,Beitrag Simon Bühler,no_match
    unexpected: B1034,2026-06-01,60.00,Postfinance,Mitgliedschaft Laura Moer,no_match
  credits.csv: 0 of 8 expected rows found, 0 unexpected rows
    missing:    M0137,130.00
    missing:    M0239,200.00
    missing:    M0673,30.00
    missing:    M3328,50.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    missing:    M9162,10.00
    missing:    M9345,50.00
  owed.csv: 20 of 26 expected rows found, 15 unexpected rows
    missing:    M0665,105.00
    missing:    M3197,20.00
    missing:    M4422,20.00
    missing:    M6356,140.00
    missing:    M8405,20.00
    missing:    M9078,40.00
    unexpected: M0665,25.00
    unexpected: M2871,100.00
    unexpected: M3011,60.00
    unexpected: M3197,60.00
    unexpected: M5214,60.00
    unexpected: M5292,60.00
    unexpected: M5762,70.00
    unexpected: M8140,90.00
  open_items.csv: 26 of 33 expected rows found, 19 unexpected rows
    missing:    M0665,2026,fee,2026-01-01,80.00,80.00
    missing:    M3197,2026,fee,2026-01-01,60.00,20.00
    missing:    M4422,2026,fee,2026-01-01,60.00,20.00
    missing:    M6356,2026,fee,2026-01-01,120.00,120.00
    missing:    M6356,2026,event,2026-03-08,20.00,20.00
    missing:    M8405,2026,fee,2026-01-01,40.00,20.00
    missing:    M9078,2026,fee,2026-01-01,60.00,20.00
    unexpected: M2871,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2871,2026,event,2026-03-08,20.00,20.00
    unexpected: M3011,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3197,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5214,2026,fee,2026-11-08,60.00,60.00
    unexpected: M5292,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5762,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5762,2026,reminder_fee,2026-12-10,10.00,10.00
  reminders.csv: 11 of 17 expected rows found, 14 unexpected rows
    missing:    M0665,2026,1,105.00,0.00
    missing:    M3197,2026,1,20.00,0.00
    missing:    M4422,2026,1,20.00,0.00
    missing:    M6356,2026,1,140.00,0.00
    missing:    M8405,2026,1,20.00,0.00
    missing:    M9078,2026,1,40.00,0.00
    unexpected: M2871,2026,1,100.00,0.00
    unexpected: M3011,2026,1,60.00,0.00
    unexpected: M3197,2026,1,60.00,0.00
    unexpected: M3714,2026,1,120.00,0.00
    unexpected: M5292,2026,1,60.00,0.00
    unexpected: M5762,2026,2,60.00,10.00
    unexpected: M6544,2026,1,140.00,0.00
    unexpected: M8140,2026,2,80.00,10.00
  letters/M0064.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M0665.txt: missing
  letters/M1375.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M1451.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M2656.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M2858.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M3197.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M4167.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M4422.txt: missing
  letters/M4608.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M5322.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M6356.txt: missing
  letters/M7538.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M8405.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 40.00'
  letters/M9078.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M9670.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M9875.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters: unexpected files ['M2871.txt', 'M3011.txt', 'M3714.txt', 'M5292.txt', 'M5762.txt', 'M6544.txt', 'M8140.txt', 'M8225.txt']
  journal.csv: 0 of 198 expected rows found, 197 unexpected rows
    missing:    1,2026-01-01,1000,9100,4395.00,Opening balance
    missing:    2,2026-01-01,1020,9100,6318.00,Opening balance
    missing:    3,2026-01-01,1100,9100,440.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0064
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0137
    missing:    7,2026-01-01,1100,3000,80.00,Fee 2026 M0665
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0860
    unexpected: 1,,1020,1100,240.00,Payment B1028
    unexpected: 2,,1020,1100,120.00,Payment B1032
    unexpected: 3,,1020,1100,60.00,Payment B1039
    unexpected: 4,,1020,1100,320.00,Payment B1018
    unexpected: 5,,1020,1100,60.00,Payment B1038
    unexpected: 6,,1020,1100,160.00,Payment B1022
    unexpected: 7,,1020,1100,260.00,Payment B1009
    unexpected: 8,,1020,1100,60.00,Payment B1040
  trial_balance.csv: 5 of 13 expected rows found, 7 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1020,13868.00,3851.30,10016.70
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,7470.00,-7470.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
    unexpected: 1000,4395.00,2045.67,2349.33
    unexpected: 1020,13288.00,3851.30,9436.70
    unexpected: 1100,8850.00,6085.00,2765.00
    unexpected: 2000,230.00,1345.00,-1115.00
    unexpected: 3000,0.00,7730.00,-7730.00
    unexpected: 3100,0.00,50.00,-50.00
    unexpected: 3200,0.00,630.00,-630.00
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {"year": 2026, "income": 8410.0, "expenses": 5896.97, "result": 2513.03, "balances": {"1000": 2349.33, "1020": 9436.7, "1100": 2765.0, "2000": -1115.0, "2100": 0.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6544-2026', '140.00', 'MD0008', '2026-04-20', 'Rosa Ammann', 'CH7518854805218279385')
    missing:    ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '2026-06-21', 'Urs Weber', 'CH5503386270129657981')
    missing:    ('Tx', 'RCUR', 'M3779-2026', '25.00', 'MD0006', '2025-03-23', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M3714-2026', '120.00', 'MD0005', '2026-12-10', 'Urs Weber', 'CH5503386270129657981')
    unexpected: ('Tx', '', 'M3779-2026', '25.00', 'MD0006', '2026-12-10', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('Tx', '', 'M6544-2026', '140.00', 'MD0008', '2026-12-10', 'Rosa Ammann', 'CH7518854805218279385')
  event_participants.csv: 32 of 48 expected rows found, 0 unexpected rows
    missing:    E01,G0013,M3680,,cancelled,0.00
    missing:    E01,G0014,M9078,,cancelled,0.00
    missing:    E02,G0017,,Rosa Ammann,cancelled,0.00
    missing:    E02,G0022,M4271,,cancelled,0.00
    missing:    E02,G0028,M2057,,cancelled,0.00
    missing:    E02,G0019,M4422,,cancelled,0.00
    missing:    E03,G0035,M7393,,cancelled,0.00
    missing:    E03,G0042,M0137,,cancelled,0.00
  events_summary.csv: 0 of 4 expected rows found, 3 unexpected rows
    missing:    E01,Summer party,2026-03-22,13,12,0,180.00,50.00
    missing:    E02,Ski day,2026-03-08,13,11,0,180.00,50.00
    missing:    E03,Summer party,2026-02-25,11,9,0,100.00,90.00
    missing:    E04,General assembly dinner,2026-12-11,5,5,0,0.00,0.00
    unexpected: E01,Summer party,2026-03-22,13,12,0,0.00,0.00
    unexpected: E02,Ski day,2026-03-08,13,11,0,0.00,0.00
    unexpected: E03,Summer party,2026-02-25,11,9,0,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 31, "youth": 29, "student": 10, "pensioner": 23, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5330.0, "open_total": 2535.0, "open_previous_years": 100.0, "event_income": 630.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
    unexpected: P003,2026-12-02,M9205,delete,deleted
    unexpected: P004,2026-12-06,M2458,delete,deleted
SET ds66: NOT OK (0.536) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 74 of 82 expected rows found, 3 unexpected rows
    missing:    ,2026-01-01,M3019,R-47,2025,event,12.50
    missing:    ,2026-01-01,M5112,R-47,2024,fee,5.00
    missing:    B1039,2026-08-07,M5747,R-41,2026,fee,80.00
    missing:    B1039,2026-08-07,M5747,R-41,2026,credit,60.00
    missing:    B1039,2026-08-07,M5786,R-41,2026,fee,120.00
    missing:    B1059,2026-09-19,M9176,R-41,2026,fee,80.00
    missing:    B1059,2026-09-19,M9183,R-41,2025,fee,10.00
    missing:    B1059,2026-09-19,M9183,R-41,2026,fee,80.00
    unexpected: B1039,2026-08-07,M2739,R-41,2026,fee,40.00
    unexpected: B1039,2026-08-07,M2739,R-41,2026,credit,220.00
    unexpected: B1059,2026-09-19,M5563,R-41,2026,credit,170.00
  credits.csv: 0 of 6 expected rows found, 0 unexpected rows
    missing:    M3367,20.00
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    missing:    M8109,30.00
    missing:    M8273,25.00
  owed.csv: 39 of 40 expected rows found, 4 unexpected rows
    missing:    M2739,40.00
    unexpected: M5747,80.00
    unexpected: M5786,120.00
    unexpected: M9176,80.00
    unexpected: M9183,90.00
  open_items.csv: 55 of 56 expected rows found, 5 unexpected rows
    missing:    M2739,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5747,2026,fee,2026-01-01,80.00,80.00
    unexpected: M5786,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9176,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9183,2025,fee,2025-01-01,10.00,10.00
    unexpected: M9183,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 29 of 30 expected rows found, 6 unexpected rows
    missing:    M2739,2026,1,40.00,0.00
    unexpected: M1431,2026,1,145.00,0.00
    unexpected: M5747,2026,1,80.00,0.00
    unexpected: M5786,2026,1,120.00,0.00
    unexpected: M8466,2026,1,80.00,0.00
    unexpected: M9176,2026,1,80.00,0.00
    unexpected: M9183,2026,1,90.00,0.00
  letters/M0385.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M1139.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M1140.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M1146.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M1560.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M1628.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M1879.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M2739.txt: missing
  letters/M2861.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M2992.txt: differs
    line 17: expected '', got 'SC Example, treasurer'
  letters/M3299.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M4478.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M4818.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M5176.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M5218.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M5272.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M5444.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M6084.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M6336.txt: differs
    line 18: expected '', got 'SC Example, treasurer'
  letters/M6916.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M6982.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M7503.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M7510.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M7677.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters/M7751.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M7836.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M8562.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M8770.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M9537.txt: differs
    line 15: expected '', got 'SC Example, treasurer'
  letters/M9900.txt: differs
    line 16: expected '', got 'SC Example, treasurer'
  letters: unexpected files ['M1431.txt', 'M5747.txt', 'M5786.txt', 'M8466.txt', 'M9176.txt', 'M9183.txt']
  journal.csv: 0 of 212 expected rows found, 192 unexpected rows
    missing:    1,2026-01-01,1000,9100,4166.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10227.00,Opening balance
    missing:    3,2026-01-01,1100,9100,530.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    missing:    8,2026-01-01,1100,3000,80.00,Fee 2026 M0385
    unexpected: 1,,1020,1100,20.00,Payment B1027
    unexpected: 2,,1020,1100,120.00,Payment B1006
    unexpected: 3,,1020,1100,80.00,Payment B1032
    unexpected: 4,,1020,1100,60.00,Payment B1001
    unexpected: 5,,1020,1100,10.00,Payment B1058
    unexpected: 6,,1020,1100,60.00,Payment B1049
    unexpected: 7,,1020,1100,90.00,Payment B1019
    unexpected: 8,,1020,1100,80.00,Payment B1044
  trial_balance.csv: 5 of 13 expected rows found, 7 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1020,16923.00,5550.61,11372.39
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3000,0.00,7220.00,-7220.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,785.00,-785.00
    unexpected: 1000,4166.00,844.43,3321.57
    unexpected: 1020,15587.00,5550.61,10036.39
    unexpected: 1100,8805.00,4757.50,4047.50
    unexpected: 2000,17.50,637.50,-620.00
    unexpected: 3000,0.00,7430.00,-7430.00
    unexpected: 3100,0.00,130.00,-130.00
    unexpected: 3200,0.00,715.00,-715.00
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {"year": 2026, "income": 8275.0, "expenses": 6395.04, "result": 1879.96, "balances": {"1000": 3321.57, "1020": 10036.39, "1100": 4047.5, "2000": -620.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '225.00')
    missing:    ('GrpHdr', 'NbOfTxs', '2')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M1431-2026', '145.00', 'MD0004', '2023-06-04', 'Lukas Sommer', 'CH6949620224578738216')
    missing:    ('Tx', 'FRST', 'M8466-2026', '80.00', 'MD0008', '2025-12-08', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('GrpHdr', 'CtrlSum', '395.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M1431-2026', '145.00', 'MD0004', '2026-12-11', 'Lukas Sommer', 'CH6949620224578738216')
    unexpected: ('Tx', '', 'M8466-2026', '80.00', 'MD0008', '2026-12-11', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('Tx', '', 'M9176-2026', '80.00', 'MD0001', '2026-12-11', 'Tina Bühler', 'CH8945554455657865635')
    unexpected: ('Tx', '', 'M9183-2026', '90.00', 'MD0009', '2026-12-11', 'Andrea Bühler', 'CH7802427990259284573')
  collections.csv: 2 of 2 expected rows found, 2 unexpected rows
    unexpected: MD0001,M9176,RCUR,80.00
    unexpected: MD0009,M9183,RCUR,90.00
  event_participants.csv: 39 of 60 expected rows found, 0 unexpected rows
    missing:    E01,G0010,M3019,,cancelled,0.00
    missing:    E01,G0014,M4035,,cancelled,0.00
    missing:    E01,G0001,M1631,,cancelled,0.00
    missing:    E01,G0013,M7121,,cancelled,0.00
    missing:    E01,G0019,M5218,,cancelled,0.00
    missing:    E01,G0021,M6012,,cancelled,0.00
    missing:    E01,G0007,M1840,,cancelled,0.00
    missing:    E01,G0002,M1659,,cancelled,0.00
  events_summary.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    E01,General assembly dinner,2026-01-06,14,13,0,200.00,0.00
    missing:    E02,Summer party,2026-06-26,10,7,0,60.00,60.00
    missing:    E03,General assembly dinner,2026-06-16,12,10,0,175.00,90.00
    missing:    E04,Ski day,2026-11-26,6,6,3,40.00,160.00
    unexpected: E01,General assembly dinner,2026-01-06,14,13,0,0.00,0.00
    unexpected: E02,Summer party,2026-06-26,10,7,0,0.00,0.00
    unexpected: E03,General assembly dinner,2026-06-16,12,10,0,0.00,0.00
    unexpected: E04,Ski day,2026-11-26,6,6,3,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4250.0, "open_total": 3517.5, "open_previous_years": 130.0, "event_income": 715.0, "unassigned_receipts": 0.0}
  privacy/M1932.json: differs
  privacy/M2739.json: differs
  privacy/M7836.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5278

```
