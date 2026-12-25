# Check (solo session 4)

Acceptance: 0 of 3 data sets exact, mean 0.5465

```
es": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 7475.0, "expenses": 5526.15, "result": 1948.85, "balances": {"1000": "2549.25", "1020": "14083.60", "1100": "3925.00", "2000": "-10.00", "2100": "-1436.00"}}
  event_participants.csv: 55 of 55 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 28, "youth": 26, "student": 8, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 3755.0, "open_total": 3590.0, "open_previous_years": 200.0, "event_income": 455.0, "unassigned_receipts": 1436.0}
  privacy/M2026.json: differs
SET ds155: NOT OK (0.538) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M3413,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M3651,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5514,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 54 of 96 expected rows found, 14 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    ,2026-01-01,M9637,R-47,2026,fee,30.00
    missing:    B1063,2026-01-24,M9505,R-42,2026,credit,50.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,fee,30.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,event,20.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1022,2026-03-01,M4915,R-43,2026,fee,80.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1066,2026-02-13,M9637,R-43,2026,fee,30.00
    unexpected: B1040,2026-03-19,M7045,R-43,2025,fee,20.00
    unexpected: B1040,2026-03-19,M7045,R-43,2026,fee,120.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,120.00
    unexpected: B1001,2026-04-10,M0363,R-41,2026,fee,20.00
    unexpected: B1062,2026-04-21,M9491,R-42,2026,fee,120.00
  unmatched.csv: 17 of 20 expected rows found, 8 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1006,2026-03-20,130.00,E-Banking,Mitgliederbeitrag 2026 m1856,no_match
    unexpected: B1009,2026-04-01,120.00,E-Banking,Mitgliederbeitrag 2026 m2862,no_match
    unexpected: B1050,2026-06-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1051,2026-07-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1026,2026-10-13,280.00,Ben Bühler,Familie Bühler Beitrag 2026,no_match
    unexpected: B1020,2026-11-07,120.00,Postfinance,Beitrag Andrea Wyss,no_match
    unexpected: B1056,2026-11-08,80.00,Postfinance,Mitgliedschaft Yannick Baumgartier,no_match
  credits.csv: 0 of 9 expected rows found, 2 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9376,50.00
    missing:    M9505,50.00
    unexpected: M9637,30.00
    unexpected: M2930,80.00
  owed.csv: 27 of 32 expected rows found, 20 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M1054,105.00
    missing:    M3564,120.00
    missing:    M7984,35.00
    unexpected: M0079,25.00
    unexpected: M0213,35.00
    unexpected: M0519,175.00
    unexpected: M1054,25.00
    unexpected: M1856,80.00
    unexpected: M2862,120.00
    unexpected: M2930,35.00
    unexpected: M4674,120.00
  open_items.csv: 37 of 43 expected rows found, 22 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    missing:    M7984,2026,fee,2026-01-01,60.00,35.00
    unexpected: M0079,2026,event,2026-06-26,25.00,25.00
    unexpected: M0213,2026,event,2026-05-15,35.00,35.00
    unexpected: M0519,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,event,2026-05-15,35.00,35.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M1856,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2862,2026,fee,2026-01-01,120.00,120.00
    unexpected: M2930,2026,event,2026-05-15,35.00,35.00
  reminders.csv: 0 of 20 expected rows found, 27 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3402,2026,1,100.00,0.00
    unexpected: M0841,2026,1,20.0,0.0
    unexpected: M1070,2026,2,100.0,10.0
    unexpected: M1161,2026,1,20.0,0.0
    unexpected: M1321,2026,1,60.0,0.0
    unexpected: M1845,2026,1,120.0,0.0
    unexpected: M1856,2026,1,80.0,0.0
    unexpected: M2862,2026,1,120.0,0.0
    unexpected: M3402,2026,1,100.0,0.0
  letters/M0363.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M1321.txt: differs
    line 13: expected 'Total: 80.00', got 'Total: 60.00'
  letters/M1845.txt: differs
    line 14: expected 'Total: 165.00', got 'Total: 120.00'
  letters/M3564.txt: missing
  letters/M7984.txt: missing
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M1856.txt', 'M2862.txt', 'M4674.txt', 'M4915.txt', 'M5410.txt', 'M5463.txt', 'M5509.txt', 'M5912.txt']
  journal.csv: 17 of 223 expected rows found, 212 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
    unexpected: 1,2024-01-01,1100,3000,80.00,Fee 2024 M2335
    unexpected: 2,2024-01-01,1100,3000,10.00,Fee 2024 M3897
    unexpected: 3,2025-01-01,1100,3000,20.00,Fee 2025 M7045
    unexpected: 4,2025-01-01,1100,3000,20.00,Fee 2025 M5410
    unexpected: 5,2026-01-01,1000,9100,5343.00,Opening balance
    unexpected: 6,2026-01-01,1020,9100,10835.00,Opening balance
    unexpected: 7,2026-01-01,1100,9100,410.00,Opening balance
    unexpected: 8,2026-01-01,9100,2000,230.00,Opening balance
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1020,17561.00,3906.87,13654.13
    unexpected: 1100,8230.00,4830.00,3400.00
    unexpected: 2000,0.00,230.00,-230.00
    unexpected: 2100,0.00,1896.00,-1896.00
    unexpected: 3000,0.00,7150.00,-7150.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7820.0, "expenses": 5746.0, "result": 2074.0, "balances": {"1000": "3503.87", "1020": "13654.13", "1100": "3400.00", "2000": "-230.00", "2100": "-1896.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '300.00')
    unexpected: ('Tx', 'RCUR', 'M0519-2026', '120.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,120.00
  event_participants.csv: 49 of 54 expected rows found, 5 unexpected rows
    missing:    E04,G0049,,Olivia Schneider,place,0.00
    missing:    E04,G0051,M8842,,place,0.00
    missing:    E04,G0053,M8843,,place,0.00
    missing:    E04,G0050,M0519,,waitlist,0.00
    missing:    E04,G0054,,Peter Bösch,waitlist,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0051,M8842,,cancelled,0.00
    unexpected: E04,G0053,M8843,,cancelled,0.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 36, "student": 5, "pensioner": 17, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 4550.0, "open_total": 3160.0, "open_previous_years": 20.0, "event_income": 640.0, "unassigned_receipts": 1896.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.520) wrong outputs: audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  audit.csv: 12 of 13 expected rows found, 1 unexpected rows
    missing:    2026-11-29,P003,M4984,*,,deleted
    unexpected: ,P003,M4984,*,,deleted
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 50 of 86 expected rows found, 14 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1011,2026-01-15,M1575,R-40,2026,fee,120.00
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1015,2026-01-17,M2033,R-40,2024,fee,20.00
    missing:    B1015,2026-01-17,M2033,R-40,2026,fee,80.00
    missing:    B1043,2026-02-11,M7317,R-40,2026,fee,80.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    unexpected: B1015,2026-01-17,M2033,R-42,2024,fee,20.00
    unexpected: B1015,2026-01-17,M2033,R-42,2026,fee,80.00
    unexpected: B1043,2026-02-11,M7317,R-43,2026,fee,80.00
    unexpected: B1036,2026-03-16,M5227,R-43,2026,fee,80.00
    unexpected: B1037,2026-03-17,M5725,R-43,2026,fee,80.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1049,2026-05-12,M8111,R-42,2026,fee,60.00
    unexpected: B1025,2026-06-12,M3001,R-42,2026,fee,40.00
  unmatched.csv: 15 of 16 expected rows found, 8 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
    unexpected: B1011,2026-01-15,120.00,E-Banking,Mitgliederbeitrag 2026 m1575,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1014,2026-06-20,120.00,Postfinance,Mitgliedschaft Ines Huber,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1035,2026-08-16,100.00,Postfinance,Mitgliedschaft Reto Weber,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
    unexpected: B1033,2026-12-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 0 of 5 expected rows found, 2 unexpected rows
    missing:    M1740,200.00
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
    unexpected: M0200,12.50
    unexpected: M1740,40.00
  owed.csv: 26 of 33 expected rows found, 17 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M0807,35.00
    missing:    M4406,20.00
    missing:    M6475,35.00
    missing:    M6670,25.00
    missing:    M7221,20.00
    unexpected: M0075,175.00
    unexpected: M0200,25.00
    unexpected: M0614,115.00
    unexpected: M0807,60.00
    unexpected: M1116,60.00
    unexpected: M1575,120.00
    unexpected: M1824,60.00
    unexpected: M3096,120.00
  open_items.csv: 38 of 44 expected rows found, 17 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M6670,2026,fee,2026-01-01,120.00,25.00
    missing:    M7221,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0614,2026,fee,2026-06-22,80.00,80.00
    unexpected: M0614,2026,event,2026-01-01,35.00,35.00
    unexpected: M0807,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1575,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3096,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 0 of 27 expected rows found, 32 unexpected rows
    missing:    M0169,2026,1,60.00,0.00
    missing:    M0200,2026,1,92.50,0.00
    missing:    M0388,2026,1,120.00,0.00
    missing:    M0408,2026,1,120.00,0.00
    missing:    M0807,2026,1,35.00,0.00
    missing:    M1196,2026,1,120.00,0.00
    missing:    M2278,2026,1,80.00,0.00
    missing:    M2680,2026,1,40.00,0.00
    unexpected: M0075,2026,1,120.0,0.0
    unexpected: M0169,2026,1,60.0,0.0
    unexpected: M0388,2026,1,120.0,0.0
    unexpected: M0408,2026,1,120.0,0.0
    unexpected: M0614,2026,1,80.0,0.0
    unexpected: M0807,2026,1,60.0,0.0
    unexpected: M1196,2026,1,120.0,0.0
    unexpected: M1575,2026,1,120.0,0.0
  letters/M0200.txt: missing
  letters/M0807.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M4002.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M4406.txt: missing
  letters/M5449.txt: differs
    line 13: expected 'Total: 100.00', got 'Total: 80.00'
  letters/M5789.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M6549.txt: differs
    line 13: expected 'Total: 75.00', got 'Total: 40.00'
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M9772.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9902.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M0075.txt', 'M0614.txt', 'M1575.txt', 'M1824.txt', 'M3096.txt', 'M3248.txt', 'M3266.txt', 'M4750.txt']
  journal.csv: 32 of 202 expected rows found, 183 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,2024-01-01,1100,3000,20.00,Fee 2024 M2033
    unexpected: 2,2024-01-01,1100,3000,120.00,Fee 2024 M4002
    unexpected: 3,2024-01-01,1100,3000,10.00,Fee 2024 M8380
    unexpected: 4,2025-01-01,1100,3000,40.00,Fee 2025 M8179
    unexpected: 5,2025-01-01,1100,3000,10.00,Fee 2025 M5789
    unexpected: 6,2025-01-01,1100,3000,40.00,Fee 2025 M7963
    unexpected: 7,2026-01-01,1000,9100,5508.00,Opening balance
    unexpected: 8,2026-01-01,1020,9100,7683.00,Opening balance
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1020,13448.50,3366.40,10082.10
    unexpected: 1100,7700.00,4207.50,3492.50
    unexpected: 2000,0.00,212.50,-212.50
    unexpected: 2100,0.00,1558.00,-1558.00
    unexpected: 3000,0.00,6890.00,-6890.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7320.0, "expenses": 5560.21, "result": 1759.79, "balances": {"1000": "3314.19", "1020": "10082.10", "1100": "3492.50", "2000": "-212.50", "2100": "-1558.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '90.00')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'RCUR', 'M9015-2026', '90.00', 'MD0006', '2025-07-13', 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 0 of 1 expected rows found, 1 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
    unexpected: MD0006,M9015,RCUR,90.00
  event_participants.csv: 42 of 42 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 34, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4050.0, "open_total": 3200.0, "open_previous_years": 170.0, "event_income": 380.0, "unassigned_receipts": 1558.0}
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5465

```
