# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.4375

```
s,no_match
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
  owed.csv: 23 of 32 expected rows found, 31 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M1019,60.00
    missing:    M1054,105.00
    missing:    M3564,120.00
    missing:    M6477,40.00
    missing:    M7434,50.00
    missing:    M7984,35.00
    unexpected: M0079,25.00
    unexpected: M0213,35.00
    unexpected: M0519,175.00
    unexpected: M1019,100.00
    unexpected: M1054,25.00
    unexpected: M1856,80.00
    unexpected: M2862,120.00
    unexpected: M2930,35.00
  open_items.csv: 34 of 43 expected rows found, 33 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M3564,2026,fee,2026-01-01,120.00,120.00
    missing:    M6477,2026,fee,2026-01-01,40.00,40.00
    missing:    M7434,2026,fee,2026-01-01,50.00,50.00
    missing:    M7984,2026,fee,2026-01-01,60.00,35.00
    unexpected: M0079,2026,event,2026-06-26,25.00,25.00
    unexpected: M0213,2026,event,2026-05-15,35.00,35.00
    unexpected: M0519,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0519,2026,event,2026-05-15,35.00,35.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M1019,2026,fee,2026-01-01,120.00,40.00
    unexpected: M1856,2026,fee,2026-01-01,80.00,80.00
    unexpected: M2862,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 0 of 20 expected rows found, 34 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3402,2026,1,100.00,0.00
    unexpected: M0841,2026,1,20.0,0.0
    unexpected: M1019,2026,1,40.0,0.0
    unexpected: M1070,2026,2,100.0,10.0
    unexpected: M1161,2026,1,20.0,0.0
    unexpected: M1321,2026,1,60.0,0.0
    unexpected: M1845,2026,1,120.0,0.0
    unexpected: M1856,2026,1,80.0,0.0
    unexpected: M2862,2026,1,120.0,0.0
  letters/M0363.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M1321.txt: differs
    line 13: expected 'Total: 80.00', got 'Total: 60.00'
  letters/M1845.txt: differs
    line 14: expected 'Total: 165.00', got 'Total: 120.00'
  letters/M3564.txt: missing
  letters/M6477.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 120.00'
  letters/M7434.txt: missing
  letters/M7984.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 20.00'
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 20.00'
  letters: unexpected files ['M1019.txt', 'M1856.txt', 'M2862.txt', 'M3700.txt', 'M4674.txt', 'M4915.txt', 'M5410.txt', 'M5463.txt']
  journal.csv: 17 of 223 expected rows found, 211 unexpected rows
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
    unexpected: 1020,17621.00,3906.87,13714.13
    unexpected: 1100,8590.00,4890.00,3700.00
    unexpected: 2000,0.00,230.00,-230.00
    unexpected: 2100,0.00,1896.00,-1896.00
    unexpected: 3000,0.00,7510.00,-7510.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8180.0, "expenses": 5746.0, "result": 2434.0, "balances": {"1000": "3503.87", "1020": "13714.13", "1100": "3700.00", "2000": "-230.00", "2100": "-1896.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '340.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('Tx', 'FRST', 'M6389-2026', '40.00', 'MD0010', '2023-04-09', 'Lukas Keller', 'CH7748547770393781567')
    unexpected: ('Tx', 'RCUR', 'M0519-2026', '120.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
  collections.csv: 2 of 3 expected rows found, 2 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,120.00
    unexpected: MD0010,M6389,FRST,40.00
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
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 35, "youth": 39, "student": 0, "pensioner": 18, "honorary": 0, "passive": 0}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7380.0, "fees_collected": 4610.0, "open_total": 3460.0, "open_previous_years": 20.0, "event_income": 640.0, "unassigned_receipts": 1896.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.416) wrong outputs: audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv, privacy
  audit.csv: 12 of 13 expected rows found, 1 unexpected rows
    missing:    2026-11-29,P003,M4984,*,,deleted
    unexpected: ,P003,M4984,*,,deleted
  fees.csv: 80 of 100 expected rows found, 21 unexpected rows
    missing:    M0614,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M2619,2026,student,student,40.00,40.00,0.00,0.00,80.00
    missing:    M2643,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M2680,2026,passive,passive,20.00,20.00,0.00,0.00,40.00
    missing:    M2800,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M4002,2026,,pensioner,0.00,40.00,0.00,0.00,40.00
    missing:    M4349,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M4392,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
    unexpected: M0614,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
    unexpected: M2619,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M2643,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M2680,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M2800,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M4002,2026,,adult,0.00,60.00,0.00,0.00,60.00
    unexpected: M4349,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
  allocations.csv: 42 of 86 expected rows found, 18 unexpected rows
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
    unexpected: B1067,2026-04-03,M6948,R-45,2026,fee,120.00
    unexpected: B1024,2026-04-21,M2800,R-40,2026,fee,20.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
  unmatched.csv: 15 of 16 expected rows found, 10 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
    unexpected: B1011,2026-01-15,120.00,E-Banking,Mitgliederbeitrag 2026 m1575,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1052,2026-06-03,20.00,Unbekannt,Beitrag,no_match
    unexpected: B1014,2026-06-20,120.00,Postfinance,Mitgliedschaft Ines Huber,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1053,2026-07-03,20.00,Unbekannt,Beitrag,no_match
    unexpected: B1035,2026-08-16,100.00,Postfinance,Mitgliedschaft Reto Weber,no_match
  credits.csv: 0 of 5 expected rows found, 2 unexpected rows
    missing:    M1740,200.00
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    missing:    M9884,10.00
    unexpected: M0200,12.50
    unexpected: M1740,40.00
  owed.csv: 20 of 33 expected rows found, 27 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M0807,35.00
    missing:    M2619,20.00
    missing:    M2680,40.00
    missing:    M4002,170.00
    missing:    M4406,20.00
    missing:    M5449,100.00
    unexpected: M0075,175.00
    unexpected: M0200,25.00
    unexpected: M0614,155.00
    unexpected: M0807,60.00
    unexpected: M1116,60.00
    unexpected: M1575,120.00
    unexpected: M1824,60.00
    unexpected: M2619,60.00
  open_items.csv: 33 of 44 expected rows found, 28 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M2680,2026,fee,2026-01-01,40.00,40.00
    missing:    M4002,2026,fee,2026-08-06,40.00,40.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M5449,2026,fee,2026-01-01,80.00,80.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M6549,2026,fee,2026-01-01,40.00,40.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0614,2026,fee,2026-06-22,120.00,120.00
    unexpected: M0614,2026,event,2026-01-01,35.00,35.00
    unexpected: M0807,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1575,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1824,2026,fee,2026-01-01,60.00,60.00
    unexpected: M2619,2026,fee,2026-01-01,120.00,40.00
  reminders.csv: 0 of 27 expected rows found, 35 unexpected rows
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
    unexpected: M0614,2026,1,120.0,0.0
    unexpected: M0807,2026,1,60.0,0.0
    unexpected: M1196,2026,1,120.0,0.0
    unexpected: M1575,2026,1,120.0,0.0
  letters/M0200.txt: missing
  letters/M0807.txt: differs
    line 10: expected '  2026 fee 35.00', got '  2026 fee 60.00'
  letters/M2680.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 120.00'
  letters/M4002.txt: differs
    line 11: expected '  2026 fee 40.00', got '  2026 fee 60.00'
  letters/M4406.txt: missing
  letters/M5449.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 120.00'
  letters/M5789.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M6549.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 120.00'
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M8179.txt: differs
    line 11: expected '  2026 fee 40.00', got '  2026 fee 80.00'
  letters/M9772.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9902.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M0075.txt', 'M0614.txt', 'M1575.txt', 'M1824.txt', 'M2643.txt', 'M3096.txt', 'M3248.txt', 'M3266.txt']
  journal.csv: 0 of 202 expected rows found, 212 unexpected rows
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
  trial_balance.csv: 5 of 13 expected rows found, 8 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1020,13488.50,3366.40,10122.10
    unexpected: 1100,8410.00,4207.50,4202.50
    unexpected: 2000,0.00,212.50,-212.50
    unexpected: 2100,0.00,1598.00,-1598.00
    unexpected: 3000,0.00,7590.00,-7590.00
    unexpected: 3100,0.00,60.00,-60.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 8030.0, "expenses": 5560.21, "result": 2469.79, "balances": {"1000": "3314.19", "1020": "10122.10", "1100": "4202.50", "2000": "-212.50", "2100": "-1598.00"}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '210.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M2619-2026', '40.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('Tx', 'RCUR', 'M8641-2026', '80.00', 'MD0008', '2023-01-01', 'Paul Keller', 'CH8054359797146433685')
    unexpected: ('Tx', 'RCUR', 'M9015-2026', '90.00', 'MD0006', '2025-07-13', 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 0 of 1 expected rows found, 3 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
    unexpected: MD0002,M2619,FRST,40.00
    unexpected: MD0008,M8641,RCUR,80.00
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 38, "youth": 36, "student": 0, "pensioner": 20, "honorary": 0, "passive": 0}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 7350.0, "fees_collected": 4050.0, "open_total": 3910.0, "open_previous_years": 170.0, "event_income": 380.0, "unassigned_receipts": 1598.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.4375

```
