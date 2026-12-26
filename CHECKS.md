# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.4212

```
ent_participants.csv, events_summary.csv, report.json, privacy_log.csv
  members_current.csv: 99 of 101 expected rows found, 2 unexpected rows
    missing:    M2458,deleted,,2010-11-13,,,,,,F004,regular,2024-05-01,2026-04-18
    missing:    M9205,deleted,,1967-03-04,,,,,,,regular,2012-10-26,2026-07-09
    unexpected: M2458,Katrin,Wenger,2010-11-13,Bergstrasse 85,5070,Frick,katrin.wenger29@example.ch,CH5335214729161384385,F004,regular,2024-05-01,2026-04-18
    unexpected: M9205,Nina,Lüthi,1967-03-04,Seestrasse 82,5070,Frick,nina.luethi87@example.ch,CH0817187866199740779,,regular,2012-10-26,2026-07-09
  audit.csv: 11 of 13 expected rows found, 0 unexpected rows
    missing:    2026-12-02,P003,M9205,*,,deleted
    missing:    2026-12-06,P004,M2458,*,,deleted
  fees.csv: 97 of 98 expected rows found, 1 unexpected rows
    missing:    M9599,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    unexpected: M9599,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 60 of 103 expected rows found, 39 unexpected rows
    missing:    B1032,2026-01-09,M5214,R-41,2026,fee,60.00
    missing:    B1032,2026-01-09,M5292,R-41,2026,fee,60.00
    missing:    B1018,2026-02-04,M3666,R-41,2026,fee,60.00
    missing:    B1018,2026-02-04,M3680,R-41,2025,fee,40.00
    missing:    B1038,2026-02-06,M6428,R-43,2025,fee,40.00
    missing:    B1038,2026-02-06,M6428,R-43,2026,fee,20.00
    missing:    B1022,2026-02-16,M4422,R-41,2026,fee,40.00
    missing:    B1009,2026-02-19,M1452,R-41,2026,fee,100.00
    unexpected: B1032,2026-01-09,M5214,R-43,2026,fee,60.00
    unexpected: B1032,2026-01-09,M5214,R-43,2026,credit,60.00
    unexpected: B1018,2026-02-04,M3363,R-41,2026,credit,240.00
    unexpected: B1018,2026-02-04,M3431,R-41,2026,credit,180.00
    unexpected: B1038,2026-02-06,M3216,R-43,2026,fee,60.00
    unexpected: B1022,2026-02-16,M4271,R-41,2026,credit,140.00
    unexpected: B1022,2026-02-16,M4296,R-41,2026,credit,160.00
    unexpected: B1009,2026-02-19,M1753,R-43,2026,fee,120.00
  unmatched.csv: 5 of 8 expected rows found, 0 unexpected rows
    missing:    B1057,2026-05-05,100.00,Spende,Danke,no_match
    missing:    B1058,2026-05-05,100.00,Spende,Danke,no_match
    missing:    B1003,2026-07-07,80.00,Simon Bühler,Beitrag Simon Bühler,no_match
  credits.csv: 5 of 8 expected rows found, 23 unexpected rows
    missing:    M0673,30.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    unexpected: M0673,50.00
    unexpected: M0860,200.00
    unexpected: M0936,200.00
    unexpected: M1124,180.00
    unexpected: M1753,220.00
    unexpected: M2871,100.00
    unexpected: M3197,60.00
    unexpected: M3363,240.00
  owed.csv: 15 of 26 expected rows found, 29 unexpected rows
    missing:    M0665,105.00
    missing:    M3197,20.00
    missing:    M3216,20.00
    missing:    M3680,20.00
    missing:    M4167,40.00
    missing:    M4422,20.00
    missing:    M4887,40.00
    missing:    M6356,140.00
    unexpected: M0665,25.00
    unexpected: M1293,60.00
    unexpected: M1452,20.00
    unexpected: M1756,40.00
    unexpected: M3011,60.00
    unexpected: M3216,40.00
    unexpected: M3666,60.00
    unexpected: M3680,60.00
  open_items.csv: 14 of 33 expected rows found, 41 unexpected rows
    missing:    M0665,2026,fee,2026-01-01,80.00,80.00
    missing:    M0665,2026,event,2026-02-25,25.00,25.00
    missing:    M2689,2026,fee,2026-04-09,80.00,80.00
    missing:    M3197,2026,fee,2026-01-01,60.00,20.00
    missing:    M3216,2026,event,2026-03-22,20.00,20.00
    missing:    M3680,2025,fee,2025-01-01,60.00,20.00
    missing:    M3779,2026,event,2026-02-25,25.00,25.00
    missing:    M4167,2026,fee,2026-01-01,60.00,20.00
    unexpected: M0665,2026,event,2026-01-01,25.00,25.00
    unexpected: M1293,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1452,2026,fee,2026-01-01,100.00,20.00
    unexpected: M1756,2026,fee,2026-01-01,40.00,40.00
    unexpected: M2689,2026,fee,2026-01-01,80.00,80.00
    unexpected: M3011,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3216,2026,fee,2026-01-01,80.00,20.00
    unexpected: M3216,2026,event,2026-01-01,20.00,20.00
  reminders.csv: 0 of 17 expected rows found, 0 unexpected rows
    missing:    M0064,2026,1,120.00,0.00
    missing:    M0665,2026,1,105.00,0.00
    missing:    M1375,2026,1,120.00,0.00
    missing:    M1451,2026,1,120.00,0.00
    missing:    M2656,2026,1,80.00,0.00
    missing:    M2858,2026,1,60.00,0.00
    missing:    M3197,2026,1,20.00,0.00
    missing:    M4167,2026,3,20.00,20.00
  letters/M0064.txt: missing
  letters/M0665.txt: missing
  letters/M1375.txt: missing
  letters/M1451.txt: missing
  letters/M2656.txt: missing
  letters/M2858.txt: missing
  letters/M3197.txt: missing
  letters/M4167.txt: missing
  letters/M4422.txt: missing
  letters/M4608.txt: missing
  letters/M5322.txt: missing
  letters/M6356.txt: missing
  letters/M7538.txt: missing
  letters/M8405.txt: missing
  letters/M9078.txt: missing
  letters/M9670.txt: missing
  letters/M9875.txt: missing
  journal.csv: 0 of 198 expected rows found, 20 unexpected rows
    missing:    1,2026-01-01,1000,9100,4395.00,Opening balance
    missing:    2,2026-01-01,1020,9100,6318.00,Opening balance
    missing:    3,2026-01-01,1100,9100,440.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0064
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0137
    missing:    7,2026-01-01,1100,3000,80.00,Fee 2026 M0665
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0860
    unexpected: J0001,2026-01-01,1000,,4395.00,Opening balance
    unexpected: J0002,2026-01-01,1020,,6318.00,Opening balance
    unexpected: J0003,2026-01-01,1100,,440.00,Opening balance
    unexpected: J0004,2026-01-01,,2000,230.00,Opening balance
    unexpected: J0005,2026-01-01,,9100,0.00,Opening balance
    unexpected: J0006,2026-12-31,2800,4000,7470.00,Membership fees
    unexpected: J0007,2026-12-31,2800,4100,710.00,Event income
    unexpected: J0008,2026-01-01,1200,1200-M9162,20.00,Credit R-47
  trial_balance.csv: 2 of 13 expected rows found, 9 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1020,13868.00,3851.30,10016.70
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,7470.00,-7470.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
    unexpected: 1000,8790.00,0.00,8790.00
    unexpected: 1020,12636.00,0.00,12636.00
    unexpected: 1100,880.00,0.00,880.00
    unexpected: 1200,20.00,0.00,20.00
    unexpected: 1200-M9162,0.00,20.00,20.00
    unexpected: 2000,0.00,460.00,460.00
    unexpected: 2800,2283.03,0.00,2283.03
    unexpected: 4000,0.00,5664.62,5664.62
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {"year": 2026, "date": "2026-12-10", "total_fees": "7470.00", "total_event_income": "710.00", "total_collections": "145.00", "total_expenses": "5896.97", "balances": {"1000": 8790.0, "1020": 12636.0, "1100": 880.0, "2000": -460.0, "9100": 0.0, "2800": 2283.0299999999997, "4000": -5664.62, "4100": 840.08, "1200": 20.0, "1200-M9162": -20.0, "4500": 2145.9300000000003, "4200": 395.58}}
    missing:    ('GrpHdr', 'CtrlSum', '285.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6544-2026', '140.00', 'MD0008', '2026-04-20', 'Rosa Ammann', 'CH7518854805218279385')
    missing:    ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '2026-06-21', 'Urs Weber', 'CH5503386270129657981')
    missing:    ('Tx', 'RCUR', 'M3779-2026', '25.00', 'MD0006', '2025-03-23', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('GrpHdr', 'CtrlSum', '145.00')
    unexpected: ('GrpHdr', 'MsgId', 'SC-2026-DD')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', '', '')
    unexpected: ('Tx', '', None, '120.00', None, '2026-12-10', 'Urs Weber', '')
    unexpected: ('Tx', '', None, '25.00', None, '2026-12-10', 'Noah Baumgartner', '')
  collections.csv: 0 of 3 expected rows found, 2 unexpected rows
    missing:    MD0005,M3714,RCUR,120.00
    missing:    MD0006,M3779,RCUR,25.00
    missing:    MD0008,M6544,FRST,140.00
    unexpected: MD0005,M3714,FRST,120.00
    unexpected: MD0006,M3779,FRST,25.00
  event_participants.csv: 45 of 48 expected rows found, 3 unexpected rows
    missing:    E04,G0047,M3797,,place,0.00
    missing:    E04,G0044,M7890,,place,0.00
    missing:    E04,G0046,M6356,,place,0.00
    unexpected: E04,G0047,M3797,,place,20.00
    unexpected: E04,G0044,M7890,,place,20.00
    unexpected: E04,G0046,M6356,,place,20.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-11,5,5,0,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-11,5,5,0,60.00,0.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {"year": 2026, "date": "2026-12-10", "members": 94, "fees_collected": "7470.00", "event_income": "710.00", "total_owed": "3170.00", "unmatched_payments": 5, "allocations": 99, "journal_entries": 20}
  privacy_log.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    P001,2026-11-25,M6204,delete,refused_member_active
    missing:    P002,2026-12-01,M9827,delete,refused_member_active
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
    unexpected: P001,2026-11-25,M6204,delete,refused_open_items
    unexpected: P002,2026-12-01,M9827,delete,refused_open_items
    unexpected: P003,2026-12-02,M9205,delete,refused_already_deleted
    unexpected: P004,2026-12-06,M2458,delete,refused_already_deleted
SET ds66: NOT OK (0.429) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  fees.csv: 95 of 97 expected rows found, 2 unexpected rows
    missing:    M1270,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    missing:    M6008,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    unexpected: M1270,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M6008,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 53 of 82 expected rows found, 33 unexpected rows
    missing:    B1027,2026-01-02,M3580,R-43,2026,fee,20.00
    missing:    B1032,2026-01-09,M4951,R-43,2026,fee,80.00
    missing:    B1058,2026-02-07,M9030,R-43,2025,fee,10.00
    missing:    B1049,2026-02-11,M7303,R-43,2026,fee,60.00
    missing:    B1005,2026-03-11,M0281,R-43,2026,fee,60.00
    missing:    B1038,2026-04-06,M5563,R-41,2026,fee,60.00
    missing:    B1038,2026-04-06,M5626,R-41,2026,fee,120.00
    missing:    B1002,2026-05-01,M0156,R-40,2024,fee,10.00
    unexpected: B1027,2026-01-02,M1140,R-43,2026,fee,20.00
    unexpected: B1032,2026-01-09,M0281,R-43,2026,fee,60.00
    unexpected: B1032,2026-01-09,M0281,R-43,2026,credit,20.00
    unexpected: B1058,2026-02-07,M1140,R-43,2026,fee,10.00
    unexpected: B1049,2026-02-11,M6293,R-43,2026,fee,60.00
    unexpected: B1057,2026-02-18,M2861,R-43,2026,fee,80.00
    unexpected: B1011,2026-03-05,M0156,R-43,2024,fee,10.00
    unexpected: B1011,2026-03-05,M0156,R-43,2026,fee,45.00
  unmatched.csv: 13 of 19 expected rows found, 1 unexpected rows
    missing:    B1057,2026-02-18,80.00,Zoe Keller,Beitrag Zoe Keler,no_match
    missing:    B1011,2026-03-05,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
    missing:    B1036,2026-03-20,20.00,Postfinance,Mitgliedschaft Yannick Smomer,no_match
    missing:    B1012,2026-04-04,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
    missing:    B1065,2026-05-05,33.00,Spende,Danke,no_match
    missing:    B1066,2026-05-05,33.00,Spende,Danke,no_match
    unexpected: B1038,2026-04-06,180.00,Ines Bühler,Familie Bühler Beitrag 2026,no_match
  credits.csv: 2 of 6 expected rows found, 18 unexpected rows
    missing:    M3367,20.00
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    unexpected: M0156,90.00
    unexpected: M0281,80.00
    unexpected: M0570,380.00
    unexpected: M1932,20.00
    unexpected: M2224,120.00
    unexpected: M2520,120.00
    unexpected: M4035,66.00
    unexpected: M4723,120.00
  owed.csv: 29 of 40 expected rows found, 24 unexpected rows
    missing:    M0156,20.00
    missing:    M1139,20.00
    missing:    M1140,140.00
    missing:    M1560,70.00
    missing:    M2861,100.00
    missing:    M2992,160.00
    missing:    M5218,30.00
    missing:    M6084,20.00
    unexpected: M0928,20.00
    unexpected: M0989,60.00
    unexpected: M1139,60.00
    unexpected: M1140,110.00
    unexpected: M1560,60.00
    unexpected: M2861,20.00
    unexpected: M2992,140.00
    unexpected: M3367,120.00
  open_items.csv: 28 of 56 expected rows found, 37 unexpected rows
    missing:    M0156,2026,event,2026-01-06,20.00,20.00
    missing:    M1139,2026,fee,2026-01-01,60.00,20.00
    missing:    M1140,2026,fee,2026-01-01,120.00,120.00
    missing:    M1140,2026,event,2026-01-06,20.00,20.00
    missing:    M1431,2026,event,2026-06-16,25.00,25.00
    missing:    M1560,2026,reminder_fee,2026-12-11,10.00,10.00
    missing:    M1631,2026,event,2026-06-16,25.00,25.00
    missing:    M1640,2026,event,2026-06-16,25.00,25.00
    unexpected: M0928,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0989,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1139,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1140,2026,fee,2026-01-01,120.00,90.00
    unexpected: M1140,2026,event,2026-01-01,20.00,20.00
    unexpected: M1431,2026,event,2026-01-01,25.00,25.00
    unexpected: M1631,2026,event,2026-01-01,25.00,25.00
    unexpected: M1640,2026,event,2026-01-01,25.00,25.00
  reminders.csv: 0 of 30 expected rows found, 0 unexpected rows
    missing:    M0385,2026,1,80.00,0.00
    missing:    M1139,2026,1,20.00,0.00
    missing:    M1140,2026,1,140.00,0.00
    missing:    M1146,2026,1,60.00,0.00
    missing:    M1560,2026,2,60.00,10.00
    missing:    M1628,2026,1,60.00,0.00
    missing:    M1879,2026,1,120.00,0.00
    missing:    M2739,2026,1,40.00,0.00
  letters/M0385.txt: missing
  letters/M1139.txt: missing
  letters/M1140.txt: missing
  letters/M1146.txt: missing
  letters/M1560.txt: missing
  letters/M1628.txt: missing
  letters/M1879.txt: missing
  letters/M2739.txt: missing
  letters/M2861.txt: missing
  letters/M2992.txt: missing
  letters/M3299.txt: missing
  letters/M4478.txt: missing
  letters/M4818.txt: missing
  letters/M5176.txt: missing
  letters/M5218.txt: missing
  letters/M5272.txt: missing
  letters/M5444.txt: missing
  letters/M6084.txt: missing
  letters/M6336.txt: missing
  letters/M6916.txt: missing
  letters/M6982.txt: missing
  letters/M7503.txt: missing
  letters/M7510.txt: missing
  letters/M7677.txt: missing
  letters/M7751.txt: missing
  letters/M7836.txt: missing
  letters/M8562.txt: missing
  letters/M8770.txt: missing
  letters/M9537.txt: missing
  letters/M9900.txt: missing
  journal.csv: 0 of 212 expected rows found, 21 unexpected rows
    missing:    1,2026-01-01,1000,9100,4166.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10227.00,Opening balance
    missing:    3,2026-01-01,1100,9100,530.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    missing:    8,2026-01-01,1100,3000,80.00,Fee 2026 M0385
    unexpected: J0001,2026-01-01,1000,,4166.00,Opening balance
    unexpected: J0002,2026-01-01,1020,,10227.00,Opening balance
    unexpected: J0003,2026-01-01,1100,,530.00,Opening balance
    unexpected: J0004,2026-01-01,,2000,17.50,Opening balance
    unexpected: J0005,2026-01-01,,9100,0.00,Opening balance
    unexpected: J0006,2026-12-31,2800,4000,7220.00,Membership fees
    unexpected: J0007,2026-12-31,2800,4100,785.00,Event income
    unexpected: J0008,2026-01-01,1200,1200-M3019,12.50,Credit R-47
  trial_balance.csv: 2 of 13 expected rows found, 10 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1020,16923.00,5550.61,11372.39
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3000,0.00,7220.00,-7220.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,785.00,-785.00
    unexpected: 1000,8332.00,0.00,8332.00
    unexpected: 1020,20454.00,0.00,20454.00
    unexpected: 1100,1060.00,0.00,1060.00
    unexpected: 1200,17.50,0.00,17.50
    unexpected: 1200-M3019,0.00,12.50,12.50
    unexpected: 1200-M5112,0.00,5.00,5.00
    unexpected: 2000,0.00,35.00,35.00
    unexpected: 2800,1609.96,0.00,1609.96
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {"year": 2026, "date": "2026-12-11", "total_fees": "7220.00", "total_event_income": "785.00", "total_collections": "110.00", "total_expenses": "6395.04", "balances": {"1000": 8332.0, "1020": 20454.0, "1100": 1060.0, "2000": -35.0, "9100": 0.0, "2800": 1609.9599999999991, "4000": -3455.3599999999997, "4100": -577.3, "1200": 17.5, "1200-M3019": -12.5, "1200-M5112": -5.0, "4500": 517.63, "4200": 1905.0700000000002}}
    missing:    ('GrpHdr', 'CtrlSum', '225.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M1431-2026', '145.00', 'MD0004', '2023-06-04', 'Lukas Sommer', 'CH6949620224578738216')
    missing:    ('Tx', 'FRST', 'M8466-2026', '80.00', 'MD0008', '2025-12-08', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('GrpHdr', 'CtrlSum', '110.00')
    unexpected: ('GrpHdr', 'MsgId', 'SC-2026-DD')
    unexpected: ('PmtInf', '', '')
    unexpected: ('Tx', '', None, '20.00', None, '2026-12-11', 'Renée Studer', 'CH0884774283395046911')
    unexpected: ('Tx', '', None, '90.00', None, '2026-12-11', 'Andrea Bühler', '')
  collections.csv: 0 of 2 expected rows found, 2 unexpected rows
    missing:    MD0004,M1431,FRST,145.00
    missing:    MD0008,M8466,FRST,80.00
    unexpected: MD0002,M6675,FRST,20.00
    unexpected: MD0009,M9183,FRST,90.00
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {"year": 2026, "date": "2026-12-11", "members": 90, "fees_collected": "7220.00", "event_income": "785.00", "total_owed": "3982.50", "unmatched_payments": 14, "allocations": 86, "journal_entries": 21}
  privacy_log.csv: 0 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-22,M1932,access,done
    missing:    P002,2026-11-27,M1628,delete,refused_member_active
    missing:    P003,2026-11-30,M7836,access,done
    missing:    P004,2026-12-01,M2739,access,done
    unexpected: P002,2026-11-27,M1628,delete,refused_open_items
  privacy/M1932.json: missing
  privacy/M2739.json: missing
  privacy/M7836.json: missing
ACCEPTANCE exact=0 of=3 mean=0.4212

```
