# Check (solo session 4)

Acceptance: 0 of 3 data sets exact, mean 0.6367

```
43,2026,fee,40.00
    missing:    B1032,2026-10-21,M6483,R-40,2026,fee,30.00
    unexpected: B1014,2026-05-18,M3237,R-42,2026,fee,100.00
    unexpected: B1013,2026-07-28,M3156,R-40,2026,fee,80.00
    unexpected: B1018,2026-08-03,M3631,R-43,2024,event,100.00
    unexpected: B1032,2026-10-21,M6483,R-40,2026,fee,40.00
    unexpected: ,2026-11-17,M0216,R-47,2026,fee,5.00
  credits.csv: 2 of 4 expected rows found, 1 unexpected rows
    missing:    M3156,20.00
    missing:    M6483,10.00
    unexpected: M0216,5.00
  owed.csv: 29 of 34 expected rows found, 7 unexpected rows
    missing:    M3237,5.00
    missing:    M6501,70.00
    missing:    M7263,85.00
    missing:    M8150,80.00
    missing:    M9561,100.00
    unexpected: M2422,25.00
    unexpected: M3237,25.00
    unexpected: M3631,40.00
    unexpected: M6501,60.00
    unexpected: M7263,75.00
    unexpected: M8150,115.00
    unexpected: M9561,80.00
  open_items.csv: 34 of 43 expected rows found, 89 unexpected rows
    missing:    M0988,2026,fee,2026-03-22,80.00,80.00
    missing:    M3237,2026,event,2026-09-15,25.00,5.00
    missing:    M6501,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M6534,2026,fee,2026-01-01,30.00,30.00
    missing:    M7263,2026,reminder_fee,2026-11-17,10.00,10.00
    missing:    M7629,2026,fee,2026-05-04,80.00,80.00
    missing:    M9006,2026,fee,2026-02-14,80.00,80.00
    missing:    M9045,2026,fee,2026-02-28,80.00,80.00
    unexpected: M0038,2026,fee,2026-01-01,80.00,0.00
    unexpected: M0038,2026,event,2026-01-21,20.00,0.00
    unexpected: M0216,2026,fee,2026-01-01,30.00,0.00
    unexpected: M0579,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0698,2025,fee,2025-01-01,80.00,0.00
    unexpected: M0698,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0728,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0752,2026,fee,2026-01-01,60.00,0.00
  reminders.csv: 20 of 21 expected rows found, 7 unexpected rows
    missing:    M8150,2026,1,80.00,0.00
    unexpected: M1115,2026,1,120.00,0.00
    unexpected: M3631,2026,1,40.00,0.00
    unexpected: M3893,2026,1,40.00,0.00
    unexpected: M8150,2026,1,115.00,0.00
    unexpected: M9006,2026,1,80.00,0.00
    unexpected: M9045,2026,1,80.00,0.00
    unexpected: M9849,2026,1,40.00,0.00
  letters/M8150.txt: differs
    line 11: expected '', got '  2026 event 35.00'
  letters: unexpected files ['M1115.txt', 'M3631.txt', 'M3893.txt', 'M9006.txt', 'M9045.txt', 'M9849.txt']
  journal.csv: 0 of 200 expected rows found, 198 unexpected rows
    missing:    1,2026-01-01,1000,9100,3719.00,Opening balance
    missing:    2,2026-01-01,1020,9100,12864.00,Opening balance
    missing:    3,2026-01-01,1100,9100,590.00,Opening balance
    missing:    4,2026-01-01,9100,2000,10.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0038
    missing:    6,2026-01-01,1100,3000,30.00,Fee 2026 M0216
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0579
    missing:    8,2026-01-01,1100,3000,40.00,Fee 2026 M0637
    unexpected: 1,,1020,1100,5.00,Payment 
    unexpected: 2,,1020,1100,80.00,Payment B1050
    unexpected: 3,,1020,1100,80.00,Payment B1044
    unexpected: 4,,1020,1100,60.00,Payment B1028
    unexpected: 5,,1020,1100,40.00,Payment B1025
    unexpected: 6,,1020,1100,40.00,Payment B1023
    unexpected: 7,,1020,1100,60.00,Payment B1043
    unexpected: 8,,1020,1100,210.00,Payment B1001
  trial_balance.csv: 6 of 13 expected rows found, 5 unexpected rows
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3000,0.00,6650.00,-6650.00
    missing:    3100,0.00,40.00,-40.00
    missing:    3200,0.00,845.00,-845.00
    unexpected: 1020,18289.00,4356.40,13932.60
    unexpected: 1100,9055.00,5370.00,3685.00
    unexpected: 2000,5.00,70.00,-65.00
    unexpected: 3000,0.00,7690.00,-7690.00
    unexpected: 3200,0.00,1165.00,-1165.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {"year": 2026, "income": 8855.0, "expenses": 5526.15, "result": 3328.85, "balances": {"1000": 2939.25, "1020": 13932.6, "1100": 3685.0, "2000": -65.0, "2100": 0.0}}
  collections.csv: 5 of 5 expected rows found, 0 unexpected rows, order differs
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
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 5530.0, "open_total": 2320.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-10-29,M7116,delete,done
    unexpected: P001,2026-10-29,M7116,delete,deleted
  privacy/M2026.json: differs
SET ds155: NOT OK (0.612) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy
  allocations.csv: 77 of 96 expected rows found, 11 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    ,2026-01-01,M9637,R-47,2026,fee,30.00
    missing:    B1063,2026-01-24,M9505,R-42,2026,fee,40.00
    missing:    B1063,2026-01-24,M9505,R-42,2026,credit,50.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,fee,30.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,event,20.00
    missing:    B1066,2026-02-13,M9637,R-40,2026,credit,10.00
    unexpected: B1063,2026-01-24,M9505,R-42,2026,fee,90.00
    unexpected: B1066,2026-02-13,M9637,R-40,2026,fee,60.00
    unexpected: B1040,2026-03-19,M7045,R-40,2025,fee,140.00
    unexpected: B1006,2026-03-20,M1856,R-40,2026,fee,130.00
    unexpected: B1054,2026-06-25,M8366,R-40,2026,event,120.00
    unexpected: B1010,2026-08-26,M3310,R-41,2026,credit,80.00
    unexpected: B1018,2026-10-06,M3897,R-42,2024,fee,30.00
    unexpected: B1061,2026-10-09,M9376,R-42,2026,fee,90.00
  credits.csv: 2 of 9 expected rows found, 3 unexpected rows
    missing:    M1856,50.00
    missing:    M2922,80.00
    missing:    M2930,85.00
    missing:    M8366,95.00
    missing:    M9376,50.00
    missing:    M9505,50.00
    missing:    M9637,10.00
    unexpected: M2930,200.00
    unexpected: M3310,80.00
    unexpected: M9637,30.00
  owed.csv: 28 of 32 expected rows found, 8 unexpected rows
    missing:    M0519,15.00
    missing:    M1070,130.00
    missing:    M8302,70.00
    missing:    M9673,50.00
    unexpected: M0519,35.00
    unexpected: M1070,120.00
    unexpected: M3897,20.00
    unexpected: M4915,20.00
    unexpected: M7045,120.00
    unexpected: M8302,60.00
    unexpected: M9637,20.00
    unexpected: M9673,40.00
  open_items.csv: 32 of 43 expected rows found, 99 unexpected rows
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    missing:    M4508,2026,fee,2026-08-20,40.00,40.00
    missing:    M6799,2026,fee,2026-06-07,60.00,60.00
    missing:    M7434,2026,fee,2026-01-01,50.00,50.00
    unexpected: M0041,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0079,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0079,2026,event,2026-06-26,25.00,0.00
    unexpected: M0213,2026,fee,2026-01-01,40.00,0.00
    unexpected: M0213,2026,event,2026-05-15,35.00,0.00
    unexpected: M0307,2025,reminder_fee,2025-01-01,40.00,0.00
    unexpected: M0307,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0363,2026,fee,2026-01-01,60.00,20.00
  reminders.csv: 19 of 20 expected rows found, 5 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    unexpected: M0363,2026,1,20.00,0.00
    unexpected: M3897,2026,1,20.00,0.00
    unexpected: M6524,2026,1,60.00,0.00
    unexpected: M6823,2026,1,120.00,0.00
    unexpected: M7045,2026,1,120.00,0.00
  letters/M0363.txt: differs
    line 10: expected '  2024 reminder_fee 40.00', got '  2026 fee 20.00'
  letters: unexpected files ['M3897.txt', 'M6524.txt', 'M6823.txt', 'M7045.txt']
  journal.csv: 0 of 223 expected rows found, 215 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
    unexpected: 1,,1020,1100,145.00,Payment 
    unexpected: 2,,1020,1100,120.00,Payment B1048
    unexpected: 3,,1020,1100,60.00,Payment B1017
    unexpected: 4,,1020,1100,90.00,Payment B1063
    unexpected: 5,,1020,1100,80.00,Payment B1023
    unexpected: 6,,1020,1100,120.00,Payment B1059
    unexpected: 7,,1020,1100,120.00,Payment B1007
    unexpected: 8,,1020,1100,60.00,Payment B1066
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1020,17310.00,3906.87,13403.13
    unexpected: 1100,9180.00,6420.00,2760.00
    unexpected: 2000,145.00,430.00,-285.00
    unexpected: 3000,0.00,7830.00,-7830.00
    unexpected: 3100,0.00,280.00,-280.00
    unexpected: 3200,0.00,930.00,-930.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 9040.0, "expenses": 5746.0, "result": 3294.0, "balances": {"1000": 3773.87, "1020": 13403.13, "1100": 2760.0, "2000": -285.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '215.00')
    unexpected: ('Tx', 'RCUR', 'M0519-2026', '35.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
  collections.csv: 2 of 3 expected rows found, 1 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    unexpected: MD0009,M0519,RCUR,35.00
  event_participants.csv: 39 of 54 expected rows found, 2 unexpected rows
    missing:    E01,G0009,M5509,,cancelled,0.00
    missing:    E01,G0001,,Sabine Hofstetter,cancelled,0.00
    missing:    E01,G0002,M8582,,cancelled,0.00
    missing:    E02,G0029,M8141,,cancelled,0.00
    missing:    E02,G0021,M1856,,cancelled,0.00
    missing:    E02,G0015,,Katrin Keller,cancelled,0.00
    missing:    E02,G0026,,Clara Schmid,cancelled,0.00
    missing:    E03,G0039,M5886,,cancelled,0.00
    unexpected: E04,G0050,M0519,,place,0.00
    unexpected: E04,G0054,,Peter Bösch,place,0.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-14,4,4,1,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 6175.0, "open_total": 2190.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 0.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.657) wrong outputs: fees.csv, allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy_log.csv, privacy
  fees.csv: 100 of 100 expected rows found, 1 unexpected rows
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
  allocations.csv: 75 of 86 expected rows found, 8 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1015,2026-01-17,M2033,R-40,2024,fee,20.00
    missing:    B1015,2026-01-17,M2033,R-40,2026,fee,80.00
    missing:    B1050,2026-08-12,M8380,R-42,2024,fee,10.00
    missing:    B1050,2026-08-12,M8380,R-42,2026,fee,25.00
    missing:    B1035,2026-08-16,M5058,R-43,2026,fee,80.00
    missing:    B1035,2026-08-16,M5058,R-43,2026,credit,20.00
    unexpected: B1015,2026-01-17,M2033,R-40,2024,fee,100.00
    unexpected: B1050,2026-08-12,M8380,R-42,2024,fee,35.00
    unexpected: B1035,2026-08-16,M5058,R-43,2026,fee,100.00
    unexpected: B1064,2026-10-25,M9884,R-40,2026,fee,30.00
    unexpected: B1029,2026-11-07,M4349,R-41,2026,event,35.00
    unexpected: B1029,2026-11-07,M4406,R-41,2026,fee,5.00
    unexpected: ,2026-12-04,M0200,R-47,2026,fee,12.50
    unexpected: ,2026-12-04,M1740,R-47,2026,fee,40.00
  credits.csv: 2 of 5 expected rows found, 2 unexpected rows
    missing:    M1740,200.00
    missing:    M5058,20.00
    missing:    M9884,10.00
    unexpected: M0200,12.50
    unexpected: M1740,240.00
  owed.csv: 27 of 33 expected rows found, 9 unexpected rows
    missing:    M4002,170.00
    missing:    M4406,20.00
    missing:    M5227,20.00
    missing:    M5789,60.00
    missing:    M9772,70.00
    missing:    M9902,50.00
    unexpected: M1116,60.00
    unexpected: M2033,80.00
    unexpected: M4002,160.00
    unexpected: M4406,55.00
    unexpected: M5227,55.00
    unexpected: M5789,50.00
    unexpected: M8380,25.00
    unexpected: M9772,60.00
  open_items.csv: 35 of 44 expected rows found, 90 unexpected rows
    missing:    M4002,2026,fee,2026-08-06,40.00,40.00
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M4406,2026,fee,2026-01-01,60.00,20.00
    missing:    M5789,2026,fee,2026-01-01,40.00,40.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M7221,2026,fee,2026-01-01,20.00,20.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9902,2026,fee,2026-01-01,30.00,30.00
    unexpected: M0027,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0075,2026,fee,2026-01-01,120.00,0.00
    unexpected: M0091,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0575,2026,fee,2026-01-01,80.00,0.00
    unexpected: M0614,2026,fee,2026-01-01,80.00,0.00
    unexpected: M0614,2026,event,2026-01-01,35.00,0.00
    unexpected: M1116,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1326,2026,fee,2026-01-01,60.00,0.00
  reminders.csv: 26 of 27 expected rows found, 3 unexpected rows
    missing:    M4406,2026,1,20.00,0.00
    unexpected: M2033,2026,1,80.00,0.00
    unexpected: M4406,2026,1,55.00,0.00
    unexpected: M8380,2026,1,25.00,0.00
  letters/M4406.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 55.00'
  letters: unexpected files ['M2033.txt', 'M8380.txt']
  journal.csv: 0 of 202 expected rows found, 204 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,,1020,1100,52.50,Payment 
    unexpected: 2,,1020,1100,120.00,Payment B1011
    unexpected: 3,,1020,1100,100.00,Payment B1015
    unexpected: 4,,1020,1100,120.00,Payment B1031
    unexpected: 5,,1020,1100,120.00,Payment B1061
    unexpected: 6,,1020,1100,80.00,Payment B1043
    unexpected: 7,,1020,1100,120.00,Payment B1001
    unexpected: 8,,1020,1100,60.00,Payment B1010
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1020,13055.50,3366.40,9689.10
    unexpected: 1100,8750.00,5145.00,3605.00
    unexpected: 2000,52.50,492.50,-440.00
    unexpected: 3000,0.00,7780.00,-7780.00
    unexpected: 3100,0.00,120.00,-120.00
    unexpected: 3200,0.00,730.00,-730.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 8630.0, "expenses": 5560.21, "result": 3069.79, "balances": {"1000": 3574.19, "1020": 9689.1, "1100": 3605.0, "2000": -440.0, "2100": 0.0}}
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6650.0, "fees_collected": 5532.5, "open_total": 2317.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 0.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P003,2026-11-29,M4984,delete,done
    unexpected: P003,2026-11-29,M4984,delete,deleted
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.6367

```
