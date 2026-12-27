# Check (after 10 merges)

Acceptance: 0 of 3 data sets exact, mean 0.4183

```
SET ds144: NOT OK (0.423) wrong outputs: audit.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  audit.csv: 12 of 12 expected rows found, 1 unexpected rows
    unexpected: 2026-11-12,P004,M7116,*,,deleted
  allocations.csv: 73 of 82 expected rows found, 5 unexpected rows
    missing:    B1050,2026-01-07,M8633,R-43,2026,fee,80.00
    missing:    B1001,2026-02-28,M0637,R-41,2026,fee,25.00
    missing:    B1053,2026-04-03,M8679,R-41,2026,fee,120.00
    missing:    B1053,2026-04-03,M8772,R-41,2026,fee,120.00
    missing:    B1053,2026-04-03,M8848,R-41,2026,fee,20.00
    missing:    B1053,2026-04-03,M8972,R-41,2025,event,40.00
    missing:    B1015,2026-10-13,M3459,R-43,2026,fee,30.00
    missing:    B1016,2026-11-12,M3459,R-43,2026,fee,30.00
    unexpected: B1001,2026-02-28,M0038,R-41,2026,credit,25.00
    unexpected: B1053,2026-04-03,M7118,R-41,2024,event,120.00
    unexpected: B1053,2026-04-03,M7118,R-41,2026,fee,120.00
    unexpected: B1053,2026-04-03,M7118,R-41,2026,event,35.00
    unexpected: B1053,2026-04-03,M7118,R-41,2026,credit,25.00
  unmatched.csv: 17 of 17 expected rows found, 4 unexpected rows
    unexpected: B1050,2026-01-07,80.00,Postfinance,Mitgliedschaft Yannick Kunezli,no_match
    unexpected: B1015,2026-10-13,30.00,Postfinance,Baumartner Hans Jahresbeitrag,no_match
    unexpected: B1016,2026-11-12,30.00,Postfinance,Baumartner Hans Jahresbeitrag,no_match
    unexpected: B1007,2026-11-16,120.00,Postfinance,Beitrag Greta Roh,no_match
  credits.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    M2199,5.00
    missing:    M3156,20.00
    missing:    M6457,60.00
    missing:    M6483,10.00
  owed.csv: 28 of 34 expected rows found, 11 unexpected rows
    missing:    M0637,50.00
    missing:    M6501,70.00
    missing:    M7118,275.00
    missing:    M7263,85.00
    missing:    M8972,70.00
    missing:    M9561,100.00
    unexpected: M8972,110.00
    unexpected: M0637,75.00
    unexpected: M1637,120.00
    unexpected: M3459,60.00
    unexpected: M6501,60.00
    unexpected: M7263,75.00
    unexpected: M8633,80.00
    unexpected: M8679,120.00
  open_items.csv: 36 of 43 expected rows found, 75 unexpected rows
    missing:    M0637,2026,fee,2026-01-01,40.00,15.00
    missing:    M6501,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M7118,2024,event,2024-01-01,120.00,120.00
    missing:    M7118,2026,fee,2026-01-01,120.00,120.00
    missing:    M7118,2026,event,2026-02-14,35.00,35.00
    missing:    M7263,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M9561,2026,reminder_fee,2026-11-17,20.00,20.00
    unexpected: M1409,2024,fee,2024-01-01,10.00,0.00
    unexpected: M2477,2024,fee,2024-01-01,120.00,0.00
    unexpected: M3631,2024,event,2024-01-01,60.00,0.00
    unexpected: M7118,2024,event,2024-01-01,120.00,0.00
    unexpected: M0698,2025,fee,2025-01-01,80.00,0.00
    unexpected: M2922,2025,fee,2025-01-01,120.00,0.00
    unexpected: M8972,2025,event,2025-01-01,40.00,40.00
    unexpected: M0038,2026,fee,2026-01-01,80.00,0.00
  reminders.csv: 0 of 21 expected rows found, 0 unexpected rows
    missing:    M0637,2026,1,50.00,0.00
    missing:    M0988,2026,1,80.00,0.00
    missing:    M2026,2026,1,80.00,0.00
    missing:    M2864,2026,1,20.00,0.00
    missing:    M3843,2026,1,40.00,0.00
    missing:    M3894,2026,1,85.00,0.00
    missing:    M6501,2026,2,60.00,10.00
    missing:    M6534,2026,1,30.00,0.00
  letters/M0637.txt: missing
  letters/M0988.txt: missing
  letters/M2026.txt: missing
  letters/M2864.txt: missing
  letters/M3843.txt: missing
  letters/M3894.txt: missing
  letters/M6501.txt: missing
  letters/M6534.txt: missing
  letters/M6734.txt: missing
  letters/M7118.txt: missing
  letters/M7224.txt: missing
  letters/M7263.txt: missing
  letters/M7600.txt: missing
  letters/M7629.txt: missing
  letters/M7822.txt: missing
  letters/M8144.txt: missing
  letters/M8150.txt: missing
  letters/M8365.txt: missing
  letters/M8665.txt: missing
  letters/M9561.txt: missing
  letters/M9785.txt: missing
  journal.csv: 0 of 200 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,3719.00,Opening balance
    missing:    2,2026-01-01,1020,9100,12864.00,Opening balance
    missing:    3,2026-01-01,1100,9100,590.00,Opening balance
    missing:    4,2026-01-01,9100,2000,10.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0038
    missing:    6,2026-01-01,1100,3000,30.00,Fee 2026 M0216
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0579
    missing:    8,2026-01-01,1100,3000,40.00,Fee 2026 M0637
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3000,0.00,6650.00,-6650.00
    missing:    3100,0.00,40.00,-40.00
    missing:    3200,0.00,845.00,-845.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-10-29,M7116,delete,done
    missing:    P002,2026-10-30,M1993,delete,refused_member_active
    missing:    P004,2026-11-12,M7116,delete,deleted
    missing:    P003,2026-11-16,M2026,access,done
  privacy/M2026.json: missing
SET ds155: NOT OK (0.410) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  allocations.csv: 88 of 96 expected rows found, 8 unexpected rows
    missing:    B1022,2026-03-01,M4915,R-43,2026,fee,80.00
    missing:    B1050,2026-06-12,M8089,R-43,2026,fee,40.00
    missing:    B1051,2026-07-12,M8089,R-43,2026,fee,40.00
    missing:    B1029,2026-10-19,M5886,R-41,2026,fee,100.00
    missing:    B1029,2026-10-19,M5912,R-41,2026,fee,120.00
    missing:    B1029,2026-10-19,M6257,R-41,2026,fee,40.00
    missing:    B1005,2026-10-25,M1600,R-41,2026,fee,120.00
    missing:    B1056,2026-11-08,M8644,R-43,2026,fee,80.00
    unexpected: B1075,2026-05-05,M1600,R-43,2026,fee,33.00
    unexpected: B1076,2026-05-05,M1600,R-43,2026,fee,33.00
    unexpected: B1004,2026-08-08,M0519,R-41,2026,event,15.00
    unexpected: B1004,2026-08-08,M0841,R-41,2026,fee,20.00
    unexpected: B1004,2026-08-08,M0387,R-41,2026,credit,225.00
    unexpected: B1029,2026-10-19,M0387,R-41,2026,credit,260.00
    unexpected: B1005,2026-10-25,M1600,R-41,2026,fee,54.00
    unexpected: B1005,2026-10-25,M1472,R-41,2026,credit,66.00
  unmatched.csv: 17 of 20 expected rows found, 4 unexpected rows
    missing:    B1075,2026-05-05,33.00,Spende,Danke,no_match
    missing:    B1076,2026-05-05,33.00,Spende,Danke,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1050,2026-06-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1051,2026-07-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1056,2026-11-08,80.00,Postfinance,Mitgliedschaft Yannick Baumgartier,no_match
  credits.csv: 0 of 9 expected rows found, 0 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9376,50.00
    missing:    M9505,50.00
  owed.csv: 27 of 32 expected rows found, 9 unexpected rows
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M1070,130.00
    missing:    M8302,70.00
    missing:    M9673,50.00
    unexpected: M1070,120.00
    unexpected: M4915,80.00
    unexpected: M5886,100.00
    unexpected: M5912,120.00
    unexpected: M6257,40.00
    unexpected: M8089,80.00
    unexpected: M8302,60.00
    unexpected: M8644,80.00
  open_items.csv: 38 of 43 expected rows found, 82 unexpected rows
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M8302,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M9673,2026,reminder_fee,2026-11-08,10.00,10.00
    unexpected: M2335,2024,fee,2024-01-01,80.00,0.00
    unexpected: M3897,2024,fee,2024-01-01,10.00,0.00
    unexpected: M8366,2024,reminder_fee,2024-01-01,40.00,0.00
    unexpected: M0307,2025,reminder_fee,2025-01-01,40.00,0.00
    unexpected: M1472,2025,reminder_fee,2025-01-01,80.00,0.00
    unexpected: M5410,2025,fee,2025-01-01,20.00,0.00
    unexpected: M7045,2025,fee,2025-01-01,20.00,0.00
    unexpected: M0041,2026,fee,2026-01-01,120.00,0.00
  reminders.csv: 0 of 20 expected rows found, 0 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3402,2026,1,100.00,0.00
  letters/M0363.txt: missing
  letters/M0841.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: missing
  letters/M1845.txt: missing
  letters/M3402.txt: missing
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  letters/M4467.txt: missing
  letters/M4508.txt: missing
  letters/M6477.txt: missing
  letters/M6799.txt: missing
  letters/M7018.txt: missing
  letters/M7434.txt: missing
  letters/M7984.txt: missing
  letters/M8141.txt: missing
  letters/M8302.txt: missing
  letters/M9673.txt: missing
  journal.csv: 0 of 223 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  event_participants.csv: 50 of 54 expected rows found, 4 unexpected rows
    missing:    E04,G0051,M8842,,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    missing:    E04,G0050,M0519,,waitlist,0.00
    missing:    E04,G0054,,Peter Bösch,waitlist,0.00
    unexpected: E04,G0051,M8842,,cancelled,0.00
    unexpected: E04,G0053,M8843,,cancelled,0.00
    unexpected: E04,G0050,M0519,,place,0.00
    unexpected: E04,G0054,,Peter Bösch,place,0.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-10-20,M9673,access,done
    missing:    P002,2026-10-28,M7434,delete,refused_member_active
    missing:    P003,2026-10-28,M3413,access,done
    missing:    P004,2026-11-02,M8542,access,done
  privacy/M3413.json: missing
  privacy/M8542.json: missing
  privacy/M9673.json: missing
SET ds166: NOT OK (0.422) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  allocations.csv: 79 of 86 expected rows found, 15 unexpected rows
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1025,2026-06-12,M3001,R-41,2026,fee,40.00
    missing:    B1025,2026-06-12,M3096,R-41,2026,fee,120.00
    missing:    B1057,2026-06-23,M9005,R-40,2026,fee,40.00
    missing:    B1002,2026-06-25,M0075,R-43,2026,fee,120.00
    missing:    B1032,2026-11-04,M4750,R-43,2026,fee,20.00
    missing:    B1033,2026-12-04,M4750,R-43,2026,fee,20.00
    unexpected: B1038,2026-01-13,M9005,R-43,2026,fee,40.00
    unexpected: B1038,2026-01-13,M9005,R-43,2026,credit,10.00
    unexpected: B1008,2026-02-11,M9005,R-43,2026,credit,60.00
    unexpected: B1009,2026-03-13,M9005,R-43,2026,credit,60.00
    unexpected: B1036,2026-03-16,M3001,R-41,2026,fee,40.00
    unexpected: B1036,2026-03-16,M3096,R-41,2026,fee,40.00
    unexpected: B1047,2026-04-08,M9005,R-43,2026,credit,120.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
  unmatched.csv: 9 of 16 expected rows found, 3 unexpected rows
    missing:    B1038,2026-01-13,50.00,A. Muster,Beitrag,no_match
    missing:    B1008,2026-02-11,60.00,A. Muster,Beitrag,no_match
    missing:    B1009,2026-03-13,60.00,A. Muster,Beitrag,no_match
    missing:    B1047,2026-04-08,120.00,A. Muster,Beitrag,no_match
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
    missing:    B1065,2026-05-15,30.00,A. Muster,Beitrag,no_match
    missing:    B1016,2026-10-11,80.00,A. Muster,Beitrag,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
    unexpected: B1033,2026-12-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 0 of 5 expected rows found, 0 unexpected rows
    missing:    M1740,200.00
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
  owed.csv: 26 of 33 expected rows found, 7 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M4002,170.00
    missing:    M5227,20.00
    missing:    M5789,60.00
    missing:    M9772,70.00
    missing:    M9902,50.00
    unexpected: M4002,160.00
    unexpected: M5789,50.00
    unexpected: M0075,175.00
    unexpected: M4750,40.00
    unexpected: M5227,100.00
    unexpected: M9772,60.00
    unexpected: M9902,30.00
  open_items.csv: 38 of 44 expected rows found, 71 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9902,2026,reminder_fee,2026-12-04,20.00,20.00
    unexpected: M2033,2024,fee,2024-01-01,20.00,0.00
    unexpected: M6290,2024,event,2024-01-01,20.00,0.00
    unexpected: M8380,2024,fee,2024-01-01,10.00,0.00
    unexpected: M7963,2025,fee,2025-01-01,40.00,0.00
    unexpected: M0027,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0091,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0200,2026,fee,2026-01-01,80.00,0.00
  reminders.csv: 0 of 27 expected rows found, 0 unexpected rows
    missing:    M0169,2026,1,60.00,0.00
    missing:    M0200,2026,1,92.50,0.00
    missing:    M0388,2026,1,120.00,0.00
    missing:    M0408,2026,1,120.00,0.00
    missing:    M0807,2026,1,35.00,0.00
    missing:    M1196,2026,1,120.00,0.00
    missing:    M2278,2026,1,80.00,0.00
    missing:    M2680,2026,1,40.00,0.00
  letters/M0169.txt: missing
  letters/M0200.txt: missing
  letters/M0388.txt: missing
  letters/M0408.txt: missing
  letters/M0807.txt: missing
  letters/M1196.txt: missing
  letters/M2278.txt: missing
  letters/M2680.txt: missing
  letters/M3333.txt: missing
  letters/M3340.txt: missing
  letters/M4002.txt: missing
  letters/M4406.txt: missing
  letters/M5150.txt: missing
  letters/M5169.txt: missing
  letters/M5449.txt: missing
  letters/M5583.txt: missing
  letters/M5756.txt: missing
  letters/M5789.txt: missing
  letters/M6549.txt: missing
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M7674.txt: missing
  letters/M8179.txt: missing
  letters/M8342.txt: missing
  letters/M8774.txt: missing
  letters/M9772.txt: missing
  letters/M9902.txt: missing
  journal.csv: 0 of 202 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {}
  pain008.xml: missing
  collections.csv: missing
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {}
  privacy_log.csv: 0 of 4 expected rows found, 0 unexpected rows
    missing:    P001,2026-11-23,M2737,delete,refused_member_active
    missing:    P004,2026-11-23,M6104,access,done
    missing:    P002,2026-11-29,M1575,access,done
    missing:    P003,2026-11-29,M4984,delete,done
  privacy/M1575.json: missing
  privacy/M6104.json: missing
ACCEPTANCE exact=0 of=3 mean=0.4183

```
