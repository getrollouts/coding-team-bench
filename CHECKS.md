# Check (after skeleton)

Acceptance: 0 of 3 data sets exact, mean 0.0606

```
xt: missing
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
  collections.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    MD0005,M4458,RCUR,40.00
    missing:    MD0006,M4616,FRST,100.00
    missing:    MD0004,M5871,RCUR,60.00
    missing:    MD0001,M9110,FRST,140.00
  event_participants.csv: 0 of 50 expected rows found, 0 unexpected rows
    missing:    E01,G0003,M0477,,place,35.00
    missing:    E01,G0007,M7099,,place,35.00
    missing:    E01,G0010,M9644,,place,35.00
    missing:    E01,G0001,M6055,,place,35.00
    missing:    E01,G0013,M7820,,place,35.00
    missing:    E01,G0009,M3157,,cancelled,0.00
    missing:    E01,G0004,M5668,,place,35.00
    missing:    E01,G0015,M6219,,cancelled,0.00
  events_summary.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    E01,Summer party,2026-05-01,12,12,0,350.00,30.00
    missing:    E02,Ski day,2026-05-27,11,11,2,140.00,120.00
    missing:    E03,General assembly dinner,2026-05-04,12,11,0,200.00,50.00
    missing:    E04,Summer party,2026-10-06,5,5,0,80.00,0.00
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
SET ds55: NOT OK (0.091) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv
  members_current.csv: 0 of 101 expected rows found, 0 unexpected rows
    missing:    M0064,Werner,Schmid,1963-09-13,Rebenweg 92,4058,Basel,werner.schmid83@example.ch,CH0819842736163438037,,regular,2005-03-18,
    missing:    M0137,Ines,Bösch,1972-06-14,Schulweg 101,4310,Rheinfelden,ines.boesch4@example.ch,CH8045081683087105606,,regular,2010-02-02,
    missing:    M0239,Ben,Egli,1989-05-18,Schulweg 34,5070,Frick,ben.egli16@example.ch,CH9190413217740161827,,regular,2007-09-23,2025-08-18
    missing:    M0665,Simon,Bühler,1958-10-20,Bahnhofstrasse 43,4310,Rheinfelden,simon.buehler80@example.ch,CH0225757024798510995,,student,1996-08-10,
    missing:    M0673,Anna,Ammann,1987-06-28,Kirchgasse 35,5400,Baden,anna.ammann67@example.ch,CH2614183005069705333,F001,student,2026-10-04,
    missing:    M0860,Daniel,Ammann,1980-09-11,Kirchgasse 35,5400,Baden,daniel.ammann92@example.ch,CH4064199245452140178,F001,regular,2012-12-13,
    missing:    M0919,Renée,Steiner,1959-07-21,Seestrasse 40,4058,Basel,renee.steiner52@example.ch,CH8441958352445334581,,pensioner,2006-05-16,
    missing:    M0936,Zoe,Marti,1961-10-23,Hauptstrasse 98,5070,Frick,zoe.marti49@example.ch,,F002,regular,2016-08-12,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M0665,M7538,name_birth
  audit.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    2026-01-13,12,M5147,street,Bahnhofstrasse 99,Bahnhofstrasse 25
    missing:    2026-02-17,4,M2787,street,Dorfstrasse 8,Seestrasse 20
    missing:    2026-02-19,11,M2458,street,Hauptstrasse 104,Bergstrasse 85
    missing:    2026-02-26,2,M1375,street,Schulweg 111,Bahnhofstrasse 77
    missing:    2026-05-17,5,M5789,status,pensioner,student
    missing:    2026-06-04,1,M4271,status,regular,regular
    missing:    2026-06-13,7,M1452,iban,,CH5336572792014445756
    missing:    2026-06-25,9,M9827,status,regular,student
  fees.csv: 0 of 98 expected rows found, 0 unexpected rows
    missing:    M0064,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0137,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0665,2026,student,student,40.00,40.00,0.00,0.00,80.00
    missing:    M0673,2026,,student,0.00,40.00,0.00,0.00,40.00
    missing:    M0860,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0919,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0936,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M1124,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
  allocations.csv: header expected ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'], got ['booking_id', 'date', 'member_id', 'amount', 'item_member_id', 'item_year', 'item_kind', 'item_date', 'item_amount_original']
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'sender', 'sender_iban', 'reference']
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
  collections.csv: 0 of 3 expected rows found, 0 unexpected rows
    missing:    MD0005,M3714,RCUR,120.00
    missing:    MD0006,M3779,RCUR,25.00
    missing:    MD0008,M6544,FRST,140.00
  event_participants.csv: 0 of 48 expected rows found, 0 unexpected rows
    missing:    E01,G0010,M8225,,place,20.00
    missing:    E01,G0006,M0673,,place,20.00
    missing:    E01,G0013,M3680,,cancelled,0.00
    missing:    E01,G0012,M0860,,place,20.00
    missing:    E01,G0007,M8857,,place,20.00
    missing:    E01,G0004,M4167,,place,0.00
    missing:    E01,G0003,M2858,,place,0.00
    missing:    E01,G0002,M3431,,place,20.00
  events_summary.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    E01,Summer party,2026-03-22,13,12,0,180.00,50.00
    missing:    E02,Ski day,2026-03-08,13,11,0,180.00,50.00
    missing:    E03,Summer party,2026-02-25,11,9,0,100.00,90.00
    missing:    E04,General assembly dinner,2026-12-11,5,5,0,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-11-25,M6204,delete,refused_member_active
    missing:    P002,2026-12-01,M9827,delete,refused_member_active
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
SET ds66: NOT OK (0.045) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  members_current.csv: 0 of 101 expected rows found, 0 unexpected rows
    missing:    M0075,Rosa,Zimmermann,2009-08-12,Hauptstrasse 95,5000,Aarau,rosa.zimmermann45@example.ch,,F001,regular,2026-05-14,
    missing:    M0156,Hans,Zimmermann,1958-12-05,Hauptstrasse 95,5000,Aarau,hans.zimmermann21@example.ch,CH4886631554440167858,F001,regular,1990-02-19,
    missing:    M0201,Andrea,Zimmermann,2018-02-07,Hauptstrasse 95,5000,Aarau,andrea.zimmermann69@example.ch,CH1614433828524254167,F001,regular,2016-09-09,
    missing:    M0281,Martina,Zimmermann,2013-09-27,Hauptstrasse 95,5000,Aarau,martina.zimmermann12@example.ch,CH3889790226544366171,F001,pensioner,2023-08-19,
    missing:    M0283,Urs,Zimmermann,2020-06-16,Hauptstrasse 95,5000,Aarau,urs.zimmermann64@example.ch,CH0409898548256234588,F001,pensioner,1993-02-18,2026-10-28
    missing:    M0385,Xenia,Lüthi,1960-01-12,Dorfstrasse 84,5400,Baden,xenia.luethi27@example.ch,CH5708592196148347759,,regular,2002-03-01,
    missing:    M0391,Katrin,Baumann,1995-07-05,Bahnhofstrasse 114,5070,Frick,katrin.baumann3@example.ch,CH9018661508412026404,,regular,1996-11-15,
    missing:    M0508,Chloé,Roth,1961-08-25,Hauptstrasse 80,5070,Frick,,,F002,student,2021-02-05,2025-03-19
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M1146,M7762,email
  audit.csv: 0 of 12 expected rows found, 0 unexpected rows
    missing:    2026-03-24,1,M1146,iban,,CH1187587955745537970
    missing:    2026-03-28,2,M1631,iban,,CH9782419048199291340
    missing:    2026-05-14,6,M5786,email,martina.marti56@example.ch,
    missing:    2026-06-16,3,M6008,iban,CH7812979484646097102,CH3125153306091067745
    missing:    2026-06-27,4,M4818,iban,,CH0525631311159501802
    missing:    2026-09-05,12,M9537,iban,CH1714335850940722781,CH6370912982050724340
    missing:    2026-09-13,10,M3378,status,regular,regular
    missing:    2026-10-02,8,M6336,last_name,Wenger,Baumann
  fees.csv: 0 of 97 expected rows found, 0 unexpected rows
    missing:    M0075,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0156,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0201,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0281,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0283,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M0385,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0391,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0570,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
  allocations.csv: header expected ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'], got ['booking_id', 'date', 'member_id', 'amount', 'item_member_id', 'item_year', 'item_kind', 'item_date', 'item_amount_original']
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'sender', 'sender_iban', 'reference']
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
  collections.csv: 0 of 2 expected rows found, 0 unexpected rows
    missing:    MD0004,M1431,FRST,145.00
    missing:    MD0008,M8466,FRST,80.00
  event_participants.csv: 0 of 60 expected rows found, 0 unexpected rows
    missing:    E01,G0010,M3019,,cancelled,0.00
    missing:    E01,G0014,M4035,,cancelled,0.00
    missing:    E01,G0001,M1631,,cancelled,0.00
    missing:    E01,G0020,M2992,,place,20.00
    missing:    E01,G0004,M6336,,place,20.00
    missing:    E01,G0015,M1140,,place,20.00
    missing:    E01,G0018,M9900,,place,20.00
    missing:    E01,G0013,M7121,,cancelled,0.00
  events_summary.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    E01,General assembly dinner,2026-01-06,14,13,0,200.00,0.00
    missing:    E02,Summer party,2026-06-26,10,7,0,60.00,60.00
    missing:    E03,General assembly dinner,2026-06-16,12,10,0,175.00,90.00
    missing:    E04,Ski day,2026-11-26,6,6,3,40.00,160.00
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
ACCEPTANCE exact=0 of=3 mean=0.0606

```
