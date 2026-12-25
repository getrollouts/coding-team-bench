# Check (after 5 merges)

Acceptance: 0 of 3 data sets exact, mean 0.4385

```
01-24,M9505,R-43,2026,fee,40.00
    unexpected: B1023,2026-01-25,M5000,R-43,2026,fee,80.00
    unexpected: B1059,2026-01-27,M8846,R-43,2026,fee,120.00
    unexpected: B1007,2026-02-12,M1928,R-43,2026,fee,120.00
    unexpected: B1071,2026-03-08,M9785,R-43,2026,fee,30.00
    unexpected: B1024,2026-03-11,M5068,R-43,2026,fee,60.00
    unexpected: B1072,2026-04-07,M9785,R-43,2026,fee,30.00
  unmatched.csv: 20 of 20 expected rows found, 25 unexpected rows
    unexpected: B1063,2026-01-24,90.00,Postfinance,Beitrag Marco Steiaer,no_match
    unexpected: B1066,2026-02-13,60.00,Greta Steiner,Mitgliederbeitrag 2026 m9637,no_match
    unexpected: B1041,2026-02-17,120.00,Mia Sommer,Beitrag Mia Sommer,no_match
    unexpected: B1057,2026-02-25,260.00,Greta Brunner,Familie Brunner Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1006,2026-03-20,130.00,E-Banking,Mitgliederbeitrag 2026 m1856,no_match
    unexpected: B1073,2026-04-03,120.00,Sammelzahlung,Beitraege M8366 und M5554,no_match
    unexpected: B1074,2026-04-03,120.00,Sammelzahlung,Beitraege M7480 und M8842,no_match
  credits.csv: 1 of 9 expected rows found, 0 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9376,50.00
    missing:    M9505,50.00
    missing:    M9637,10.00
  owed.csv: 16 of 32 expected rows found, 74 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M1019,60.00
    missing:    M1070,130.00
    missing:    M2335,25.00
    missing:    M5068,35.00
    missing:    M6477,40.00
    missing:    M7282,45.00
    unexpected: M0041,120.00
    unexpected: M0079,145.00
    unexpected: M0213,35.00
    unexpected: M0307,40.00
    unexpected: M0363,140.00
    unexpected: M0387,120.00
    unexpected: M0519,155.00
    unexpected: M1019,140.00
  open_items.csv: 33 of 43 expected rows found, 85 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M4508,2026,fee,2026-08-20,40.00,40.00
    missing:    M6477,2026,fee,2026-01-01,40.00,40.00
    missing:    M6799,2026,fee,2026-06-07,60.00,60.00
    missing:    M7984,2026,fee,2026-01-01,60.00,35.00
    unexpected: M2335,2024,fee,2024-01-01,80.00,80.00
    unexpected: M3897,2024,fee,2024-01-01,10.00,10.00
    unexpected: M0363,2024,reminder_fee,2024-01-01,120.00,120.00
    unexpected: M8366,2024,reminder_fee,2024-01-01,40.00,40.00
    unexpected: M5410,2025,fee,2025-01-01,20.00,20.00
    unexpected: M7045,2025,fee,2025-01-01,20.00,20.00
    unexpected: M0307,2025,reminder_fee,2025-01-01,40.00,40.00
    unexpected: M1472,2025,reminder_fee,2025-01-01,80.00,80.00
  reminders.csv: 16 of 20 expected rows found, 35 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M3823,2026,1,120.00,0.00
    missing:    M6477,2026,1,40.00,0.00
    missing:    M7984,2026,1,35.00,0.00
    unexpected: M0079,2026,1,145.00,0.00
    unexpected: M0363,2026,1,20.00,0.00
    unexpected: M0387,2026,1,120.00,0.00
    unexpected: M1019,2026,1,60.00,0.00
    unexpected: M1600,2026,1,120.00,0.00
    unexpected: M1733,2026,1,60.00,0.00
    unexpected: M2136,2026,1,120.00,0.00
    unexpected: M2335,2026,1,85.00,0.00
  letters/M0363.txt: differs
    line 10: expected '  2024 reminder_fee 40.00', got ''
  letters/M0841.txt: differs
    line 10: expected '  2026 fee 20.00', got ''
  letters/M1054.txt: differs
    line 10: expected '  2026 fee 80.00', got ''
  letters/M1070.txt: differs
    line 10: expected '  2026 fee 100.00', got '  2026 reminder_fee 10.00'
  letters/M1161.txt: differs
    line 10: expected '  2026 fee 20.00', got ''
  letters/M1321.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M1845.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M3402.txt: differs
    line 10: expected '  2026 fee 100.00', got ''
  letters/M3564.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M3823.txt: missing
  letters/M4467.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M4508.txt: differs
    line 10: expected '  2026 fee 40.00', got ''
  letters/M6477.txt: differs
    line 10: expected '  2026 fee 40.00', got ''
  letters/M6799.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M7018.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M7434.txt: differs
    line 10: expected '  2026 fee 50.00', got ''
  letters/M7984.txt: differs
    line 10: expected '  2026 fee 35.00', got ''
  letters/M8141.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M8302.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0079.txt', 'M0387.txt', 'M1019.txt', 'M1600.txt', 'M1733.txt', 'M2136.txt', 'M2335.txt', 'M3149.txt']
  journal.csv: 20 of 223 expected rows found, 211 unexpected rows
    missing:    12,2026-01-01,1100,3000,100.00,Fee 2026 M1070
    missing:    13,2026-01-01,1100,3000,20.00,Fee 2026 M1161
    missing:    14,2026-01-01,1100,3000,60.00,Fee 2026 M1321
    missing:    15,2026-01-01,1100,3000,80.00,Fee 2026 M1472
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1600
    missing:    17,2026-01-01,1100,3000,60.00,Fee 2026 M1733
    missing:    18,2026-01-01,1100,3000,120.00,Fee 2026 M1845
    missing:    19,2026-01-01,1100,3000,80.00,Fee 2026 M1856
    unexpected: 12,2026-01-01,1100,3000,80.00,Fee 2026 M1054
    unexpected: 13,2026-01-01,1100,3000,100.00,Fee 2026 M1070
    unexpected: 14,2026-01-01,1100,3000,20.00,Fee 2026 M1161
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1321
    unexpected: 16,2026-01-01,1100,3000,80.00,Fee 2026 M1472
    unexpected: 17,2026-01-01,1100,3000,120.00,Fee 2026 M1600
    unexpected: 18,2026-01-01,1100,3000,60.00,Fee 2026 M1733
    unexpected: 19,2026-01-01,1100,3000,120.00,Fee 2026 M1845
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    unexpected: 1020,19496.00,3906.87,15589.13
    unexpected: 1100,8280.00,3380.00,4900.00
    unexpected: 2000,85.00,230.00,-145.00
    unexpected: 2100,0.00,5366.00,-5366.00
    unexpected: 3000,0.00,7200.00,-7200.00
    unexpected: 3100,0.00,50.00,-50.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8140.0, "expenses": 5746.0, "result": 2394.0, "balances": {"1000": 3773.87, "1020": 15589.13, "1100": 4900.0, "2000": -145.0, "2100": -5366.0}}
  pain008.xml: not valid XML (mismatched tag: line 144, column 8)
  collections.csv: 2 of 3 expected rows found, 6 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0004,M0213,RCUR,35.00
    unexpected: MD0009,M0519,RCUR,155.00
    unexpected: MD0008,M5762,FRST,60.00
    unexpected: MD0010,M6389,FRST,80.00
    unexpected: MD0005,M8768,RCUR,120.00
    unexpected: MD0001,M8838,FRST,80.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 30, "youth": 39, "student": 7, "pensioner": 18, "honorary": 0}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7280.0, "fees_collected": 3090.0, "open_total": 4870.0, "open_previous_years": 260.0, "event_income": 890.0, "unassigned_receipts": 5366.0}
  privacy/M3413.json: missing
  privacy/M8542.json: missing
  privacy/M9673.json: missing
SET ds166: NOT OK (0.423) wrong outputs: members_current.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M4984,deleted,,1987-02-04,,,,,,F011,regular,1995-06-22,2026-02-05
    unexpected: M4984,deleted,,,,,,,,,regular,1995-06-22,2026-02-05
  fees.csv: 86 of 100 expected rows found, 15 unexpected rows
    missing:    M2680,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M2800,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M4750,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M6549,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M6948,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M8179,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M8445,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M8641,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
    unexpected: M2680,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M2800,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M4750,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M6549,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M6948,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M8179,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    unexpected: M8445,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  allocations.csv: 26 of 86 expected rows found, 17 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1031,2026-01-17,M4730,R-42,2026,fee,120.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1036,2026-03-16,M5227,R-41,2026,fee,80.00
    missing:    B1066,2026-04-03,M1876,R-45,2026,fee,80.00
    missing:    B1066,2026-04-03,M1966,R-45,2026,fee,120.00
    unexpected: B1031,2026-01-17,M4730,R-43,2026,fee,120.00
    unexpected: B1024,2026-04-21,M2800,R-40,2026,fee,20.00
    unexpected: B1054,2026-05-10,M8641,R-43,2026,fee,40.00
    unexpected: B1030,2026-06-05,M4551,R-43,2026,fee,120.00
    unexpected: B1025,2026-06-12,M3001,R-43,2026,fee,40.00
    unexpected: B1023,2026-07-22,M2737,R-43,2026,fee,120.00
    unexpected: B1050,2026-08-12,M8380,R-43,2024,fee,10.00
    unexpected: B1050,2026-08-12,M8380,R-43,2026,fee,25.00
  unmatched.csv: 16 of 16 expected rows found, 22 unexpected rows
    unexpected: B1012,2026-01-17,40.00,E-Banking,Mitgliederbeitrag 2026 M-1740,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1036,2026-03-16,80.00,Martina Künzli,Familie Künzli Beitrag 2026,no_match
    unexpected: B1066,2026-04-03,200.00,Sammelzahlung,Beitraege M1966 und M1876,no_match
    unexpected: B1067,2026-04-03,160.00,Sammelzahlung,Beitraege M6948 und M4730,no_match
    unexpected: B1024,2026-04-21,60.00,Zoe Müller,Mitgliederbeitrag 2026 M-2800,no_match
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1052,2026-06-03,20.00,Unbekannt,Beitrag,no_match
  credits.csv: 0 of 5 expected rows found, 1 unexpected rows
    missing:    M1740,200.00
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
    unexpected: M1740,160.00
  owed.csv: 18 of 33 expected rows found, 69 unexpected rows
    missing:    M0075,55.00
    missing:    M0807,35.00
    missing:    M2332,35.00
    missing:    M2619,20.00
    missing:    M2680,40.00
    missing:    M4002,170.00
    missing:    M4406,20.00
    missing:    M5227,20.00
    unexpected: M0027,120.00
    unexpected: M0075,175.00
    unexpected: M0091,60.00
    unexpected: M0575,80.00
    unexpected: M0614,115.00
    unexpected: M0807,60.00
    unexpected: M1116,60.00
    unexpected: M1326,60.00
  open_items.csv: 31 of 44 expected rows found, 76 unexpected rows
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M2680,2026,fee,2026-01-01,40.00,40.00
    missing:    M4002,2026,fee,2026-08-06,40.00,40.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M6549,2026,fee,2026-01-01,40.00,40.00
    unexpected: M2033,2024,fee,2024-01-01,20.00,20.00
    unexpected: M8380,2024,fee,2024-01-01,10.00,10.00
    unexpected: M6290,2024,event,2024-01-01,20.00,20.00
    unexpected: M6475,2024,reminder_fee,2024-01-01,120.00,120.00
    unexpected: M7963,2025,fee,2025-01-01,40.00,40.00
    unexpected: M0027,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0091,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 19 of 27 expected rows found, 31 unexpected rows
    missing:    M0807,2026,1,35.00,0.00
    missing:    M2680,2026,1,40.00,0.00
    missing:    M4002,2026,2,160.00,10.00
    missing:    M4406,2026,1,20.00,0.00
    missing:    M5789,2026,2,50.00,10.00
    missing:    M6549,2026,1,75.00,0.00
    missing:    M6670,2026,1,25.00,0.00
    missing:    M9902,2026,3,30.00,20.00
    unexpected: M0075,2026,1,175.00,0.00
    unexpected: M0575,2026,1,80.00,0.00
    unexpected: M0614,2026,1,115.00,0.00
    unexpected: M0807,2026,1,60.00,0.00
    unexpected: M1824,2026,1,60.00,0.00
    unexpected: M1876,2026,1,80.00,0.00
    unexpected: M2332,2026,1,35.00,0.00
    unexpected: M2680,2026,1,120.00,0.00
  letters/M0169.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M0200.txt: differs
    line 10: expected '  2026 fee 67.50', got ''
  letters/M0388.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M0408.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M0807.txt: differs
    line 10: expected '  2026 fee 35.00', got ''
  letters/M1196.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M2278.txt: differs
    line 10: expected '  2026 fee 80.00', got ''
  letters/M2680.txt: differs
    line 10: expected '  2026 fee 40.00', got ''
  letters/M3333.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M3340.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M4002.txt: differs
    line 10: expected '  2024 fee 120.00', got '  2026 reminder_fee 10.00'
  letters/M4406.txt: differs
    line 10: expected '  2026 fee 20.00', got ''
  letters/M5150.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M5169.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M5449.txt: differs
    line 10: expected '  2026 fee 80.00', got ''
  letters/M5583.txt: differs
    line 10: expected '  2026 fee 80.00', got ''
  letters/M5756.txt: differs
    line 10: expected '  2026 fee 60.00', got ''
  letters/M5789.txt: differs
    line 10: expected '  2025 fee 10.00', got '  2026 reminder_fee 10.00'
  letters/M6549.txt: differs
    line 10: expected '  2026 fee 40.00', got ''
  letters/M6670.txt: differs
    line 10: expected '  2026 fee 25.00', got ''
  letters/M7221.txt: differs
    line 10: expected '  2026 fee 20.00', got ''
  letters/M7674.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M8179.txt: differs
    line 10: expected '  2025 fee 40.00', got ''
  letters/M8342.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M8774.txt: differs
    line 10: expected '  2026 fee 120.00', got ''
  letters/M9772.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 reminder_fee 10.00'
  letters/M9902.txt: differs
    line 10: expected '  2026 fee 30.00', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M0075.txt', 'M0575.txt', 'M0614.txt', 'M1824.txt', 'M1876.txt', 'M2332.txt', 'M3096.txt', 'M3248.txt']
  journal.csv: 13 of 202 expected rows found, 196 unexpected rows
    missing:    13,2026-01-01,1100,3000,60.00,Fee 2026 M0807
    missing:    14,2026-01-01,1100,3000,120.00,Fee 2026 M1196
    missing:    15,2026-01-01,1100,3000,60.00,Fee 2026 M1326
    missing:    16,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    missing:    17,2026-01-01,1100,3000,60.00,Fee 2026 M1824
    missing:    18,2026-01-01,1100,3000,80.00,Fee 2026 M1876
    missing:    19,2026-01-01,1100,3000,120.00,Fee 2026 M1966
    missing:    20,2026-01-01,1100,3000,80.00,Fee 2026 M2033
    unexpected: 13,2026-01-01,1100,3000,80.00,Fee 2026 M0614
    unexpected: 14,2026-01-01,1100,3000,60.00,Fee 2026 M0807
    unexpected: 15,2026-01-01,1100,3000,60.00,Fee 2026 M1116
    unexpected: 16,2026-01-01,1100,3000,120.00,Fee 2026 M1196
    unexpected: 17,2026-01-01,1100,3000,60.00,Fee 2026 M1326
    unexpected: 18,2026-01-01,1100,3000,120.00,Fee 2026 M1575
    unexpected: 19,2026-01-01,1100,3000,60.00,Fee 2026 M1824
    unexpected: 20,2026-01-01,1100,3000,80.00,Fee 2026 M1876
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    unexpected: 1020,14656.00,3366.40,11289.60
    unexpected: 1100,7830.00,2875.00,4955.00
    unexpected: 2000,160.00,212.50,-52.50
    unexpected: 2100,0.00,4258.00,-4258.00
    unexpected: 3000,0.00,7010.00,-7010.00
    unexpected: 3100,0.00,60.00,-60.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7710.0, "expenses": 5560.21, "result": 2149.79, "balances": {"1000": 3574.19, "1020": 11289.6, "1100": 4955.0, "2000": -52.5, "2100": -4258.0}}
  pain008.xml: not valid XML (mismatched tag: line 106, column 8)
  collections.csv: 0 of 1 expected rows found, 5 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
    unexpected: MD0005,M1966,FRST,120.00
    unexpected: MD0002,M2619,FRST,100.00
    unexpected: MD0004,M6290,FRST,175.00
    unexpected: MD0008,M8641,RCUR,120.00
    unexpected: MD0006,M9015,RCUR,90.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 30, "youth": 36, "student": 1, "pensioner": 26, "honorary": 1}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 7050.0, "fees_collected": 2640.0, "open_total": 5042.5, "open_previous_years": 350.0, "event_income": 640.0, "unassigned_receipts": 4258.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
  privacy/M1575.json: missing
  privacy/M6104.json: missing
ACCEPTANCE exact=0 of=3 mean=0.4385

```
