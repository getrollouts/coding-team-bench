# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.5313

```
  E01,G0006,M0902,,cancelled,0.00
    missing:    E01,G0001,M0038,,place,20.00
    unexpected: E01,G0001,M0038,,place,20.0
    unexpected: E01,G0002,,Daniel Baumgartner,place,30.0
    unexpected: E01,G0003,M0728,,cancelled,0.0
    unexpected: E01,G0004,M8265,,cancelled,0.0
    unexpected: E01,G0005,M2477,,place,20.0
    unexpected: E01,G0006,M0902,,cancelled,0.0
    unexpected: E01,G0007,M6534,,place,0
    unexpected: E01,G0008,M1355,,place,0
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4560.0, "open_total": 2250.0, "open_previous_years": 160.0, "event_income": 455.0, "unassigned_receipts": 1436.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-10-29,M7116,delete,done
    unexpected: P001,2026-10-29,M7116,delete,deleted
  privacy/M2026.json: differs
SET ds155: NOT OK (0.507) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 67 of 96 expected rows found, 20 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    ,2026-01-01,M9637,R-47,2026,fee,30.00
    missing:    B1063,2026-01-24,M9505,R-42,2026,credit,50.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,fee,30.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,event,20.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1022,2026-03-01,M4915,R-43,2026,fee,80.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1063,2026-01-24,M9505,R-40,2026,credit,50.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1066,2026-02-13,M9637,R-43,2026,fee,30.00
    unexpected: B1066,2026-02-13,M9637,R-40,2026,credit,30.00
    unexpected: B1040,2026-03-19,M7045,R-43,2025,fee,20.00
    unexpected: B1040,2026-03-19,M7045,R-43,2026,fee,120.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,120.00
  unmatched.csv: 17 of 20 expected rows found, 7 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1006,2026-03-20,130.00,E-Banking,Mitgliederbeitrag 2026 m1856,no_match
    unexpected: B1009,2026-04-01,120.00,E-Banking,Mitgliederbeitrag 2026 m2862,no_match
    unexpected: B1050,2026-06-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1051,2026-07-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1020,2026-11-07,120.00,Postfinance,Beitrag Andrea Wyss,no_match
    unexpected: B1056,2026-11-08,80.00,Postfinance,Mitgliedschaft Yannick Baumgartier,no_match
  credits.csv: 5 of 9 expected rows found, 3 unexpected rows
    missing:    M1856,50.00
    missing:    M2930,85.00
    missing:    M8366,95.00
    missing:    M9637,10.00
    unexpected: M2930,120.00
    unexpected: M8366,120.00
    unexpected: M9637,30.00
  owed.csv: 11 of 32 expected rows found, 9 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M1019,60.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M1321,80.00
    unexpected: M1845,120.00
    unexpected: M1856,80.00
    unexpected: M2862,120.00
    unexpected: M4674,120.00
    unexpected: M4915,80.00
    unexpected: M8089,80.00
    unexpected: M8302,60.00
    unexpected: M8644,80.00
  open_items.csv: 14 of 43 expected rows found, 6 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1019,2026,event,2026-05-15,35.00,35.00
    missing:    M1019,2026,event,2026-06-26,25.00,25.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    unexpected: M1856,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2862,2026,fee,2026-01-01,120.00,120.00
    unexpected: M4674,2026,fee,2026-04-28,120.00,120.00
    unexpected: M4915,2026,fee,2026-03-14,80.00,80.00
    unexpected: M8089,2026,fee,2026-01-01,80.00,80.00
    unexpected: M8644,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 0 of 20 expected rows found, 17 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3402,2026,1,100.00,0.00
    unexpected: M1845,2026,1,120.0,0.0
    unexpected: M1856,2026,1,80.0,0.0
    unexpected: M2862,2026,1,120.0,0.0
    unexpected: M3402,2026,1,100.0,0.0
    unexpected: M3823,2026,1,120.0,0.0
    unexpected: M4467,2026,1,60.0,0.0
    unexpected: M4508,2026,1,40.0,0.0
    unexpected: M4674,2026,1,120.0,0.0
  letters/M0363.txt: missing
  letters/M0841.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: missing
  letters/M1845.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M3564.txt: missing
  letters/M7984.txt: missing
  letters: unexpected files ['M1856.txt', 'M2862.txt', 'M4674.txt', 'M4915.txt', 'M8644.txt']
  journal.csv: 0 of 223 expected rows found, 246 unexpected rows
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
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1100,8220.00,6100.00,2120.00
    unexpected: 2000,0.00,230.00,-230.00
    unexpected: 2100,0.00,1616.00,-1616.00
    unexpected: 3000,0.00,7150.00,-7150.00
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7810.0, "expenses": 5746.0, "result": 2064.0, "balances": {"1000": "3503.87", "1020": "14644.13", "1100": "2120.00", "2000": "-230.00", "2100": "-1616.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '180.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
  event_participants.csv: 0 of 54 expected rows found, 54 unexpected rows
    missing:    E01,G0012,M9632,,place,20.00
    missing:    E01,G0014,M8843,,place,20.00
    missing:    E01,G0006,M1005,,place,0.00
    missing:    E01,G0009,M5509,,cancelled,0.00
    missing:    E01,G0001,,Sabine Hofstetter,cancelled,0.00
    missing:    E01,G0007,M0307,,place,0.00
    missing:    E01,G0010,M7282,,place,20.00
    missing:    E01,G0008,M1321,,place,20.00
    unexpected: E01,G0001,,Sabine Hofstetter,cancelled,0.0
    unexpected: E01,G0002,M8582,,cancelled,0.0
    unexpected: E01,G0003,M1070,,place,20.0
    unexpected: E01,G0004,M9637,,place,20.0
    unexpected: E01,G0005,,Reto Frei,place,40.0
    unexpected: E01,G0006,M1005,,place,0
    unexpected: E01,G0007,M0307,,place,0
    unexpected: E01,G0008,M1321,,place,20.0
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5350.0, "open_total": 1670.0, "open_previous_years": 0.0, "event_income": 640.0, "unassigned_receipts": 1616.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.500) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 60 of 86 expected rows found, 13 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1011,2026-01-15,M1575,R-40,2026,fee,120.00
    missing:    B1015,2026-01-17,M2033,R-40,2024,fee,20.00
    missing:    B1015,2026-01-17,M2033,R-40,2026,fee,80.00
    missing:    B1043,2026-02-11,M7317,R-40,2026,fee,80.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1037,2026-03-17,M5725,R-40,2026,fee,80.00
    unexpected: B1015,2026-01-17,M2033,R-42,2024,fee,20.00
    unexpected: B1015,2026-01-17,M2033,R-42,2026,fee,80.00
    unexpected: B1043,2026-02-11,M7317,R-43,2026,fee,80.00
    unexpected: B1037,2026-03-17,M5725,R-43,2026,fee,80.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-40,2026,credit,12.50
    unexpected: B1049,2026-05-12,M8111,R-42,2026,fee,60.00
    unexpected: B1040,2026-07-13,M6670,R-41,2026,fee,120.00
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
  credits.csv: 3 of 5 expected rows found, 1 unexpected rows
    missing:    M1966,120.00
    missing:    M5058,20.00
    unexpected: M0200,12.50
  owed.csv: 16 of 33 expected rows found, 13 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M0807,35.00
    missing:    M2332,35.00
    missing:    M2619,20.00
    missing:    M4002,170.00
    missing:    M4406,20.00
    missing:    M5227,20.00
    unexpected: M0075,120.00
    unexpected: M1116,60.00
    unexpected: M1575,120.00
    unexpected: M1824,60.00
    unexpected: M4002,160.00
    unexpected: M4750,40.00
    unexpected: M5058,80.00
    unexpected: M5449,80.00
  open_items.csv: 25 of 44 expected rows found, 7 unexpected rows
    missing:    M0075,2026,event,2026-01-01,35.00,35.00
    missing:    M0075,2026,event,2026-10-22,20.00,20.00
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M2332,2026,event,2026-01-01,35.00,35.00
    missing:    M2619,2026,event,2026-10-22,20.00,20.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1575,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4750,2026,fee,2026-01-01,40.00,40.00
    unexpected: M5058,2026,fee,2026-01-01,80.00,80.00
    unexpected: M9015,2026,fee,2026-01-01,90.00,90.00
  reminders.csv: 0 of 27 expected rows found, 27 unexpected rows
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
    unexpected: M1196,2026,1,120.0,0.0
    unexpected: M1575,2026,1,120.0,0.0
    unexpected: M1824,2026,1,60.0,0.0
    unexpected: M2278,2026,1,80.0,0.0
  letters/M0200.txt: missing
  letters/M0807.txt: missing
  letters/M4406.txt: missing
  letters/M5449.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M6549.txt: differs
    line 11: expected '  2026 event 35.00', got ''
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters: unexpected files ['M0075.txt', 'M1575.txt', 'M1824.txt', 'M4750.txt', 'M5058.txt']
  journal.csv: 0 of 202 expected rows found, 224 unexpected rows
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
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1100,7700.00,4750.00,2950.00
    unexpected: 2000,0.00,212.50,-212.50
    unexpected: 2100,0.00,1558.00,-1558.00
    unexpected: 3000,0.00,6890.00,-6890.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7320.0, "expenses": 5560.21, "result": 1759.79, "balances": {"1000": "3314.19", "1020": "10624.60", "1100": "2950.00", "2000": "-212.50", "2100": "-1558.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '90.00')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'RCUR', 'M9015-2026', '90.00', 'MD0006', '2025-07-13', 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 0 of 1 expected rows found, 1 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
    unexpected: MD0006,M9015,RCUR,90.00
  event_participants.csv: 0 of 42 expected rows found, 42 unexpected rows
    missing:    E01,G0006,M4551,,cancelled,0.00
    missing:    E01,G0001,M6627,,place,25.00
    missing:    E01,G0005,M8445,,place,0.00
    missing:    E01,G0003,M1824,,place,0.00
    missing:    E01,G0004,M6627,,cancelled,0.00
    missing:    E01,G0002,M0200,,place,25.00
    missing:    E02,G0009,M4354,,place,20.00
    missing:    E02,G0016,M5756,,cancelled,0.00
    unexpected: E01,G0001,M6627,,place,25.0
    unexpected: E01,G0002,M0200,,place,25.0
    unexpected: E01,G0003,M1824,,place,0
    unexpected: E01,G0004,M6627,,cancelled,0.0
    unexpected: E01,G0005,M8445,,place,0
    unexpected: E01,G0006,M4551,,cancelled,0.0
    unexpected: E02,G0007,,Jonas Fischer,place,50.0
    unexpected: E02,G0008,M7630,,place,0
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4410.0, "open_total": 2410.0, "open_previous_years": 170.0, "event_income": 380.0, "unassigned_receipts": 1558.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5313

```
