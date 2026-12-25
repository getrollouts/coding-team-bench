# Check (solo session 6)

Acceptance: 0 of 3 data sets exact, mean 0.5327

```
articipants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 71 of 96 expected rows found, 15 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    ,2026-01-01,M9637,R-47,2026,fee,30.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,fee,30.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,event,20.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1022,2026-03-01,M4915,R-43,2026,fee,80.00
    missing:    B1073,2026-04-03,M8366,R-45,2024,reminder_fee,40.00
    unexpected: B1012,2026-01-07,M3564,R-43,2026,fee,60.00
    unexpected: B1013,2026-02-06,M3564,R-43,2026,fee,60.00
    unexpected: B1066,2026-02-13,M9637,R-40,2026,fee,60.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,120.00
    unexpected: B1001,2026-04-10,M0363,R-41,2026,fee,20.00
    unexpected: B1046,2026-06-12,M7480,R-43,2026,fee,60.00
    unexpected: B1054,2026-06-25,M8366,R-40,2024,reminder_fee,40.00
    unexpected: B1054,2026-06-25,M8366,R-40,2026,fee,80.00
  unmatched.csv: 17 of 20 expected rows found, 7 unexpected rows
    missing:    B1012,2026-01-07,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1013,2026-02-06,60.00,Hans Moser,Mitgliedschaft Hans Moser,no_match
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
    unexpected: B1022,2026-03-01,80.00,Postfinance,Beitrag Ines Lueti,no_match
    unexpected: B1073,2026-04-03,120.00,Sammelzahlung,Beitraege M8366 und M5554,R-45
    unexpected: B1074,2026-04-03,120.00,Sammelzahlung,Beitraege M7480 und M8842,R-45
    unexpected: B1050,2026-06-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1051,2026-07-12,40.00,Postfinance,Beitrag Nina Baachmann,no_match
    unexpected: B1020,2026-11-07,120.00,Postfinance,Beitrag Andrea Wyss,no_match
    unexpected: B1056,2026-11-08,80.00,Postfinance,Mitgliedschaft Yannick Baumgartier,no_match
  credits.csv: 3 of 9 expected rows found, 2 unexpected rows
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9637,10.00
    unexpected: M2930,200.00
    unexpected: M9637,30.00
  owed.csv: 11 of 32 expected rows found, 7 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M0841,20.00
    missing:    M1019,60.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M1321,80.00
    unexpected: M1845,120.00
    unexpected: M4674,120.00
    unexpected: M4915,80.00
    unexpected: M8089,80.00
    unexpected: M8302,60.00
    unexpected: M8644,80.00
    unexpected: M9673,40.00
  open_items.csv: 32 of 43 expected rows found, 91 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0041,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0079,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0079,2026,event,2026-06-26,25.00,25.00
    unexpected: M0213,2026,event,2026-05-15,35.00,35.00
    unexpected: M0307,2025,reminder_fee,2025-01-01,40.00,0.00
    unexpected: M0363,2024,reminder_fee,2024-01-01,120.00,0.00
    unexpected: M0363,2026,fee,2026-01-01,20.00,0.00
    unexpected: M0387,2026,fee,2026-01-01,120.00,0.00
  reminders.csv: 11 of 20 expected rows found, 4 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3564,2026,1,120.00,0.00
    unexpected: M1845,2026,1,120.00,0.00
    unexpected: M4674,2026,1,120.00,0.00
    unexpected: M4915,2026,1,80.00,0.00
    unexpected: M8644,2026,1,80.00,0.00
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
  letters: unexpected files ['M4674.txt', 'M4915.txt', 'M8644.txt']
  journal.csv: 89 of 223 expected rows found, 234 unexpected rows
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    85,2026-01-01,2000,1100,30.00,Credit used M9637
    missing:    86,2026-01-03,1020,1100,120.00,Payment B1048
    missing:    87,2026-01-04,1020,2100,50.00,Unassigned B1045
    missing:    88,2026-01-05,1020,2100,40.00,Unassigned B1032
    missing:    89,2026-01-07,1020,2100,60.00,Unassigned B1012
    missing:    90,2026-01-16,4100,1020,61.87,Receipt R003 Trainer
    missing:    91,2026-01-19,1020,1100,60.00,Payment B1017
    unexpected: 84,2026-01-03,1020,1100,120.00,Payment B1048
    unexpected: 85,2026-01-04,1020,2100,50.00,Unassigned B1045
    unexpected: 86,2026-01-05,1020,2100,40.00,Unassigned B1032
    unexpected: 87,2026-01-07,1020,1100,60.00,Payment B1012
    unexpected: 88,2026-01-16,4100,1020,61.87,Receipt R003 Trainer
    unexpected: 89,2026-01-19,1020,1100,60.00,Payment B1017
    unexpected: 90,2026-01-24,1020,1100,40.00,Payment B1063
    unexpected: 91,2026-01-24,1020,2000,50.00,Credit B1063
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5343.00,1839.13,3503.87
    unexpected: 1020,18311.00,10016.87,8294.13
    unexpected: 1100,14030.00,5960.00,8070.00
    unexpected: 2000,150.00,380.00,-230.00
    unexpected: 2100,0.00,1366.00,-1366.00
    unexpected: 3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 7660.0, "expenses": 5746.0, "result": 1914.0, "balances": {"1000": 3503.87, "1020": 8294.13, "1100": 8070.0, "2000": -230.0, "2100": -1366.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '180.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002-2026', '2026-11-08', 'David Bühler', 'CH7931028822818815072')
    unexpected: ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003-2026', '2026-11-08', 'Elena Frei', 'CH5895219598157129595')
  collections.csv: 2 of 3 expected rows found, 0 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
  event_participants.csv: 43 of 54 expected rows found, 11 unexpected rows
    missing:    E01,G0011,,Laura Widmer,place,40.00
    missing:    E01,G0005,,Reto Frei,place,40.00
    missing:    E02,G0018,,Stefan Huber,place,30.00
    missing:    E02,G0023,,Sabine Bühler,place,30.00
    missing:    E02,G0028,,Björn Egli,place,30.00
    missing:    E03,G0035,,Jonas Fischer,place,50.00
    missing:    E03,G0040,,Simon Schmid,place,50.00
    missing:    E04,G0051,M8842,,place,0.00
    unexpected: E01,G0005,,Reto Frei,place,0.00
    unexpected: E01,G0011,,Laura Widmer,place,0.00
    unexpected: E02,G0018,,Stefan Huber,place,0.00
    unexpected: E02,G0023,,Sabine Bühler,place,0.00
    unexpected: E02,G0028,,Björn Egli,place,0.00
    unexpected: E03,G0035,,Jonas Fischer,place,0.00
    unexpected: E03,G0040,,Simon Schmid,place,0.00
    unexpected: E04,G0050,M0519,,place,20.00
  events_summary.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    E01,General assembly dinner,2026-03-13,13,11,0,140.00,80.00
    missing:    E02,Ski day,2026-05-15,14,12,0,280.00,90.00
    missing:    E03,Summer party,2026-06-26,13,13,0,200.00,100.00
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E01,General assembly dinner,2026-03-13,13,11,0,140.00,0.00
    unexpected: E02,Ski day,2026-05-15,14,12,0,280.00,0.00
    unexpected: E03,Summer party,2026-06-26,13,13,0,200.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 25, "youth": 36, "student": 7, "pensioner": 18, "honorary": 0}, "joined_in_year": 11, "left_in_year": 0, "fees_billed": 7020.0, "fees_collected": 5550.0, "open_total": 2130.0, "open_previous_years": 0.0, "event_income": 640.0, "unassigned_receipts": 1366.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.510) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 62 of 86 expected rows found, 7 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1013,2026-03-05,M1824,R-43,2026,fee,60.00
    missing:    B1066,2026-04-03,M1876,R-45,2026,fee,80.00
    missing:    B1066,2026-04-03,M1966,R-45,2026,fee,120.00
    missing:    B1067,2026-04-03,M4730,R-45,2026,credit,120.00
    missing:    B1067,2026-04-03,M6948,R-45,2026,fee,40.00
    unexpected: B1012,2026-01-17,M1740,R-40,2026,fee,40.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,80.00
    unexpected: B1040,2026-07-13,M6670,R-41,2026,fee,120.00
    unexpected: B1039,2026-07-22,M6475,R-41,2024,reminder_fee,120.00
    unexpected: B1007,2026-10-17,M0807,R-41,2026,fee,60.00
    unexpected: B1029,2026-11-07,M4406,R-41,2026,fee,60.00
    unexpected: B1042,2026-11-18,M7221,R-41,2026,fee,20.00
  unmatched.csv: 15 of 16 expected rows found, 9 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
    unexpected: B1013,2026-03-05,60.00,Postfinance,Sommer Werner Jahresbeitrag,no_match
    unexpected: B1066,2026-04-03,200.00,Sammelzahlung,Beitraege M1966 und M1876,R-45
    unexpected: B1067,2026-04-03,160.00,Sammelzahlung,Beitraege M6948 und M4730,R-45
    unexpected: B1058,2026-05-17,90.00,Postfinance,Ameann Chloé Jahresbeitrag,no_match
    unexpected: B1014,2026-06-20,120.00,Postfinance,Mitgliedschaft Ines Huber,no_match
    unexpected: B1002,2026-06-25,120.00,Postfinance,Kelleer Rosa Jahresbeitrag,no_match
    unexpected: B1035,2026-08-16,100.00,Postfinance,Mitgliedschaft Reto Weber,no_match
    unexpected: B1032,2026-11-04,20.00,Postfinance,Baumiartner Reto Jahresbeitrag,no_match
  credits.csv: 2 of 5 expected rows found, 1 unexpected rows
    missing:    M1966,120.00
    missing:    M4730,120.00
    missing:    M5058,20.00
    unexpected: M0200,12.50
  owed.csv: 16 of 33 expected rows found, 15 unexpected rows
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
    unexpected: M1824,60.00
    unexpected: M1876,80.00
    unexpected: M1966,120.00
    unexpected: M4002,160.00
    unexpected: M4750,40.00
    unexpected: M5058,80.00
  open_items.csv: 38 of 44 expected rows found, 76 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M6670,2026,fee,2026-01-01,120.00,25.00
    missing:    M7221,2026,fee,2026-01-01,20.00,20.00
    unexpected: M0027,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0091,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0200,2026,fee,2026-01-01,80.00,0.00
    unexpected: M0575,2026,fee,2026-01-01,80.00,0.00
    unexpected: M0614,2026,fee,2026-06-22,80.00,0.00
    unexpected: M0614,2026,event,2026-01-01,35.00,35.00
    unexpected: M0807,2026,fee,2026-01-01,60.00,0.00
  reminders.csv: 20 of 27 expected rows found, 8 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    missing:    M0807,2026,1,35.00,0.00
    missing:    M4406,2026,1,20.00,0.00
    missing:    M5449,2026,1,100.00,0.00
    missing:    M6549,2026,1,75.00,0.00
    missing:    M6670,2026,1,25.00,0.00
    missing:    M7221,2026,1,20.00,0.00
    unexpected: M0075,2026,1,120.00,0.00
    unexpected: M1824,2026,1,60.00,0.00
    unexpected: M1876,2026,1,80.00,0.00
    unexpected: M4750,2026,1,40.00,0.00
    unexpected: M5058,2026,1,80.00,0.00
    unexpected: M5449,2026,1,80.00,0.00
    unexpected: M6549,2026,1,40.00,0.00
    unexpected: M6948,2026,1,40.00,0.00
  letters/M0200.txt: missing
  letters/M0807.txt: missing
  letters/M4406.txt: missing
  letters/M5449.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M6549.txt: differs
    line 11: expected '  2026 event 35.00', got ''
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters: unexpected files ['M0075.txt', 'M1824.txt', 'M1876.txt', 'M4750.txt', 'M5058.txt', 'M6948.txt']
  journal.csv: 92 of 202 expected rows found, 186 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    90,2026-01-01,1100,3200,35.00,Event E03 M6549
    missing:    91,2026-01-01,1100,3200,35.00,Event E03 M8078
    missing:    92,2026-01-01,2000,1100,12.50,Credit used M0200
    missing:    93,2026-01-01,2000,1100,40.00,Credit used M1740
    unexpected: 86,2026-01-01,1100,3200,35.00,Event E03 M2332
    unexpected: 87,2026-01-01,1100,3200,35.00,Event E03 M6549
    unexpected: 88,2026-01-01,1100,3200,35.00,Event E03 M8078
    unexpected: 89,2026-01-01,1100,3200,35.00,Event E03 M0614
    unexpected: 90,2026-01-01,1100,3200,35.00,Event E03 M6290
    unexpected: 91,2026-01-01,1100,3200,35.00,Event E03 M0075
    unexpected: 92,2026-01-13,1020,2100,50.00,Unassigned B1038
    unexpected: 93,2026-01-15,1020,1100,120.00,Payment B1011
  trial_balance.csv: 5 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5508.00,2193.81,3314.19
    unexpected: 1020,13631.00,7876.40,5754.60
    unexpected: 1100,11910.00,4500.00,7410.00
    unexpected: 2000,10.00,222.50,-212.50
    unexpected: 2100,0.00,1438.00,-1438.00
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3200,0.00,380.00,-380.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7030.0, "expenses": 5560.21, "result": 1469.79, "balances": {"1000": 3314.19, "1020": 5754.6, "1100": 7410.0, "2000": -212.5, "2100": -1438.0}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '210.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M1966-2026', '120.00', 'MD0005-2026', '2026-12-04', 'Ines Huber', 'CH5616756125880314676')
    unexpected: ('Tx', 'RCUR', 'M9015-2026', '90.00', 'MD0006-2026', '2026-12-04', 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 0 of 1 expected rows found, 2 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
    unexpected: MD0005,M1966,FRST,120.00
    unexpected: MD0006,M9015,RCUR,90.00
  event_participants.csv: 35 of 42 expected rows found, 7 unexpected rows
    missing:    E02,G0011,,Peter Baumgartner,place,50.00
    missing:    E02,G0007,,Jonas Fischer,place,50.00
    missing:    E03,G0021,,Ines Fischer,place,30.00
    missing:    E03,G0030,,Yannick Bösch,place,30.00
    missing:    E03,G0038,,Zoe Brunner,place,30.00
    missing:    E03,G0025,,Urs Lüthi,place,30.00
    missing:    E04,G0040,,Laura Studer,place,40.00
    unexpected: E02,G0007,,Jonas Fischer,place,0.00
    unexpected: E02,G0011,,Peter Baumgartner,place,0.00
    unexpected: E03,G0021,,Ines Fischer,place,0.00
    unexpected: E03,G0025,,Urs Lüthi,place,0.00
    unexpected: E03,G0030,,Yannick Bösch,place,0.00
    unexpected: E03,G0038,,Zoe Brunner,place,0.00
    unexpected: E04,G0040,,Laura Studer,place,0.00
  events_summary.csv: 1 of 4 expected rows found, 3 unexpected rows
    missing:    E02,Ski day,2026-10-22,8,8,0,100.00,100.00
    missing:    E03,General assembly dinner,2026-01-01,13,13,5,210.00,120.00
    missing:    E04,General assembly dinner,2026-05-01,4,3,0,20.00,40.00
    unexpected: E02,Ski day,2026-10-22,8,8,0,100.00,0.00
    unexpected: E03,General assembly dinner,2026-01-01,13,13,5,210.00,0.00
    unexpected: E04,General assembly dinner,2026-05-01,4,3,0,20.00,0.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1}, "joined_in_year": 7, "left_in_year": 0, "fees_billed": 6650.0, "fees_collected": 4290.0, "open_total": 2960.0, "open_previous_years": 170.0, "event_income": 380.0, "unassigned_receipts": 1438.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5327

```
