# Check (solo session 10)

Acceptance: 0 of 3 data sets exact, mean 0.5583

```
expected: E02,G0017,M1159,,waitlist,0.00
    unexpected: E02,G0019,M4507,,waitlist,0.00
    unexpected: E02,G0022,M4524,,waitlist,0.00
    unexpected: E03,G0023,,Jonas Hofstetter,waitlist,0.00
    unexpected: E03,G0026,M8923,,waitlist,0.00
    unexpected: E03,G0028,M4017,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 28, "youth": 30, "student": 5, "pensioner": 23, "honorary": 1, "passive": 5}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6630.0, "fees_collected": 5430.0, "open_total": 2125.0, "open_previous_years": 60.0, "event_income": 1075.0, "unassigned_receipts": 500.0, "donations": 203.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-07,M0551,delete,done
    unexpected: P001,2026-11-07,M0551,delete,deleted
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.563) wrong outputs: audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv, privacy
  audit.csv: 11 of 12 expected rows found, 1 unexpected rows
    missing:    2026-12-04,P004,M0680,*,,deleted
    unexpected: 2026-12-09,P002,M0680,*,,deleted
  fees.csv: 94 of 98 expected rows found, 7 unexpected rows
    missing:    M2407,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    missing:    M2605,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M6430,2026,passive,passive,20.00,20.00,0.00,40.00,0.00
    missing:    M7537,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    unexpected: M2407,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M2605,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    unexpected: M4890,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5778,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M6430,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    unexpected: M7537,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M9125,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 69 of 86 expected rows found, 14 unexpected rows
    missing:    ,2026-01-01,M8540,R-47,2026,fee,80.00
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1053,2026-03-21,M7481,R-41,2024,event,80.00
    missing:    B1051,2026-03-28,M7391,R-40,2025,fee,20.00
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1011,2026-05-16,M2075,R-41,2025,fee,60.00
    missing:    B1011,2026-05-16,M2605,R-41,2026,fee,60.00
    missing:    B1031,2026-07-02,M4873,R-41,2026,credit,15.00
    unexpected: B1042,2026-01-14,M6577,R-43,2026,credit,120.00
    unexpected: B1053,2026-03-21,M7481,R-41,2026,credit,20.00
    unexpected: B1053,2026-03-21,M7537,R-41,2026,fee,60.00
    unexpected: B1051,2026-03-28,M7391,R-40,2026,credit,20.00
    unexpected: B1011,2026-05-16,M1876,R-41,2026,credit,60.00
    unexpected: B1011,2026-05-16,M2407,R-41,2026,fee,60.00
    unexpected: B1031,2026-07-02,M4873,R-41,2026,credit,40.00
    unexpected: B1010,2026-07-05,M1842,R-40,2026,credit,20.00
  unmatched.csv: 13 of 14 expected rows found, 2 unexpected rows
    missing:    B1009,2026-10-06,120.00,Postfinance,Beitrag Marco Bössch,no_match
    unexpected: B1022,2026-07-22,120.00,Jonas Gerber,Beitrag Jonas Gerber,no_match
    unexpected: B1055,2026-08-16,120.00,Chloé Bachmann,Beitrag Chloé Bachmann,no_match
  credits.csv: 0 of 5 expected rows found, 0 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M5316,50.00
    missing:    M8540,260.00
    missing:    M9665,200.00
  owed.csv: 25 of 29 expected rows found, 6 unexpected rows
    missing:    M0757,20.00
    missing:    M1567,120.00
    missing:    M3618,35.00
    missing:    M6062,25.00
    unexpected: M0382,20.00
    unexpected: M1842,20.00
    unexpected: M3618,155.00
    unexpected: M5034,25.00
    unexpected: M5778,25.00
    unexpected: M7747,120.00
  open_items.csv: 16 of 34 expected rows found, 21 unexpected rows
    missing:    M0202,2026,event,2026-05-02,25.00,25.00
    missing:    M0269,2026,event,2026-08-26,20.00,20.00
    missing:    M0757,2026,fee,2026-01-01,20.00,20.00
    missing:    M1567,2026,fee,2026-01-01,120.00,120.00
    missing:    M3316,2026,fee,2026-07-04,60.00,60.00
    missing:    M3569,2026,fee,2026-08-01,40.00,40.00
    missing:    M3618,2026,event,2026-08-19,35.00,35.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    unexpected: M0202,2026,event,E01,25.00,25.00
    unexpected: M0269,2026,event,E03,20.00,20.00
    unexpected: M0382,2026,event,E03,20.00,20.00
    unexpected: M1842,2026,event,E03,20.00,20.00
    unexpected: M3316,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3569,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3618,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3618,2026,event,E04,35.00,35.00
  reminders.csv: 16 of 21 expected rows found, 4 unexpected rows
    missing:    M0202,2026,1,105.00,0.00
    missing:    M0269,2026,1,140.00,0.00
    missing:    M0757,2026,1,20.00,0.00
    missing:    M1567,2026,1,120.00,0.00
    missing:    M6062,2026,1,25.00,0.00
    unexpected: M0202,2026,1,80.00,0.00
    unexpected: M0269,2026,1,120.00,0.00
    unexpected: M3618,2026,1,120.00,0.00
    unexpected: M7747,2026,1,120.00,0.00
  letters/M0202.txt: differs
    line 11: expected '  2026 event 25.00', got ''
  letters/M0269.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M0757.txt: missing
  letters/M1567.txt: missing
  letters/M6062.txt: missing
  letters: unexpected files ['M3618.txt', 'M7747.txt']
  journal.csv: 0 of 207 expected rows found, 212 unexpected rows
    missing:    1,2026-01-01,1000,9100,4657.00,Opening balance
    missing:    2,2026-01-01,1020,9100,8984.00,Opening balance
    missing:    3,2026-01-01,1100,9100,500.00,Opening balance
    missing:    4,2026-01-01,9100,2000,400.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0202
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0269
    missing:    7,2026-01-01,1100,3000,120.00,Fee 2026 M0382
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0646
    unexpected: 1,,1020,1100,380.00,Payment B1004
    unexpected: 2,,1020,1100,260.00,Payment B1005
    unexpected: 3,,1020,1100,120.00,Payment B1006
    unexpected: 4,,1020,1100,80.00,Payment B1007
    unexpected: 5,,1020,1100,60.00,Payment B1008
    unexpected: 6,,1020,1100,120.00,Payment B1009
    unexpected: 7,,1020,1100,140.00,Payment B1010
    unexpected: 8,,1020,2000,20.00,Credit B1010
  trial_balance.csv: 8 of 13 expected rows found, 5 unexpected rows
    missing:    1020,16374.00,5630.13,10743.87
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    unexpected: 1020,16314.00,5630.13,10683.87
    unexpected: 1100,7915.00,5440.00,2475.00
    unexpected: 2000,0.00,810.00,-810.00
    unexpected: 2100,0.00,1180.00,-1180.00
    unexpected: 3000,0.00,7020.00,-7020.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8135.0, "expenses": 6931.85, "result": 1203.15, "balances": {"1000": 3775.28, "1020": 10683.87, "1100": 2475.0, "2000": -810.0, "2100": -1180.0}}
    missing:    ('GrpHdr', 'CtrlSum', '85.00')
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('GrpHdr', 'CtrlSum', '60.00')
    unexpected: ('GrpHdr', 'MsgId', 'MSG-2026')
    unexpected: ('PmtInf', '', '')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 0 of 1 expected rows found, 1 unexpected rows
    missing:    MD0005,M9119,FRST,85.00
    unexpected: MD0005,M9119,FRST,60.00
  event_participants.csv: 34 of 46 expected rows found, 12 unexpected rows
    missing:    E01,G0006,M4718,,cancelled,0.00
    missing:    E01,G0005,M6430,,cancelled,0.00
    missing:    E02,G0014,M0776,,cancelled,0.00
    missing:    E03,G0027,M7381,,cancelled,0.00
    missing:    E03,G0024,M1842,,cancelled,0.00
    missing:    E04,G0032,M8957,,cancelled,0.00
    missing:    E04,G0031,M5316,,cancelled,0.00
    missing:    E04,G0044,M0269,,cancelled,0.00
    unexpected: E01,G0005,M6430,,waitlist,0.00
    unexpected: E01,G0006,M4718,,waitlist,0.00
    unexpected: E02,G0014,M0776,,waitlist,0.00
    unexpected: E03,G0024,M1842,,waitlist,0.00
    unexpected: E03,G0027,M7381,,waitlist,0.00
    unexpected: E04,G0031,M5316,,waitlist,0.00
    unexpected: E04,G0032,M8957,,waitlist,0.00
    unexpected: E04,G0033,M7391,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 35, "student": 10, "pensioner": 17, "honorary": 2, "passive": 1}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 7020.0, "fees_collected": 5260.0, "open_total": 2175.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1180.0, "donations": 300.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-12-04,M0680,delete,done
    unexpected: P004,2026-12-04,M0680,delete,deleted
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.587) wrong outputs: audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy_log.csv
  audit.csv: 13 of 14 expected rows found, 1 unexpected rows
    missing:    2026-11-22,P004,M7941,*,,deleted
    unexpected: 2026-12-05,P003,M7941,*,,deleted
  fees.csv: 100 of 101 expected rows found, 1 unexpected rows
    missing:    M9712,2026,passive,passive,20.00,20.00,0.00,40.00,0.00
    unexpected: M9712,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
  allocations.csv: 68 of 92 expected rows found, 17 unexpected rows
    missing:    ,2026-01-01,M4287,R-47,2026,fee,5.00
    missing:    ,2026-01-01,M7089,R-47,2026,fee,12.50
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1072,2026-03-14,M9383,R-41,2026,fee,100.00
    missing:    B1075,2026-04-03,M1645,R-45,2026,event,35.00
    missing:    B1075,2026-04-03,M5364,R-45,2026,fee,85.00
    unexpected: B1038,2026-01-19,M4330,R-41,2026,fee,120.00
    unexpected: B1038,2026-01-19,M4333,R-41,2026,fee,80.00
    unexpected: B1038,2026-01-19,M4383,R-41,2026,fee,60.00
    unexpected: B1050,2026-02-09,M6899,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9901,R-41,2026,fee,20.00
    unexpected: B1075,2026-04-03,M5364,R-45,2026,fee,120.00
    unexpected: B1071,2026-06-22,M8996,R-41,2026,fee,60.00
  unmatched.csv: 16 of 18 expected rows found, 3 unexpected rows
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1029,2026-07-14,260.00,Greta Schmid,Familie Schmid Beitrag 2026,no_match
    unexpected: B1032,2026-06-03,100.00,Xenia Moser,Mitgliedschaft Xenia Moser,no_match
    unexpected: B1056,2026-06-11,60.00,Werner Lüthi,Beitrag Werner Lüthi,no_match
    unexpected: B1013,2026-09-04,120.00,Rosa Suter,Mitgliedschaft Rosa Suter,no_match
  credits.csv: 0 of 9 expected rows found, 0 unexpected rows
    missing:    M1540,20.00
    missing:    M3826,90.00
    missing:    M3861,20.00
    missing:    M4287,5.00
    missing:    M4591,10.00
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M7089,12.50
  owed.csv: 29 of 41 expected rows found, 13 unexpected rows
    missing:    M0279,90.00
    missing:    M3194,115.00
    missing:    M3255,115.00
    missing:    M3535,95.00
    missing:    M3713,50.00
    missing:    M4330,120.00
    missing:    M4333,80.00
    missing:    M4383,60.00
    unexpected: M0279,30.00
    unexpected: M1317,120.00
    unexpected: M1645,35.00
    unexpected: M3194,35.00
    unexpected: M3255,35.00
    unexpected: M3535,35.00
    unexpected: M3861,80.00
    unexpected: M5869,35.00
  open_items.csv: 14 of 53 expected rows found, 36 unexpected rows
    missing:    M0024,2026,event,2026-02-24,35.00,35.00
    missing:    M0124,2026,event,2026-06-07,35.00,35.00
    missing:    M0175,2026,event,2026-06-07,35.00,35.00
    missing:    M0198,2026,event,2026-04-20,20.00,20.00
    missing:    M0279,2025,event,2025-01-01,60.00,60.00
    missing:    M0279,2026,fee,2026-11-15,30.00,30.00
    missing:    M1494,2025,fee,2025-01-01,120.00,120.00
    missing:    M1527,2026,fee,2026-08-21,60.00,60.00
    unexpected: M0024,2026,event,E04,35.00,35.00
    unexpected: M0124,2026,event,E03,35.00,35.00
    unexpected: M0175,2026,event,E03,35.00,35.00
    unexpected: M0198,2026,event,E01,20.00,20.00
    unexpected: M0279,2026,fee,2026-01-01,30.00,30.00
    unexpected: M1317,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1494,2025,fee,,120.00,120.00
    unexpected: M1527,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 8 of 21 expected rows found, 6 unexpected rows
    missing:    M0198,2026,1,30.00,0.00
    missing:    M2419,2026,1,85.00,0.00
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    missing:    M3713,2026,2,40.00,10.00
    missing:    M4330,2026,1,120.00,0.00
    missing:    M4383,2026,1,60.00,0.00
    unexpected: M0198,2026,1,10.00,0.00
    unexpected: M1317,2026,1,120.00,0.00
    unexpected: M2419,2026,1,60.00,0.00
    unexpected: M6182,2026,1,80.00,0.00
    unexpected: M7636,2026,1,60.00,0.00
    unexpected: M8011,2026,1,120.00,0.00
  letters/M0198.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M2419.txt: differs
    line 11: expected '  2026 event 25.00', got ''
  letters/M3194.txt: missing
  letters/M3255.txt: missing
  letters/M3535.txt: missing
  letters/M3713.txt: missing
  letters/M4330.txt: missing
  letters/M4383.txt: missing
  letters/M6182.txt: differs
    line 11: expected '  2026 event 35.00', got ''
  letters/M6899.txt: missing
  letters/M8011.txt: differs
    line 11: expected '  2026 event 35.00', got ''
  letters/M8996.txt: missing
  letters/M9383.txt: missing
  letters: unexpected files ['M1317.txt', 'M7636.txt']
  journal.csv: 0 of 228 expected rows found, 222 unexpected rows
    missing:    1,2026-01-01,1000,9100,5822.00,Opening balance
    missing:    2,2026-01-01,1020,9100,11885.00,Opening balance
    missing:    3,2026-01-01,1100,9100,420.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0024
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 1,,1020,1100,40.00,Payment B1001
    unexpected: 2,,1020,1100,40.00,Payment B1002
    unexpected: 3,,1020,1100,40.00,Payment B1003
    unexpected: 4,,1020,1100,60.00,Payment B1004
    unexpected: 5,,1020,1100,60.00,Payment B1005
    unexpected: 6,,1020,1100,60.00,Payment B1008
    unexpected: 7,,1020,2000,60.00,Credit B1008
    unexpected: 8,,1020,1100,60.00,Payment B1009
  trial_balance.csv: 9 of 14 expected rows found, 4 unexpected rows
    missing:    1020,19578.00,3346.85,16231.15
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3100,0.00,10.00,-10.00
    unexpected: 1020,19488.00,3346.85,16141.15
    unexpected: 1100,8465.00,5780.00,2685.00
    unexpected: 2000,0.00,337.50,-337.50
    unexpected: 2100,0.00,1300.00,-1300.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8398.0, "expenses": 4111.58, "result": 4286.42, "balances": {"1000": 5207.27, "1020": 16141.15, "1100": 2685.0, "2000": -337.5, "2100": -1300.0}}
    missing:    ('GrpHdr', 'MsgId', 'DD-2026-2027-01-15')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('GrpHdr', 'MsgId', 'MSG-2026')
    unexpected: ('PmtInf', '', '')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    MD0009,M4333,FRST,80.00
    unexpected: MD0008,M3861,RCUR,80.00
  event_participants.csv: 41 of 51 expected rows found, 10 unexpected rows
    missing:    E01,G0015,M7330,,cancelled,0.00
    missing:    E01,G0007,M8285,,cancelled,0.00
    missing:    E01,G0013,M2419,,cancelled,0.00
    missing:    E01,G0004,M9312,,cancelled,0.00
    missing:    E01,G0001,M1645,,cancelled,0.00
    missing:    E02,G0016,M2326,,cancelled,0.00
    missing:    E03,G0026,M8293,,cancelled,0.00
    missing:    E03,G0029,M2728,,cancelled,0.00
    unexpected: E01,G0001,M1645,,waitlist,0.00
    unexpected: E01,G0004,M9312,,waitlist,0.00
    unexpected: E01,G0007,M8285,,waitlist,0.00
    unexpected: E01,G0013,M2419,,waitlist,0.00
    unexpected: E01,G0015,M7330,,waitlist,0.00
    unexpected: E02,G0016,M2326,,waitlist,0.00
    unexpected: E03,G0026,M8293,,waitlist,0.00
    unexpected: E03,G0029,M2728,,waitlist,0.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 35, "youth": 34, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5620.0, "open_total": 2565.0, "open_previous_years": 140.0, "event_income": 965.0, "unassigned_receipts": 1300.0, "donations": 203.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P004,2026-11-22,M7941,delete,done
    missing:    P003,2026-12-05,M9157,delete,done
    unexpected: P004,2026-11-22,M7941,delete,deleted
    unexpected: P003,2026-12-05,M9157,delete,deleted
ACCEPTANCE exact=0 of=3 mean=0.5583

```
