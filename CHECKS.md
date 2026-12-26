# Check (solo session 3)

Acceptance: 0 of 3 data sets exact, mean 0.3018

```
M1161,60.00
    unexpected: M1321,60.00
  open_items.csv: 0 of 43 expected rows found, 226 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M0519,2026,event,2026-05-15,35.00,15.00
    missing:    M0841,2026,fee,2026-01-01,20.00,20.00
    missing:    M1019,2026,event,2026-05-15,35.00,35.00
    missing:    M1019,2026,event,2026-06-26,25.00,25.00
    missing:    M1054,2026,fee,2026-06-17,80.00,80.00
    missing:    M1054,2026,event,2026-06-26,25.00,25.00
    unexpected: M0041,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0041,2026,fee,2026-07-01,60.00,0.00
    unexpected: M0041,2026,credit,2026-04-10,300.00,300.00
    unexpected: M0079,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0079,2026,fee,2026-07-01,60.00,0.00
    unexpected: M0079,2026,credit,2026-04-10,180.00,180.00
    unexpected: M0213,2026,fee,2026-01-01,20.00,0.00
    unexpected: M0213,2026,fee,2026-07-01,20.00,0.00
  reminders.csv: 10 of 20 expected rows found, 21 unexpected rows
    missing:    M0841,2026,1,20.00,0.00
    missing:    M1054,2026,1,105.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M1321,2026,1,80.00,0.00
    missing:    M1845,2026,1,165.00,0.00
    missing:    M3402,2026,1,100.00,0.00
    missing:    M7434,2026,1,50.00,0.00
    unexpected: M0537,2026,1,20.00,0.00
    unexpected: M0841,2026,1,60.00,0.00
    unexpected: M1005,2026,1,60.00,0.00
    unexpected: M1054,2026,1,80.00,0.00
    unexpected: M1070,2026,2,80.00,10.00
    unexpected: M1161,2026,1,60.00,0.00
    unexpected: M1321,2026,1,60.00,0.00
    unexpected: M1733,2026,1,60.00,0.00
  letters/M0363.txt: differs
    line 10: expected '  2024 reminder_fee 40.00', got '  2026 fee 30.00'
  letters/M0841.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 30.00'
  letters/M1054.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 40.00'
  letters/M1070.txt: differs
    line 10: expected '  2026 fee 100.00', got '  2026 fee 40.00'
  letters/M1161.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 30.00'
  letters/M1321.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M1845.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M3402.txt: differs
    line 10: expected '  2026 fee 100.00', got '  2026 fee 40.00'
  letters/M3564.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M3823.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M4467.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M6477.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 20.00'
  letters/M6799.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M7018.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M7434.txt: differs
    line 10: expected '  2026 fee 50.00', got '  2026 fee 30.00'
  letters/M7984.txt: missing
  letters/M8141.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M8302.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M9673.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 30.00'
  letters: unexpected files ['M0537.txt', 'M1005.txt', 'M1733.txt', 'M3310.txt', 'M3897.txt', 'M4232.txt', 'M5554.txt', 'M6257.txt']
  journal.csv: 0 of 223 expected rows found, 295 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
    unexpected: 1,,1020,1100,120.00,Payment B1048
    unexpected: 2,,1020,1100,60.00,Payment B1017
    unexpected: 3,,1020,1100,40.00,Payment B1063
    unexpected: 4,,1020,1100,80.00,Payment B1023
    unexpected: 5,,1020,1100,120.00,Payment B1059
    unexpected: 6,,1020,1100,120.00,Payment B1007
    unexpected: 7,,1020,1100,60.00,Payment B1066
    unexpected: 8,,1020,1100,120.00,Payment B1041
  trial_balance.csv: 0 of 13 expected rows found, 12 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
    unexpected: 1000,5613.00,1839.13,-3773.87
    unexpected: 1020,19825.00,3906.87,-15918.13
    unexpected: 1100,8560.00,6180.00,-2380.00
    unexpected: 2000,240.00,3280.00,3040.00
    unexpected: 3000,0.00,7870.00,7870.00
    unexpected: 3100,0.00,280.00,280.00
    unexpected: 3200,0.00,270.00,270.00
    unexpected: 4000,555.11,0.00,-555.11
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8420.0, "expenses": 5746.0, "result": 2674.0, "balances": {"1000": 3773.87, "1020": 15918.13, "1100": 2380.0, "2000": -3040.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '195.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('GrpHdr', 'CtrlSum', '30.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '31')
    unexpected: ('PmtInf', '', '2026-11-08')
  collections.csv: header expected ['mandate_id', 'member_id', 'sequence', 'amount'], got ['reference', 'member_id', 'type', 'amount']
  event_participants.csv: header expected ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'], got ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee', 'event_date', 'registered_at']
  events_summary.csv: header expected ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'], got ['event_id', 'name', 'date', 'capacity', 'places', 'waitlist', 'inc_mem', 'inc_guest']
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 31, "youth": 35, "student": 0, "pensioner": 18, "honorary": 1, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7000.0, "fees_collected": 5610.0, "open_total": 2130.0, "open_previous_years": 80.0, "event_income": 890.0, "unassigned_receipts": 3280.0}
  privacy_log.csv: header expected ['request_id', 'date', 'member_id', 'type', 'result'], got ['request_id', 'date', 'member_id', 'type']
  privacy/M3413.json: differs
  privacy/M8542.json: missing
  privacy/M9673.json: differs
  privacy: unexpected files ['M0041.json', 'M0079.json', 'M0307.json', 'M0363.json', 'M0387.json', 'M0519.json', 'M0841.json', 'M1005.json']
SET ds166: NOT OK (0.304) wrong outputs: members_current.csv, audit.csv, fees.csv, allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  members_current.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M4984,deleted,,1987-02-04,,,,,,F011,regular,1995-06-22,2026-02-05
    unexpected: M4984,Rosa,Weber,1987-02-04,Bahnhofstrasse 106,5400,Baden,rosa.weber42@example.ch,CH2857819802822929197,F011,regular,1995-06-22,2026-02-05
  audit.csv: 12 of 13 expected rows found, 0 unexpected rows
    missing:    2026-11-29,P003,M4984,*,,deleted
  fees.csv: 91 of 100 expected rows found, 10 unexpected rows
    missing:    M0091,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M3096,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M3265,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M3266,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
    missing:    M7985,2026,youth,adult,30.00,60.00,0.00,30.00,60.00
    missing:    M9015,2026,youth,adult,30.00,60.00,0.00,0.00,90.00
    missing:    M9875,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M9884,2026,youth,passive,30.00,20.00,0.00,0.00,50.00
    unexpected: M0091,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    unexpected: M1116,2026,adult,,60.00,0.00,0.00,0.00,60.00
    unexpected: M3096,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    unexpected: M3265,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M3266,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M7985,2026,adult,adult,60.00,60.00,0.00,60.00,60.00
    unexpected: M9015,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    unexpected: M9875,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
  allocations.csv: 0 of 86 expected rows found, 100 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1011,2026-01-15,M1575,R-40,2026,fee,120.00
    missing:    B1012,2026-01-17,M1740,R-40,2026,credit,40.00
    missing:    B1015,2026-01-17,M2033,R-40,2024,fee,20.00
    missing:    B1015,2026-01-17,M2033,R-40,2026,fee,80.00
    missing:    B1031,2026-01-17,M4730,R-42,2026,fee,120.00
    missing:    B1061,2026-01-22,M9870,R-40,2026,fee,120.00
    unexpected: B1011,2026-01-15,M1575,R-40,2026,fee,120.0
    unexpected: B1012,2026-01-17,M1740,R-40,2026,fee,40.0
    unexpected: B1015,2026-01-17,M2033,R-40,2024,fee,100.0
    unexpected: B1031,2026-01-17,M4730,R-42,2026,fee,120.0
    unexpected: B1061,2026-01-22,M9870,R-40,2026,fee,120.0
    unexpected: B1043,2026-02-11,M7317,R-40,2026,fee,80.0
    unexpected: B1001,2026-02-16,M0027,R-40,2026,fee,120.0
    unexpected: B1010,2026-02-16,M1326,R-40,2026,fee,60.0
  credits.csv: 5 of 5 expected rows found, 21 unexpected rows
    unexpected: M0200,12.50
    unexpected: M0575,140.00
    unexpected: M0614,60.00
    unexpected: M3001,220.00
    unexpected: M3096,140.00
    unexpected: M3248,80.00
    unexpected: M3265,20.00
    unexpected: M4349,180.00
  owed.csv: 17 of 33 expected rows found, 27 unexpected rows
    missing:    M0075,55.00
    missing:    M0200,92.50
    missing:    M0807,35.00
    missing:    M2332,35.00
    missing:    M2619,20.00
    missing:    M4002,170.00
    missing:    M5227,20.00
    missing:    M5449,100.00
    unexpected: M0091,20.00
    unexpected: M0200,80.00
    unexpected: M1116,60.00
    unexpected: M3266,40.00
    unexpected: M3395,40.00
    unexpected: M3562,60.00
    unexpected: M4002,160.00
    unexpected: M4502,30.00
  open_items.csv: 4 of 44 expected rows found, 222 unexpected rows
    missing:    M0075,2026,event,2026-01-01,35.00,35.00
    missing:    M0075,2026,event,2026-10-22,20.00,20.00
    missing:    M0169,2026,fee,2026-01-01,60.00,60.00
    missing:    M0200,2026,fee,2026-01-01,80.00,67.50
    missing:    M0200,2026,event,2026-04-04,25.00,25.00
    missing:    M0388,2026,fee,2026-01-01,120.00,120.00
    missing:    M0408,2026,fee,2026-01-01,120.00,120.00
    missing:    M0807,2026,fee,2026-01-01,60.00,35.00
    unexpected: M0027,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0027,2026,fee,2026-07-01,60.00,0.00
    unexpected: M0075,2026,fee,2026-01-01,60.00,0.00
    unexpected: M0075,2026,fee,2026-07-01,60.00,0.00
    unexpected: M0091,2026,fee,2026-01-01,40.00,0.00
    unexpected: M0091,2026,fee,2026-07-01,40.00,20.00
    unexpected: M0169,2026,fee,2026-01-01,30.00,30.00
    unexpected: M0169,2026,fee,2026-07-01,30.00,30.00
  reminders.csv: 19 of 27 expected rows found, 23 unexpected rows
    missing:    M0200,2026,1,92.50,0.00
    missing:    M0807,2026,1,35.00,0.00
    missing:    M5449,2026,1,100.00,0.00
    missing:    M5789,2026,2,50.00,10.00
    missing:    M6549,2026,1,75.00,0.00
    missing:    M6670,2026,1,25.00,0.00
    missing:    M7221,2026,1,20.00,0.00
    missing:    M9902,2026,3,30.00,20.00
    unexpected: M0091,2026,1,20.00,0.00
    unexpected: M0200,2026,1,80.00,0.00
    unexpected: M3266,2026,1,40.00,0.00
    unexpected: M3395,2026,1,40.00,0.00
    unexpected: M4502,2026,1,30.00,0.00
    unexpected: M5221,2026,1,60.00,0.00
    unexpected: M5449,2026,1,80.00,0.00
    unexpected: M5789,2026,2,70.00,10.00
  letters/M0169.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M0200.txt: differs
    line 10: expected '  2026 fee 67.50', got '  2026 fee 40.00'
  letters/M0388.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M0408.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M0807.txt: missing
  letters/M1196.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M2278.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 40.00'
  letters/M2680.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 20.00'
  letters/M3333.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M3340.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M5150.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M5169.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M5449.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 40.00'
  letters/M5583.txt: differs
    line 10: expected '  2026 fee 80.00', got '  2026 fee 40.00'
  letters/M5756.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M5789.txt: differs
    line 11: expected '  2026 fee 40.00', got '  2026 fee 30.00'
  letters/M6549.txt: differs
    line 10: expected '  2026 fee 40.00', got '  2026 fee 20.00'
  letters/M6670.txt: missing
  letters/M7221.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 10.00'
  letters/M7674.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M8179.txt: differs
    line 11: expected '  2026 fee 40.00', got '  2026 fee 20.00'
  letters/M8342.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M8774.txt: differs
    line 10: expected '  2026 fee 120.00', got '  2026 fee 60.00'
  letters/M9772.txt: differs
    line 10: expected '  2026 fee 60.00', got '  2026 fee 30.00'
  letters/M9902.txt: differs
    line 11: expected '  2026 reminder_fee 20.00', got '  2026 fee 30.00'
  letters: unexpected files ['M0091.txt', 'M3266.txt', 'M3395.txt', 'M4502.txt', 'M5221.txt', 'M6036.txt', 'M6475.txt', 'M6513.txt']
  journal.csv: 0 of 202 expected rows found, 294 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,,1020,1100,120.00,Payment B1011
    unexpected: 2,,1020,1100,40.00,Payment B1012
    unexpected: 3,,1020,1100,100.00,Payment B1015
    unexpected: 4,,1020,1100,120.00,Payment B1031
    unexpected: 5,,1020,1100,120.00,Payment B1061
    unexpected: 6,,1020,1100,80.00,Payment B1043
    unexpected: 7,,1020,1100,120.00,Payment B1001
    unexpected: 8,,1020,1100,60.00,Payment B1010
  trial_balance.csv: 0 of 13 expected rows found, 12 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1000,5768.00,2193.81,-3574.19
    unexpected: 1020,15443.00,3366.40,-12076.60
    unexpected: 1100,8400.00,5410.00,-2990.00
    unexpected: 2000,360.00,2922.50,2562.50
    unexpected: 3000,0.00,7880.00,7880.00
    unexpected: 3100,0.00,120.00,120.00
    unexpected: 3200,0.00,280.00,280.00
    unexpected: 4000,1984.44,0.00,-1984.44
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 8280.0, "expenses": 5560.21, "result": 2719.79, "balances": {"1000": 3574.19, "1020": 12076.6, "1100": 2990.0, "2000": -2562.5, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '50.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '42')
    unexpected: ('PmtInf', '', '2026-12-04')
  collections.csv: header expected ['mandate_id', 'member_id', 'sequence', 'amount'], got ['reference', 'member_id', 'type', 'amount']
  event_participants.csv: header expected ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'], got ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee', 'event_date', 'registered_at']
  events_summary.csv: header expected ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'], got ['event_id', 'name', 'date', 'capacity', 'places', 'waitlist', 'inc_mem', 'inc_guest']
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 33, "youth": 33, "student": 0, "pensioner": 17, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6700.0, "fees_collected": 4840.0, "open_total": 2800.0, "open_previous_years": 170.0, "event_income": 640.0, "unassigned_receipts": 2922.5}
  privacy_log.csv: header expected ['request_id', 'date', 'member_id', 'type', 'result'], got ['request_id', 'date', 'member_id', 'type']
  privacy/M1575.json: differs
  privacy/M6104.json: differs
  privacy: unexpected files ['M0027.json', 'M0075.json', 'M0091.json', 'M0169.json', 'M0200.json', 'M0388.json', 'M0408.json', 'M0575.json']
ACCEPTANCE exact=0 of=3 mean=0.3018

```
