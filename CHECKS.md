# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.6842

```
 11: expected '  2026 reminder_fee 10.00', got '  2026 event 35.00'
  letters/M6534.txt: differs
    line 11: expected '', got '  2026 event 20.00'
  letters/M6734.txt: differs
    line 11: expected '', got '  2026 event 35.00'
  letters/M7263.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M8150.txt: differs
    line 11: expected '', got '  2026 event 35.00'
  letters/M9561.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters: unexpected files ['M1393.txt']
  journal.csv: 78 of 200 expected rows found, 108 unexpected rows
    missing:    79,2026-01-07,1020,1100,80.00,Payment B1050
    missing:    80,2026-01-13,1020,1100,80.00,Payment B1044
    missing:    81,2026-01-18,1020,2100,80.00,Unassigned B1058
    missing:    82,2026-01-21,1100,3200,20.00,Event E01 M0038
    missing:    83,2026-01-21,1100,3200,20.00,Event E01 M2477
    missing:    84,2026-01-21,1000,3200,30.00,Event E01 guest G0002
    missing:    85,2026-01-26,1020,1100,60.00,Payment B1028
    missing:    86,2026-01-28,1020,1100,40.00,Payment B1025
    unexpected: 79,2026-01-01,2000,1100,5.00,Credit used M2199
    unexpected: 80,2026-01-07,1020,1100,80.00,Payment B1050
    unexpected: 81,2026-01-13,1020,1100,80.00,Payment B1044
    unexpected: 82,2026-01-18,1020,2100,80.00,Unassigned B1058
    unexpected: 83,2026-01-21,1000,3200,30.00,Event E01 guest G0002
    unexpected: 84,2026-01-26,1020,1100,60.00,Payment B1028
    unexpected: 85,2026-01-28,1020,1100,40.00,Payment B1025
    unexpected: 86,2026-02-04,4100,1000,95.98,Receipt R008 Insurance
  trial_balance.csv: 10 of 13 expected rows found, 3 unexpected rows
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1100,7280.00,5340.00,1940.00
    unexpected: 2000,10.00,100.00,-90.00
    unexpected: 3200,0.00,390.00,-390.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 0, "expenses": 5526.15, "result": -5526.15, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 1940.0, "2000": -90.0, "2100": -1116.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    missing:    ('Tx', 'RCUR', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', '', '2027-01-15')
  event_participants.csv: 39 of 55 expected rows found, 0 unexpected rows
    missing:    E01,G0003,M0728,,cancelled,0.00
    missing:    E01,G0004,M8265,,cancelled,0.00
    missing:    E01,G0006,M0902,,cancelled,0.00
    missing:    E02,G0020,,Felix Meier,cancelled,0.00
    missing:    E02,G0011,,Rosa Schmid,cancelled,0.00
    missing:    E02,G0012,M0752,,cancelled,0.00
    missing:    E03,G0029,M9798,,cancelled,0.00
    missing:    E03,G0040,M8150,,cancelled,0.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4790.0, "open_total": 2775.0, "open_previous_years": 160.0, "event_income": 390.0, "unassigned_receipts": 1116.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-10-29,M7116,delete,done
    unexpected: P001,2026-10-29,M7116,delete,deleted
  privacy/M2026.json: differs
SET ds155: NOT OK (0.652) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 89 of 96 expected rows found, 12 unexpected rows
    missing:    B1066,2026-02-13,M9637,R-40,2026,event,20.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    missing:    B1074,2026-04-03,M8842,R-45,2026,credit,60.00
    missing:    B1001,2026-04-10,M0363,R-41,2024,reminder_fee,80.00
    missing:    B1054,2026-06-25,M8366,R-40,2026,event,25.00
    missing:    B1054,2026-06-25,M8366,R-40,2026,credit,95.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
    unexpected: B1066,2026-02-13,M9637,R-40,2026,credit,30.00
    unexpected: B1074,2026-04-03,M7480,R-45,2026,credit,60.00
    unexpected: B1001,2026-04-10,M0307,R-41,2026,event,20.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,60.00
    unexpected: B1054,2026-06-25,M8366,R-40,2026,credit,120.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,fee,80.00
    unexpected: B1004,2026-08-08,M1054,R-41,2026,event,25.00
    unexpected: B1004,2026-08-08,M1070,R-41,2026,fee,100.00
  unmatched.csv: 19 of 20 expected rows found, 0 unexpected rows
    missing:    B1004,2026-08-08,260.00,Felix Weber,Familie Weber Beitrag 2026,no_match
  credits.csv: 3 of 9 expected rows found, 3 unexpected rows
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M7480,60.00
    missing:    M8366,95.00
    missing:    M8842,60.00
    missing:    M9637,10.00
    unexpected: M7480,120.00
    unexpected: M8366,120.00
    unexpected: M9637,30.00
  owed.csv: 24 of 32 expected rows found, 10 unexpected rows
    missing:    M0363,60.00
    missing:    M0519,15.00
    missing:    M1054,105.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M7984,35.00
    missing:    M8302,70.00
    missing:    M9673,50.00
    unexpected: M0363,80.00
    unexpected: M0519,35.00
    unexpected: M1005,55.00
    unexpected: M1161,5.00
    unexpected: M4232,25.00
    unexpected: M4915,20.00
    unexpected: M7984,85.00
    unexpected: M8302,60.00
  open_items.csv: 34 of 43 expected rows found, 10 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,event,2026-03-13,20.00,20.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    missing:    M8302,2026,reminder_fee,2026-11-08,10.00,10.00
    unexpected: M0363,2024,reminder_fee,2024-01-01,120.00,60.00
    unexpected: M0519,2026,event,2026-12-14,20.00,20.00
    unexpected: M1005,2026,event,2026-03-13,20.00,20.00
    unexpected: M1005,2026,event,2026-05-15,35.00,35.00
    unexpected: M1161,2026,event,2026-12-14,20.00,5.00
    unexpected: M4232,2026,event,2026-06-26,25.00,25.00
    unexpected: M4915,2026,event,2026-12-14,20.00,20.00
    unexpected: M7984,2026,event,2026-06-26,25.00,25.00
  reminders.csv: 15 of 20 expected rows found, 2 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M7984,2026,1,35.00,0.00
    unexpected: M0363,2026,1,80.00,0.00
    unexpected: M7984,2026,1,85.00,0.00
  letters/M0363.txt: differs
    line 10: expected '  2024 reminder_fee 40.00', got '  2024 reminder_fee 60.00'
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M7984.txt: differs
    line 11: expected '', got '  2026 event 25.00'
  letters/M8302.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9673.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  journal.csv: 105 of 223 expected rows found, 94 unexpected rows
    missing:    84,2026-01-01,2000,1100,115.00,Credit used M2930
    missing:    85,2026-01-01,2000,1100,30.00,Credit used M9637
    missing:    98,2026-02-13,1020,1100,50.00,Payment B1066
    missing:    99,2026-02-13,1020,2000,10.00,Credit B1066
    missing:    110,2026-03-13,1100,3200,20.00,Event E01 M1070
    missing:    111,2026-03-13,1100,3200,20.00,Event E01 M1321
    missing:    112,2026-03-13,1100,3200,20.00,Event E01 M1845
    missing:    113,2026-03-13,1100,3200,20.00,Event E01 M7282
    unexpected: 84,2026-01-01,2000,1100,30.00,Credit used M9637
    unexpected: 85,2026-01-01,2000,1100,200.00,Credit used M2930
    unexpected: 98,2026-02-13,1020,1100,30.00,Payment B1066
    unexpected: 99,2026-02-13,1020,2000,30.00,Credit B1066
    unexpected: 110,2026-03-13,1000,3200,40.00,Event E01 guest G0005
    unexpected: 111,2026-03-13,1000,3200,40.00,Event E01 guest G0011
    unexpected: 112,2026-03-14,1100,3000,80.00,Fee 2026 M4915
    unexpected: 113,2026-03-19,1020,1100,140.00,Payment B1040
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5713.00,1839.13,3873.87
    unexpected: 1020,18471.00,3906.87,14564.13
    unexpected: 1100,7450.00,6320.00,1130.00
    unexpected: 2000,230.00,650.00,-420.00
    unexpected: 2100,0.00,1126.00,-1126.00
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3200,0.00,370.00,-370.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 0, "expenses": 5746.0, "result": -5746.0, "balances": {"1000": 3873.87, "1020": 14564.13, "1100": 1130.0, "2000": -420.0, "2100": -1126.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '215.00')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,35.00
  event_participants.csv: 38 of 54 expected rows found, 3 unexpected rows
    missing:    E01,G0009,M5509,,cancelled,0.00
    missing:    E01,G0001,,Sabine Hofstetter,cancelled,0.00
    missing:    E01,G0002,M8582,,cancelled,0.00
    missing:    E02,G0029,M8141,,cancelled,0.00
    missing:    E02,G0021,M1856,,cancelled,0.00
    missing:    E02,G0015,,Katrin Keller,cancelled,0.00
    missing:    E02,G0026,,Clara Schmid,cancelled,0.00
    missing:    E03,G0039,M5886,,cancelled,0.00
    unexpected: E04,G0049,,Olivia Schneider,place,50.00
    unexpected: E04,G0050,M0519,,place,20.00
    unexpected: E04,G0054,,Peter Bösch,place,50.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,20.00,100.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5655.0, "open_total": 2005.0, "open_previous_years": 60.0, "event_income": 370.0, "unassigned_receipts": 1126.0}
  privacy/M9673.json: differs
SET ds166: NOT OK (0.729) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy_log.csv
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 85 of 86 expected rows found, 5 unexpected rows
    missing:    B1029,2026-11-07,M4406,R-41,2026,fee,40.00
    unexpected: B1005,2026-05-09,M0200,R-43,2026,fee,67.50
    unexpected: B1005,2026-05-09,M0200,R-43,2026,event,12.50
    unexpected: B1029,2026-11-07,M4349,R-41,2026,event,35.00
    unexpected: B1029,2026-11-07,M4406,R-41,2026,fee,5.00
    unexpected: ,2026-12-04,M0200,R-47,2026,event,12.50
  unmatched.csv: 15 of 16 expected rows found, 0 unexpected rows
    missing:    B1005,2026-05-09,80.00,Quirin Meier,Meire Quirin Jahresbeitrag,no_match
  credits.csv: 4 of 5 expected rows found, 1 unexpected rows
    missing:    M1740,200.00
    unexpected: M1740,40.00
  owed.csv: 25 of 33 expected rows found, 13 unexpected rows
    missing:    M0200,92.50
    missing:    M4002,170.00
    missing:    M4406,20.00
    missing:    M5227,20.00
    missing:    M5756,60.00
    missing:    M5789,60.00
    missing:    M9772,70.00
    missing:    M9902,50.00
    unexpected: M1116,60.00
    unexpected: M1824,60.00
    unexpected: M2800,20.00
    unexpected: M4002,160.00
    unexpected: M4406,55.00
    unexpected: M5227,55.00
    unexpected: M5756,95.00
    unexpected: M5789,85.00
  open_items.csv: 37 of 44 expected rows found, 12 unexpected rows
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9902,2026,reminder_fee,2026-12-04,20.00,20.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1824,2026,event,2026-01-01,35.00,35.00
    unexpected: M1824,2026,event,2026-04-04,25.00,25.00
    unexpected: M2800,2026,event,2026-05-01,20.00,20.00
    unexpected: M4406,2026,fee,2026-01-01,60.00,55.00
    unexpected: M5227,2026,event,2026-01-01,35.00,35.00
    unexpected: M5756,2026,event,2026-01-01,35.00,35.00
    unexpected: M5789,2026,event,2026-01-01,35.00,35.00
  reminders.csv: 22 of 27 expected rows found, 4 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    missing:    M4406,2026,1,20.00,0.00
    missing:    M5756,2026,1,60.00,0.00
    missing:    M5789,2026,2,50.00,10.00
    missing:    M9902,2026,3,30.00,20.00
    unexpected: M4406,2026,1,55.00,0.00
    unexpected: M5756,2026,1,95.00,0.00
    unexpected: M5789,2026,2,85.00,10.00
    unexpected: M9902,2026,3,65.00,20.00
  letters/M0200.txt: missing
  letters/M4002.txt: differs
    line 13: expected '', got '  2026 reminder_fee 10.00'
  letters/M4406.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 55.00'
  letters/M5756.txt: differs
    line 11: expected '', got '  2026 event 35.00'
  letters/M5789.txt: differs
    line 12: expected '  2026 reminder_fee 10.00', got '  2026 event 35.00'
  letters/M9772.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M9902.txt: differs
    line 11: expected '  2026 reminder_fee 20.00', got '  2026 event 35.00'
  journal.csv: 85 of 202 expected rows found, 104 unexpected rows
    missing:    86,2026-01-01,1100,3200,35.00,Event E03 M0075
    missing:    87,2026-01-01,1100,3200,35.00,Event E03 M0614
    missing:    88,2026-01-01,1100,3200,35.00,Event E03 M2332
    missing:    89,2026-01-01,1100,3200,35.00,Event E03 M6290
    missing:    90,2026-01-01,1100,3200,35.00,Event E03 M6549
    missing:    91,2026-01-01,1100,3200,35.00,Event E03 M8078
    missing:    92,2026-01-01,2000,1100,12.50,Credit used M0200
    missing:    93,2026-01-01,2000,1100,40.00,Credit used M1740
    unexpected: 86,2026-01-01,2000,1100,12.50,Credit used M0200
    unexpected: 87,2026-01-01,2000,1100,200.00,Credit used M1740
    unexpected: 88,2026-01-01,1000,3200,30.00,Event E03 guest G0021
    unexpected: 89,2026-01-01,1000,3200,30.00,Event E03 guest G0025
    unexpected: 90,2026-01-01,1000,3200,30.00,Event E03 guest G0030
    unexpected: 91,2026-01-01,1000,3200,30.00,Event E03 guest G0038
    unexpected: 92,2026-01-13,1020,2100,50.00,Unassigned B1038
    unexpected: 93,2026-01-15,1020,1100,120.00,Payment B1011
  trial_balance.csv: 8 of 13 expected rows found, 5 unexpected rows
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1100,7080.00,5302.50,1777.50
    unexpected: 2000,212.50,522.50,-310.00
    unexpected: 2100,0.00,908.00,-908.00
    unexpected: 3000,0.00,6650.00,-6650.00
    unexpected: 3200,0.00,260.00,-260.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 0, "expenses": 5560.21, "result": -5560.21, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 1777.5, "2000": -310.0, "2100": -908.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('PmtInf', '', '2027-01-15')
  event_participants.csv: 33 of 42 expected rows found, 0 unexpected rows
    missing:    E01,G0006,M4551,,cancelled,0.00
    missing:    E01,G0004,M6627,,cancelled,0.00
    missing:    E02,G0016,M5756,,cancelled,0.00
    missing:    E02,G0013,,Quirin Steiner,cancelled,0.00
    missing:    E02,G0010,M1876,,cancelled,0.00
    missing:    E02,G0017,M9870,,cancelled,0.00
    missing:    E02,G0019,M1824,,cancelled,0.00
    missing:    E03,G0036,M9930,,cancelled,0.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 4785.0, "open_total": 2590.0, "open_previous_years": 205.0, "event_income": 260.0, "unassigned_receipts": 908.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
ACCEPTANCE exact=0 of=3 mean=0.6842

```
