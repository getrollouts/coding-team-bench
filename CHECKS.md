# Check (after 5 merges)

Acceptance: 0 of 3 data sets exact, mean 0.2879

```
SET ds44: NOT OK (0.273) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  fees.csv: 0 of 99 expected rows found, 0 unexpected rows
    missing:    M0089,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0111,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0145,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0153,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0240,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0477,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0574,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0620,2026,student,student,40.00,40.00,0.00,0.00,80.00
  allocations.csv: 0 of 108 expected rows found, 0 unexpected rows
    missing:    ,2026-01-01,M0477,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M0477,R-47,2026,event,35.00
    missing:    ,2026-01-01,M7099,R-47,2026,fee,30.00
    missing:    B1032,2026-01-02,M5168,R-40,2026,fee,50.00
    missing:    B1027,2026-01-06,M4555,R-40,2026,fee,80.00
    missing:    B1063,2026-01-10,M9667,R-40,2026,fee,80.00
    missing:    B1060,2026-01-11,M8900,R-42,2025,fee,10.00
    missing:    B1060,2026-01-11,M8900,R-42,2026,fee,120.00
  unmatched.csv: 0 of 11 expected rows found, 0 unexpected rows
    missing:    B1028,2026-01-23,160.00,Stefan Keller,Kelller Stefan Jahresbeitrag,no_match
    missing:    B1033,2026-01-25,80.00,A. Muster,Beitrag,no_match
    missing:    B1031,2026-03-25,70.00,A. Muster,Beitrag,no_match
    missing:    B1057,2026-05-05,80.00,Nina Bühler,Beitrag Nina Buuhler,no_match
    missing:    B1068,2026-05-05,15.00,Spende,Danke,no_match
    missing:    B1069,2026-05-05,15.00,Spende,Danke,no_match
    missing:    B1026,2026-05-10,40.00,Nina Roth,Mitgliedschaft Nina Roth,no_match
    missing:    B1030,2026-05-19,120.00,Online Payment,Jahresbeitrag,no_match
  credits.csv: 0 of 8 expected rows found, 0 unexpected rows
    missing:    M0477,165.00
    missing:    M0574,20.00
    missing:    M0787,120.00
    missing:    M0807,20.00
    missing:    M1828,10.00
    missing:    M4424,20.00
    missing:    M7921,10.00
    missing:    M8417,20.00
  owed.csv: 0 of 32 expected rows found, 0 unexpected rows
    missing:    M0145,20.00
    missing:    M0240,20.00
    missing:    M1206,80.00
    missing:    M1765,70.00
    missing:    M2606,20.00
    missing:    M3157,45.00
    missing:    M3262,10.00
    missing:    M3822,35.00
  open_items.csv: 0 of 46 expected rows found, 0 unexpected rows
    missing:    M0145,2026,fee,2026-01-01,60.00,20.00
    missing:    M0240,2026,fee,2026-01-01,80.00,20.00
    missing:    M1206,2026,fee,2026-01-01,80.00,80.00
    missing:    M1765,2026,fee,2026-01-01,50.00,50.00
    missing:    M1765,2026,event,2026-05-04,20.00,20.00
    missing:    M2606,2026,event,2026-10-06,20.00,20.00
    missing:    M3157,2026,fee,2026-01-01,60.00,25.00
    missing:    M3157,2026,event,2026-05-04,20.00,20.00
  reminders.csv: 0 of 18 expected rows found, 0 unexpected rows
    missing:    M0145,2026,1,20.00,0.00
    missing:    M0240,2026,1,20.00,0.00
    missing:    M1206,2026,1,80.00,0.00
    missing:    M1765,2026,1,70.00,0.00
    missing:    M3157,2026,1,45.00,0.00
    missing:    M3262,2026,1,10.00,0.00
    missing:    M3822,2026,1,35.00,0.00
    missing:    M4233,2026,1,160.00,0.00
  letters/M0145.txt: missing
  letters/M0240.txt: missing
  letters/M1206.txt: missing
  letters/M1765.txt: missing
  letters/M3157.txt: missing
  letters/M3262.txt: missing
  letters/M3822.txt: missing
  letters/M4233.txt: missing
  letters/M4488.txt: missing
  letters/M4578.txt: missing
  letters/M4745.txt: missing
  letters/M4812.txt: missing
  letters/M5344.txt: missing
  letters/M6219.txt: missing
  letters/M7132.txt: missing
  letters/M8581.txt: missing
  letters/M9318.txt: missing
  letters/M9504.txt: missing
  journal.csv: 0 of 225 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,4819.00,Opening balance
    missing:    2,2026-01-01,1020,9100,13136.00,Opening balance
    missing:    3,2026-01-01,1100,9100,420.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0089
    missing:    6,2026-01-01,1100,3000,80.00,Fee 2026 M0111
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0145
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0153
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,5019.00,856.48,4162.52
    missing:    1020,21166.00,5154.92,16011.08
    missing:    1100,9150.00,7035.00,2115.00
    missing:    2000,145.00,530.00,-385.00
    missing:    2100,0.00,840.00,-840.00
    missing:    3000,0.00,7920.00,-7920.00
    missing:    3100,0.00,40.00,-40.00
    missing:    3200,0.00,970.00,-970.00
  closing.json: expected {"year": 2026, "income": 8930.0, "expenses": 6011.4, "result": 2918.6, "balances": {"1000": 4162.52, "1020": 16011.08, "1100": 2115.0, "2000": -385.0, "2100": -840.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 36, "youth": 26, "student": 10, "pensioner": 22, "honorary": 0}, "joined_in_year": 13, "left_in_year": 3, "fees_billed": 7920.0, "fees_collected": 6415.0, "open_total": 2115.0, "open_previous_years": 180.0, "event_income": 970.0, "unassigned_receipts": 840.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P004,2026-11-01,M5668,access,done
    missing:    P002,2026-11-04,M6219,access,done
    missing:    P001,2026-11-13,M8880,access,done
    missing:    P003,2026-11-14,M4745,access,done
  privacy/M4745.json: missing
  privacy/M5668.json: missing
  privacy/M6219.json: missing
  privacy/M8880.json: missing
SET ds55: NOT OK (0.318) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv
  fees.csv: 0 of 98 expected rows found, 0 unexpected rows
    missing:    M0064,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0137,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0665,2026,student,student,40.00,40.00,0.00,0.00,80.00
    missing:    M0673,2026,,student,0.00,40.00,0.00,0.00,40.00
    missing:    M0860,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0919,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0936,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M1124,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
  allocations.csv: 0 of 103 expected rows found, 0 unexpected rows
    missing:    ,2026-01-01,M9162,R-47,2026,event,20.00
    missing:    B1028,2026-01-09,M4960,R-40,2025,fee,120.00
    missing:    B1028,2026-01-09,M4960,R-40,2026,fee,120.00
    missing:    B1032,2026-01-09,M5214,R-41,2026,fee,60.00
    missing:    B1032,2026-01-09,M5292,R-41,2026,fee,60.00
    missing:    B1039,2026-01-23,M6648,R-40,2026,fee,60.00
    missing:    B1018,2026-02-04,M3363,R-41,2026,fee,80.00
    missing:    B1018,2026-02-04,M3431,R-41,2026,fee,120.00
  unmatched.csv: 0 of 8 expected rows found, 0 unexpected rows
    missing:    B1045,2026-02-21,80.00,Unbekannt,Beitrag,no_match
    missing:    B1057,2026-05-05,100.00,Spende,Danke,no_match
    missing:    B1058,2026-05-05,100.00,Spende,Danke,no_match
    missing:    B1008,2026-06-07,120.00,Unbekannt,Beitrag,no_match
    missing:    B1003,2026-07-07,80.00,Simon Bühler,Beitrag Simon Bühler,no_match
    missing:    B1024,2026-08-16,30.00,Unbekannt,Beitrag,no_match
    missing:    B1014,2026-09-15,60.00,A. Muster,Beitrag,no_match
    missing:    B1025,2026-09-15,30.00,Unbekannt,Beitrag,no_match
  credits.csv: 0 of 8 expected rows found, 0 unexpected rows
    missing:    M0137,130.00
    missing:    M0239,200.00
    missing:    M0673,30.00
    missing:    M3328,50.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    missing:    M9162,10.00
    missing:    M9345,50.00
  owed.csv: 0 of 26 expected rows found, 0 unexpected rows
    missing:    M0064,120.00
    missing:    M0665,105.00
    missing:    M1375,120.00
    missing:    M1451,120.00
    missing:    M2656,80.00
    missing:    M2689,80.00
    missing:    M2858,60.00
    missing:    M3197,20.00
  open_items.csv: 0 of 33 expected rows found, 0 unexpected rows
    missing:    M0064,2026,fee,2026-01-01,120.00,120.00
    missing:    M0665,2026,fee,2026-01-01,80.00,80.00
    missing:    M0665,2026,event,2026-02-25,25.00,25.00
    missing:    M1375,2026,fee,2026-01-01,120.00,120.00
    missing:    M1451,2026,fee,2026-01-01,120.00,120.00
    missing:    M2656,2026,fee,2026-01-01,80.00,80.00
    missing:    M2689,2026,fee,2026-04-09,80.00,80.00
    missing:    M2858,2026,fee,2026-01-01,60.00,60.00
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
  journal.csv: 0 of 198 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,4395.00,Opening balance
    missing:    2,2026-01-01,1020,9100,6318.00,Opening balance
    missing:    3,2026-01-01,1100,9100,440.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0064
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0137
    missing:    7,2026-01-01,1100,3000,80.00,Fee 2026 M0665
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0860
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1020,13868.00,3851.30,10016.70
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3000,0.00,7470.00,-7470.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-11-25,M6204,delete,refused_member_active
    missing:    P002,2026-12-01,M9827,delete,refused_member_active
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
SET ds66: NOT OK (0.273) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  fees.csv: 0 of 97 expected rows found, 0 unexpected rows
    missing:    M0075,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0156,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0201,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0281,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0283,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M0385,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0391,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0570,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
  allocations.csv: 0 of 82 expected rows found, 0 unexpected rows
    missing:    ,2026-01-01,M3019,R-47,2025,event,12.50
    missing:    ,2026-01-01,M5112,R-47,2024,fee,5.00
    missing:    B1027,2026-01-02,M3580,R-43,2026,fee,20.00
    missing:    B1006,2026-01-08,M0391,R-40,2026,fee,120.00
    missing:    B1032,2026-01-09,M4951,R-43,2026,fee,80.00
    missing:    B1001,2026-01-13,M0075,R-43,2026,fee,60.00
    missing:    B1058,2026-02-07,M9030,R-43,2025,fee,10.00
    missing:    B1049,2026-02-11,M7303,R-43,2026,fee,60.00
  unmatched.csv: 0 of 19 expected rows found, 0 unexpected rows
    missing:    B1028,2026-01-08,80.00,Online Payment,Jahresbeitrag,no_match
    missing:    B1008,2026-01-27,120.00,A. Muster,Beitrag,no_match
    missing:    B1043,2026-02-07,80.00,A. Muster,Beitrag,no_match
    missing:    B1021,2026-02-18,50.00,Unbekannt,Beitrag,no_match
    missing:    B1057,2026-02-18,80.00,Zoe Keller,Beitrag Zoe Keler,no_match
    missing:    B1011,2026-03-05,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
    missing:    B1036,2026-03-20,20.00,Postfinance,Mitgliedschaft Yannick Smomer,no_match
    missing:    B1012,2026-04-04,55.00,Hans Sommer,Mitgliedschaft Hans Sommmer,no_match
  credits.csv: 0 of 6 expected rows found, 0 unexpected rows
    missing:    M3367,20.00
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    missing:    M8109,30.00
    missing:    M8273,25.00
  owed.csv: 0 of 40 expected rows found, 0 unexpected rows
    missing:    M0156,20.00
    missing:    M0385,80.00
    missing:    M1139,20.00
    missing:    M1140,140.00
    missing:    M1146,60.00
    missing:    M1431,145.00
    missing:    M1560,70.00
    missing:    M1628,60.00
  open_items.csv: 0 of 56 expected rows found, 0 unexpected rows
    missing:    M0156,2026,event,2026-01-06,20.00,20.00
    missing:    M0385,2026,fee,2026-01-01,80.00,80.00
    missing:    M1139,2026,fee,2026-01-01,60.00,20.00
    missing:    M1140,2026,fee,2026-01-01,120.00,120.00
    missing:    M1140,2026,event,2026-01-06,20.00,20.00
    missing:    M1146,2026,fee,2026-01-01,60.00,60.00
    missing:    M1431,2026,fee,2026-01-01,120.00,120.00
    missing:    M1431,2026,event,2026-06-16,25.00,25.00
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
  journal.csv: 0 of 212 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,4166.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10227.00,Opening balance
    missing:    3,2026-01-01,1100,9100,530.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    missing:    8,2026-01-01,1100,3000,80.00,Fee 2026 M0385
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1020,16923.00,5550.61,11372.39
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3000,0.00,7220.00,-7220.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,785.00,-785.00
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-11-22,M1932,access,done
    missing:    P002,2026-11-27,M1628,delete,refused_member_active
    missing:    P003,2026-11-30,M7836,access,done
    missing:    P004,2026-12-01,M2739,access,done
  privacy/M1932.json: missing
  privacy/M2739.json: missing
  privacy/M7836.json: missing
ACCEPTANCE exact=0 of=3 mean=0.2879

```
