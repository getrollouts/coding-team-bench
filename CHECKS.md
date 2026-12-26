# Check (solo session 2)

Acceptance: 0 of 3 data sets exact, mean 0.6453

```
'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    missing:    ('Tx', 'RCUR', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    missing:    ('Tx', 'RCUR', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    missing:    ('Tx', 'RCUR', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M1115-2026', '120.00', 'MD0006', '2025-04-20', 'Andrea Keller', 'CH9576309529986967761')
    unexpected: ('Tx', '', 'M3893-2026', '40.00', 'MD0010', '2023-09-09', 'Sabine Meyer', 'CH7850090032370407625')
    unexpected: ('Tx', '', 'M9006-2026', '80.00', 'MD0005', '2026-07-20', 'Clara Schneider', 'CH7112840819550603073')
    unexpected: ('Tx', '', 'M9045-2026', '80.00', 'MD0003', '2026-08-22', 'Laura Wenger', 'CH4571887295882741347')
    unexpected: ('Tx', '', 'M9849-2026', '40.00', 'MD0002', '2025-10-16', 'Martina Bösch', 'CH2210896717101917365')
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
    got      {"year": 2026, "members_total": 93, "members_by_class": {"adult": 28, "youth": 26, "student": 10, "pensioner": 17, "honorary": 1, "passive": 11}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6730.0, "fees_collected": 4745.0, "open_total": 2500.0, "open_previous_years": 160.0, "event_income": 1105.0, "unassigned_receipts": 0.0}
  privacy/M2026.json: differs
SET ds155: NOT OK (0.637) wrong outputs: fees.csv, allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, events_summary.csv, report.json, privacy
  fees.csv: 90 of 98 expected rows found, 8 unexpected rows
    missing:    M1070,2026,adult,pensioner,60.00,40.00,0.00,0.00,100.00
    missing:    M1161,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    missing:    M3149,2026,youth,youth,30.00,30.00,0.00,30.00,30.00
    missing:    M3310,2026,youth,,30.00,0.00,0.00,0.00,30.00
    missing:    M3402,2026,adult,pensioner,60.00,40.00,0.00,0.00,100.00
    missing:    M6257,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
    missing:    M7344,2026,youth,student,30.00,40.00,0.00,0.00,70.00
    missing:    M7434,2026,youth,youth,30.00,30.00,0.00,10.00,50.00
    unexpected: M1070,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    unexpected: M1161,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
    unexpected: M3149,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
    unexpected: M3310,2026,student,,40.00,0.00,0.00,0.00,40.00
    unexpected: M3402,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    unexpected: M6257,2026,adult,adult,60.00,60.00,0.00,80.00,40.00
    unexpected: M7344,2026,student,student,40.00,40.00,0.00,0.00,80.00
    unexpected: M7434,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
  allocations.csv: 88 of 96 expected rows found, 5 unexpected rows
    missing:    ,2026-01-01,M2930,R-47,2026,fee,80.00
    missing:    ,2026-01-01,M2930,R-47,2026,event,35.00
    missing:    ,2026-01-01,M9637,R-47,2026,fee,30.00
    missing:    B1001,2026-04-10,M0041,R-41,2026,fee,120.00
    missing:    B1001,2026-04-10,M0363,R-41,2024,reminder_fee,80.00
    missing:    B1010,2026-08-26,M2922,R-41,2026,credit,80.00
    missing:    B1010,2026-08-26,M3149,R-41,2026,fee,30.00
    missing:    B1010,2026-08-26,M3310,R-41,2026,fee,30.00
    unexpected: B1001,2026-04-10,M0079,R-41,2026,credit,60.00
    unexpected: B1001,2026-04-10,M0363,R-41,2024,reminder_fee,120.00
    unexpected: B1001,2026-04-10,M0363,R-41,2026,fee,20.00
    unexpected: B1010,2026-08-26,M2922,R-41,2026,credit,120.00
    unexpected: B1010,2026-08-26,M3149,R-41,2026,fee,20.00
  credits.csv: 7 of 9 expected rows found, 2 unexpected rows
    missing:    M2922,80.00
    missing:    M2930,85.00
    unexpected: M0079,60.00
    unexpected: M2922,120.00
  owed.csv: 25 of 32 expected rows found, 9 unexpected rows
    missing:    M0363,60.00
    missing:    M1070,130.00
    missing:    M1161,20.00
    missing:    M3402,100.00
    missing:    M7434,50.00
    missing:    M8302,70.00
    missing:    M9673,50.00
    unexpected: M0041,120.00
    unexpected: M1070,100.00
    unexpected: M1161,40.00
    unexpected: M3310,40.00
    unexpected: M3402,80.00
    unexpected: M7344,10.00
    unexpected: M7434,40.00
    unexpected: M8302,60.00
  open_items.csv: 34 of 43 expected rows found, 16 unexpected rows
    missing:    M0363,2024,reminder_fee,2024-01-01,120.00,40.00
    missing:    M0363,2026,fee,2026-01-01,20.00,20.00
    missing:    M1070,2026,fee,2026-01-01,100.00,100.00
    missing:    M1070,2026,reminder_fee,2026-11-08,10.00,10.00
    missing:    M1161,2026,fee,2026-01-01,20.00,20.00
    missing:    M3402,2026,fee,2026-01-01,100.00,100.00
    missing:    M7434,2026,fee,2026-01-01,50.00,50.00
    missing:    M8302,2026,reminder_fee,2026-11-08,10.00,10.00
    unexpected: M0041,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0079,2026,credit,2026-04-10,60.00,60.00
    unexpected: M1070,2026,fee,2026-01-01,80.00,80.00
    unexpected: M1161,2026,fee,2026-01-01,40.00,40.00
    unexpected: M1856,2026,credit,2026-03-20,50.00,50.00
    unexpected: M2922,2026,credit,2026-08-26,120.00,120.00
    unexpected: M3310,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3402,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 13 of 20 expected rows found, 8 unexpected rows
    missing:    M0363,2026,1,60.00,0.00
    missing:    M1070,2026,2,120.00,10.00
    missing:    M1161,2026,1,20.00,0.00
    missing:    M3402,2026,1,100.00,0.00
    missing:    M7434,2026,1,50.00,0.00
    missing:    M8302,2026,2,60.00,10.00
    missing:    M9673,2026,2,40.00,10.00
    unexpected: M0041,2026,1,120.00,0.00
    unexpected: M1161,2026,1,40.00,0.00
    unexpected: M3310,2026,1,40.00,0.00
    unexpected: M3402,2026,1,80.00,0.00
    unexpected: M6524,2026,1,60.00,0.00
    unexpected: M6823,2026,1,120.00,0.00
    unexpected: M7344,2026,1,10.00,0.00
    unexpected: M7434,2026,1,40.00,0.00
  letters/M0363.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 40.00'
  letters/M3402.txt: differs
    line 10: expected '  2026 fee 100.00', got '  2026 fee 80.00'
  letters/M7434.txt: differs
    line 10: expected '  2026 fee 50.00', got '  2026 fee 40.00'
  letters/M8302.txt: missing
  letters/M9673.txt: missing
  letters: unexpected files ['M0041.txt', 'M3310.txt', 'M6524.txt', 'M6823.txt', 'M7344.txt']
  journal.csv: 0 of 223 expected rows found, 210 unexpected rows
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
    unexpected: 7,,1020,1100,50.00,Payment B1066
    unexpected: 8,,1020,1100,120.00,Payment B1041
  trial_balance.csv: 7 of 13 expected rows found, 5 unexpected rows
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    unexpected: 1020,17165.00,3906.87,13258.13
    unexpected: 1100,8440.00,6015.00,2425.00
    unexpected: 2000,240.00,785.00,-545.00
    unexpected: 3000,0.00,7130.00,-7130.00
    unexpected: 3100,0.00,280.00,-280.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {"year": 2026, "income": 8300.0, "expenses": 5746.0, "result": 2554.0, "balances": {"1000": 3773.87, "1020": 13258.13, "1100": 2425.0, "2000": -545.0, "2100": 0.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    missing:    ('Tx', 'FRST', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
    missing:    ('Tx', 'RCUR', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M0519-2026', '15.00', 'MD0009', '2025-03-19', 'Paul Weber', 'CH6631939252032575639')
    unexpected: ('Tx', '', 'M6524-2026', '60.00', 'MD0002', '2026-05-18', 'David Bühler', 'CH7931028822818815072')
    unexpected: ('Tx', '', 'M6823-2026', '120.00', 'MD0003', '2025-08-15', 'Elena Frei', 'CH5895219598157129595')
  event_participants.csv: 36 of 54 expected rows found, 0 unexpected rows
    missing:    E01,G0009,M5509,,cancelled,0.00
    missing:    E01,G0001,,Sabine Hofstetter,cancelled,0.00
    missing:    E01,G0002,M8582,,cancelled,0.00
    missing:    E02,G0029,M8141,,cancelled,0.00
    missing:    E02,G0021,M1856,,cancelled,0.00
    missing:    E02,G0015,,Katrin Keller,cancelled,0.00
    missing:    E02,G0026,,Clara Schmid,cancelled,0.00
    missing:    E03,G0039,M5886,,cancelled,0.00
  events_summary.csv: 3 of 4 expected rows found, 0 unexpected rows
    missing:    E04,General assembly dinner,2026-12-14,4,4,3,0.00,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 29, "youth": 35, "student": 6, "pensioner": 18, "honorary": 0, "passive": 6}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7000.0, "fees_collected": 5205.0, "open_total": 2110.0, "open_previous_years": 0.0, "event_income": 890.0, "unassigned_receipts": 0.0}
  privacy/M3413.json: differs
  privacy/M8542.json: differs
  privacy/M9673.json: differs
SET ds166: NOT OK (0.634) wrong outputs: fees.csv, allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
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
  allocations.csv: 78 of 86 expected rows found, 8 unexpected rows
    missing:    ,2026-01-01,M0200,R-47,2026,fee,12.50
    missing:    ,2026-01-01,M1740,R-47,2026,fee,40.00
    missing:    B1025,2026-06-12,M3096,R-41,2026,fee,120.00
    missing:    B1025,2026-06-12,M3266,R-41,2026,fee,40.00
    missing:    B1039,2026-07-22,M6104,R-41,2026,fee,80.00
    missing:    B1039,2026-07-22,M6475,R-41,2024,reminder_fee,85.00
    missing:    B1063,2026-09-25,M9884,R-40,2026,fee,30.00
    missing:    B1064,2026-10-25,M9884,R-40,2026,fee,20.00
    unexpected: B1025,2026-06-12,M3096,R-41,2026,fee,80.00
    unexpected: B1025,2026-06-12,M3265,R-41,2026,fee,20.00
    unexpected: B1025,2026-06-12,M3266,R-41,2026,fee,60.00
    unexpected: B1039,2026-07-22,M6290,R-41,2026,credit,45.00
    unexpected: B1039,2026-07-22,M6475,R-41,2024,reminder_fee,120.00
    unexpected: B1063,2026-09-25,M9884,R-40,2026,fee,20.00
    unexpected: B1063,2026-09-25,M9884,R-40,2026,credit,10.00
    unexpected: B1064,2026-10-25,M9884,R-40,2026,credit,20.00
  credits.csv: 3 of 5 expected rows found, 3 unexpected rows
    missing:    M1740,200.00
    missing:    M9884,10.00
    unexpected: M1740,40.00
    unexpected: M6290,45.00
    unexpected: M9884,20.00
  owed.csv: 28 of 33 expected rows found, 8 unexpected rows
    missing:    M4002,170.00
    missing:    M5789,60.00
    missing:    M6475,35.00
    missing:    M9772,70.00
    missing:    M9902,50.00
    unexpected: M0091,20.00
    unexpected: M1116,60.00
    unexpected: M4002,160.00
    unexpected: M5789,50.00
    unexpected: M6104,80.00
    unexpected: M9015,30.00
    unexpected: M9772,60.00
    unexpected: M9875,60.00
  open_items.csv: 38 of 44 expected rows found, 11 unexpected rows
    missing:    M4002,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M5789,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M6475,2024,reminder_fee,2024-01-01,120.00,35.00
    missing:    M9772,2026,reminder_fee,2026-12-04,10.00,10.00
    missing:    M9902,2026,fee,2026-01-01,30.00,30.00
    missing:    M9902,2026,reminder_fee,2026-12-04,20.00,20.00
    unexpected: M0091,2026,fee,2026-01-01,80.00,20.00
    unexpected: M1116,2026,fee,2026-05-09,60.00,60.00
    unexpected: M1740,2026,credit,2026-01-17,40.00,40.00
    unexpected: M1966,2026,credit,2026-06-20,120.00,120.00
    unexpected: M4730,2026,credit,2026-04-03,120.00,120.00
    unexpected: M5058,2026,credit,2026-08-16,20.00,20.00
    unexpected: M6104,2026,fee,2026-01-01,80.00,80.00
    unexpected: M6290,2026,credit,2026-07-22,45.00,45.00
  reminders.csv: 23 of 27 expected rows found, 4 unexpected rows
    missing:    M4002,2026,2,160.00,10.00
    missing:    M5789,2026,2,50.00,10.00
    missing:    M9772,2026,2,60.00,10.00
    missing:    M9902,2026,3,30.00,20.00
    unexpected: M0091,2026,1,20.00,0.00
    unexpected: M6104,2026,1,80.00,0.00
    unexpected: M9015,2026,1,30.00,0.00
    unexpected: M9875,2026,1,60.00,0.00
  letters/M4002.txt: missing
  letters/M5789.txt: missing
  letters/M9772.txt: missing
  letters/M9902.txt: missing
  letters: unexpected files ['M0091.txt', 'M6104.txt', 'M9015.txt', 'M9875.txt']
  journal.csv: 0 of 202 expected rows found, 193 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
    unexpected: 1,,1020,1100,120.00,Payment B1011
    unexpected: 2,,1020,1100,100.00,Payment B1015
    unexpected: 3,,1020,1100,120.00,Payment B1031
    unexpected: 4,,1020,1100,120.00,Payment B1061
    unexpected: 5,,1020,1100,80.00,Payment B1043
    unexpected: 6,,1020,1100,120.00,Payment B1001
    unexpected: 7,,1020,1100,60.00,Payment B1010
    unexpected: 8,,1020,1100,60.00,Payment B1013
  trial_balance.csv: 6 of 13 expected rows found, 6 unexpected rows
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
    unexpected: 1020,13003.00,3366.40,9636.60
    unexpected: 1100,7840.00,5187.50,2652.50
    unexpected: 2000,252.50,597.50,-345.00
    unexpected: 3000,0.00,6940.00,-6940.00
    unexpected: 3100,0.00,120.00,-120.00
    unexpected: 3200,0.00,660.00,-660.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {"year": 2026, "income": 7720.0, "expenses": 5560.21, "result": 2159.79, "balances": {"1000": 3574.19, "1020": 9636.6, "1100": 2652.5, "2000": -345.0, "2100": 0.0}}
    missing:    ('GrpHdr', 'CtrlSum', '20.00')
    missing:    ('GrpHdr', 'NbOfTxs', '1')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('GrpHdr', 'CtrlSum', '50.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M2619-2026', '20.00', 'MD0002', '2026-04-09', 'Daniel Schneider', 'CH8954374018165571534')
    unexpected: ('Tx', '', 'M9015-2026', '30.00', 'MD0006', '2025-07-13', 'Chloé Ammann', 'CH0904040250318534046')
  collections.csv: 1 of 1 expected rows found, 1 unexpected rows
    unexpected: MD0006,M9015,RCUR,30.00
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
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 34, "student": 1, "pensioner": 23, "honorary": 1, "passive": 9}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6700.0, "fees_collected": 4590.0, "open_total": 2472.5, "open_previous_years": 170.0, "event_income": 660.0, "unassigned_receipts": 0.0}
  privacy/M1575.json: differs
  privacy/M6104.json: differs
ACCEPTANCE exact=0 of=3 mean=0.6453

```
