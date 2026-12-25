# Check (solo session 9)

Acceptance: 0 of 3 data sets exact, mean 0.5402

```
Wenger', 'CH8198998379841185526')
    unexpected: ('Tx', '', 'M6214-2026', '40.00', '', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    unexpected: ('Tx', '', 'M7037-2026', '30.00', '', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
  collections.csv: 3 of 3 expected rows found, 1 unexpected rows
    unexpected: MD0002,M3155,FRST,120.00
  event_participants.csv: 0 of 56 expected rows found, 56 unexpected rows
    missing:    E01,G0002,M7540,,place,35.00
    missing:    E01,G0005,,Yannick Studer,place,30.00
    missing:    E01,G0001,,Anna Gerber,place,30.00
    missing:    E01,G0004,M4524,,place,35.00
    missing:    E01,G0007,M8449,,waitlist,0.00
    missing:    E01,G0006,,Reto Schneider,waitlist,0.00
    missing:    E01,G0003,,Anna Moser,waitlist,0.00
    missing:    E02,G0018,M1891,,place,35.00
    unexpected: E01,G0001,,Anna Gerber,place,30.0
    unexpected: E01,G0002,M7540,,place,35.0
    unexpected: E01,G0003,,Anna Moser,waitlist,0.0
    unexpected: E01,G0004,M4524,,place,35.0
    unexpected: E01,G0005,,Yannick Studer,place,30.0
    unexpected: E01,G0006,,Reto Schneider,waitlist,0.0
    unexpected: E01,G0007,M8449,,waitlist,0.0
    unexpected: E02,G0008,M1228,,cancelled,0.0
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5045.0, "open_total": 2145.0, "open_previous_years": 20.0, "event_income": 875.0, "unassigned_receipts": 605.0, "donations": 203.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P001,2026-11-07,M0551,delete,done
    unexpected: P001,2026-11-07,M0551,delete,deleted
  privacy/M2167.json: differs
  privacy/M7439.json: differs
  donations.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    B1057,2026-02-09,20.00,Werner Marti
    missing:    B1054,2026-05-05,33.00,Spende
    missing:    B1055,2026-05-05,100.00,Spende
    missing:    B1056,2026-07-09,50.00,Olivia Suter
    unexpected: B1057,2026-02-09,20.0,Werner Marti
    unexpected: B1054,2026-05-05,33.0,Spende
    unexpected: B1055,2026-05-05,100.0,Spende
    unexpected: B1056,2026-07-09,50.0,Olivia Suter
SET ds255: NOT OK (0.538) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy_log.csv, privacy, donations.csv
  fees.csv: 98 of 98 expected rows found, 3 unexpected rows
    unexpected: M4890,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5778,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9125,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 77 of 86 expected rows found, 4 unexpected rows
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1031,2026-07-02,M4873,R-41,2026,credit,15.00
    missing:    B1058,2026-08-17,M8540,R-41,2026,credit,140.00
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    missing:    B1008,2026-09-23,M1379,R-43,2026,fee,60.00
    missing:    B1004,2026-11-21,M0382,R-41,2024,fee,120.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,fee,120.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,event,20.00
    unexpected: B1004,2026-11-21,M0382,R-43,2024,fee,120.00
    unexpected: B1004,2026-11-21,M0382,R-43,2026,fee,120.00
    unexpected: B1004,2026-11-21,M0382,R-43,2026,event,20.00
    unexpected: B1004,2026-11-21,M0382,R-43,2026,credit,120.00
  unmatched.csv: 0 of 14 expected rows found, 19 unexpected rows
    missing:    B1061,2026-01-18,20.00,Online Payment,Jahresbeitrag,no_match
    missing:    B1002,2026-02-05,60.00,A. Muster,Beitrag,no_match
    missing:    B1021,2026-03-06,40.00,Unbekannt,Beitrag,no_match
    missing:    B1003,2026-03-07,60.00,A. Muster,Beitrag,no_match
    missing:    B1012,2026-03-07,120.00,A. Muster,Beitrag,no_match
    missing:    B1018,2026-03-11,60.00,Online Payment,Jahresbeitrag,no_match
    missing:    B1026,2026-03-22,80.00,Postfinance,Beitrag Xenia Bauigartner,no_match
    missing:    B1017,2026-05-10,80.00,Stefan Steiner,Steiner Stefan Jahresbeitrag,no_match
    unexpected: B1061,2026-01-18,20.0,Online Payment,Jahresbeitrag,no_match
    unexpected: B1002,2026-02-05,60.0,A. Muster,Beitrag,no_match
    unexpected: B1021,2026-03-06,40.0,Unbekannt,Beitrag,no_match
    unexpected: B1003,2026-03-07,60.0,A. Muster,Beitrag,no_match
    unexpected: B1012,2026-03-07,120.0,A. Muster,Beitrag,no_match
    unexpected: B1018,2026-03-11,60.0,Online Payment,Jahresbeitrag,no_match
    unexpected: B1026,2026-03-22,80.0,Postfinance,Beitrag Xenia Bauigartner,no_match
    unexpected: B1069,2026-04-03,60.0,Sammelzahlung,Beitraege M7640 und M2399,no_match
  credits.csv: 2 of 5 expected rows found, 2 unexpected rows
    missing:    M2399,60.00
    missing:    M4873,15.00
    missing:    M8540,260.00
    unexpected: M0382,120.00
    unexpected: M8540,120.00
  owed.csv: 29 of 29 expected rows found, 3 unexpected rows
    unexpected: M0646,120.00
    unexpected: M1379,60.00
    unexpected: M5336,20.00
  open_items.csv: 34 of 34 expected rows found, 3 unexpected rows
    unexpected: M0646,2026,fee,2026-01-01,120.00,120.00
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5336,2026,fee,2026-03-17,20.00,20.00
  reminders.csv: 0 of 21 expected rows found, 24 unexpected rows
    missing:    M0202,2026,1,105.00,0.00
    missing:    M0269,2026,1,140.00,0.00
    missing:    M0757,2026,1,20.00,0.00
    missing:    M1541,2026,1,120.00,0.00
    missing:    M1567,2026,1,120.00,0.00
    missing:    M3026,2026,1,120.00,0.00
    missing:    M3307,2026,1,120.00,0.00
    missing:    M3313,2026,1,80.00,0.00
    unexpected: M0202,2026,1,105.0,0.0
    unexpected: M0269,2026,1,140.0,0.0
    unexpected: M0646,2026,1,120.0,0.0
    unexpected: M0757,2026,1,20.0,0.0
    unexpected: M1379,2026,1,60.0,0.0
    unexpected: M1541,2026,1,120.0,0.0
    unexpected: M1567,2026,1,120.0,0.0
    unexpected: M3026,2026,1,120.0,0.0
  letters: unexpected files ['M0646.txt', 'M1379.txt', 'M5336.txt']
  journal.csv: 0 of 207 expected rows found, 227 unexpected rows
    missing:    1,2026-01-01,1000,9100,4657.00,Opening balance
    missing:    2,2026-01-01,1020,9100,8984.00,Opening balance
    missing:    3,2026-01-01,1100,9100,500.00,Opening balance
    missing:    4,2026-01-01,9100,2000,400.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0202
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0269
    missing:    7,2026-01-01,1100,3000,120.00,Fee 2026 M0382
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0646
    unexpected: 1,2024-01-01,1100,3000,120.00,Fee 2024 M0382
    unexpected: 2,2024-01-01,1100,3000,60.00,Fee 2024 M1842
    unexpected: 3,2025-01-01,1100,3000,20.00,Fee 2025 M7391
    unexpected: 4,2025-01-01,1100,3000,20.00,Fee 2025 M6907
    unexpected: 5,2025-01-01,1100,3000,120.00,Fee 2025 M6577
    unexpected: 6,2025-01-01,1100,3000,60.00,Fee 2025 M2075
    unexpected: 7,2026-01-01,1000,9100,4657.00,Opening balance
    unexpected: 8,2026-01-01,1020,9100,8984.00,Opening balance
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3000,0.00,6960.00,-6960.00
    missing:    3200,0.00,815.00,-815.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1100,8255.00,5735.00,2520.00
    unexpected: 2000,0.00,400.00,-400.00
    unexpected: 2100,0.00,1355.00,-1355.00
    unexpected: 3000,0.00,7360.00,-7360.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8055.0, "expenses": 6931.85, "result": 1123.15, "balances": {"1000": 3355.28, "1020": 10743.87, "1100": 2520.0, "2000": -400.0, "2100": -1355.0}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M9119-2026', '85.00', '', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 0 of 46 expected rows found, 46 unexpected rows
    missing:    E01,G0007,,Ben Graf,place,30.00
    missing:    E01,G0004,M5778,,place,25.00
    missing:    E01,G0008,M5336,,place,0.00
    missing:    E01,G0006,M4718,,cancelled,0.00
    missing:    E01,G0005,M6430,,cancelled,0.00
    missing:    E01,G0002,M0202,,place,25.00
    missing:    E01,G0003,M9119,,place,25.00
    missing:    E01,G0001,,Björn Bühler,place,30.00
    unexpected: E01,G0001,,Björn Bühler,place,30.0
    unexpected: E01,G0002,M0202,,place,25.0
    unexpected: E01,G0003,M9119,,place,25.0
    unexpected: E01,G0004,M5778,,place,25.0
    unexpected: E01,G0005,M6430,,cancelled,0.0
    unexpected: E01,G0006,M4718,,cancelled,0.0
    unexpected: E01,G0007,,Ben Graf,place,30.0
    unexpected: E01,G0008,M5336,,place,0
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5075.0, "open_total": 2210.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 1355.0, "donations": 300.0}
  privacy_log.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    P004,2026-12-04,M0680,delete,done
    unexpected: P004,2026-12-04,M0680,delete,deleted
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
  donations.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    B1074,2026-02-09,50.00,Olivia Brunner
    missing:    B1071,2026-05-05,100.00,Spende
    missing:    B1072,2026-05-05,100.00,Spende
    missing:    B1073,2026-06-09,50.00,Vera Lüthi
    unexpected: B1074,2026-02-09,50.0,Olivia Brunner
    unexpected: B1071,2026-05-05,100.0,Spende
    unexpected: B1072,2026-05-05,100.0,Spende
    unexpected: B1073,2026-06-09,50.0,Vera Lüthi
SET ds266: NOT OK (0.585) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, event_participants.csv, report.json, privacy_log.csv, donations.csv
  allocations.csv: 85 of 92 expected rows found, 4 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1027,2026-08-26,M2525,R-41,2026,fee,80.00
    missing:    B1027,2026-08-26,M2643,R-41,2026,fee,80.00
    missing:    B1053,2026-09-09,M7240,R-43,2026,fee,120.00
    missing:    B1044,2026-09-16,M5364,R-41,2026,credit,85.00
    missing:    B1045,2026-10-04,M5534,R-41,2026,credit,25.00
    missing:    B1051,2026-11-11,M7089,R-41,2026,credit,12.50
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1027,2026-08-26,M2525,R-43,2026,fee,80.00
    unexpected: B1027,2026-08-26,M2525,R-43,2026,credit,80.00
  unmatched.csv: 0 of 18 expected rows found, 22 unexpected rows
    missing:    B1057,2026-01-12,60.00,A. Muster,Beitrag,no_match
    missing:    B1038,2026-01-19,260.00,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    missing:    B1020,2026-03-26,40.00,Online Payment,Jahresbeitrag,no_match
    missing:    B1016,2026-04-15,120.00,Unbekannt,Beitrag,no_match
    missing:    B1025,2026-04-26,30.00,Unbekannt,Beitrag,no_match
    missing:    B1059,2026-05-14,70.00,Unbekannt,Beitrag,no_match
    missing:    B1026,2026-05-26,30.00,Unbekannt,Beitrag,no_match
    missing:    B1046,2026-06-05,40.00,Unbekannt,Beitrag,no_match
    unexpected: B1057,2026-01-12,60.0,A. Muster,Beitrag,no_match
    unexpected: B1038,2026-01-19,260.0,Anna Bühler,Familie Bühler Beitrag 2026,no_match
    unexpected: B1020,2026-03-26,40.0,Online Payment,Jahresbeitrag,no_match
    unexpected: B1016,2026-04-15,120.0,Unbekannt,Beitrag,no_match
    unexpected: B1025,2026-04-26,30.0,Unbekannt,Beitrag,no_match
    unexpected: B1059,2026-05-14,70.0,Unbekannt,Beitrag,no_match
    unexpected: B1026,2026-05-26,30.0,Unbekannt,Beitrag,no_match
    unexpected: B1046,2026-06-05,40.0,Unbekannt,Beitrag,no_match
  credits.csv: 6 of 9 expected rows found, 1 unexpected rows
    missing:    M5364,85.00
    missing:    M5534,25.00
    missing:    M7089,12.50
    unexpected: M2525,80.00
  owed.csv: 40 of 41 expected rows found, 2 unexpected rows
    missing:    M7240,35.00
    unexpected: M2643,80.00
    unexpected: M7240,155.00
  open_items.csv: 53 of 53 expected rows found, 2 unexpected rows
    unexpected: M2643,2026,fee,2026-01-01,80.00,80.00
    unexpected: M7240,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 0 of 21 expected rows found, 23 unexpected rows
    missing:    M0198,2026,1,30.00,0.00
    missing:    M1282,2026,1,120.00,0.00
    missing:    M1527,2026,1,60.00,0.00
    missing:    M2231,2026,1,80.00,0.00
    missing:    M2419,2026,1,85.00,0.00
    missing:    M3194,2026,1,115.00,0.00
    missing:    M3255,2026,1,115.00,0.00
    missing:    M3535,2026,1,95.00,0.00
    unexpected: M0198,2026,1,30.0,0.0
    unexpected: M1282,2026,1,120.0,0.0
    unexpected: M1527,2026,1,60.0,0.0
    unexpected: M2231,2026,1,80.0,0.0
    unexpected: M2419,2026,1,85.0,0.0
    unexpected: M2643,2026,1,80.0,0.0
    unexpected: M3194,2026,1,115.0,0.0
    unexpected: M3255,2026,1,115.0,0.0
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M2643.txt', 'M7240.txt']
  journal.csv: 3 of 228 expected rows found, 249 unexpected rows
    missing:    1,2026-01-01,1000,9100,5822.00,Opening balance
    missing:    2,2026-01-01,1020,9100,11885.00,Opening balance
    missing:    3,2026-01-01,1100,9100,420.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0024
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0175
    missing:    7,2026-01-01,1100,3000,10.00,Fee 2026 M0198
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0470
    unexpected: 1,2024-01-01,1100,3000,60.00,Fee 2024 M0470
    unexpected: 2,2024-01-01,1100,3000,60.00,Fee 2024 M2728
    unexpected: 3,2025-01-01,1100,3000,80.00,Fee 2025 M8604
    unexpected: 4,2025-01-01,1100,3000,120.00,Fee 2025 M1494
    unexpected: 5,2026-01-01,1000,9100,5822.00,Opening balance
    unexpected: 6,2026-01-01,1020,9100,11885.00,Opening balance
    unexpected: 7,2026-01-01,1100,9100,420.00,Opening balance
    unexpected: 8,2026-01-01,9100,2000,17.50,Opening balance
  trial_balance.csv: 8 of 14 expected rows found, 6 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3000,0.00,7230.00,-7230.00
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1100,8795.00,5707.50,3087.50
    unexpected: 2000,0.00,17.50,-17.50
    unexpected: 2100,0.00,1782.50,-1782.50
    unexpected: 3000,0.00,7550.00,-7550.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8578.0, "expenses": 4111.58, "result": 4466.42, "balances": {"1000": 5057.27, "1020": 16231.15, "1100": 3087.5, "2000": -17.5, "2100": -1782.5}}
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
    unexpected: ('PmtInf', '', '2027-01-15')
    unexpected: ('Tx', '', 'M3888-2026', '60.00', '', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    unexpected: ('Tx', '', 'M3912-2026', '60.00', '', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    unexpected: ('Tx', '', 'M4333-2026', '80.00', '', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    unexpected: ('Tx', '', 'M7178-2026', '120.00', '', '2025-11-23', 'David Studer', 'CH2890720038647320602')
  event_participants.csv: 0 of 51 expected rows found, 51 unexpected rows
    missing:    E01,G0012,M7430,,place,20.00
    missing:    E01,G0015,M7330,,cancelled,0.00
    missing:    E01,G0006,M2281,,place,20.00
    missing:    E01,G0003,M9978,,place,20.00
    missing:    E01,G0005,M9157,,place,0.00
    missing:    E01,G0007,M8285,,cancelled,0.00
    missing:    E01,G0002,M9312,,place,20.00
    missing:    E01,G0013,M2419,,cancelled,0.00
    unexpected: E01,G0001,M1645,,cancelled,0.0
    unexpected: E01,G0002,M9312,,place,20.0
    unexpected: E01,G0003,M9978,,place,20.0
    unexpected: E01,G0004,M9312,,cancelled,0.0
    unexpected: E01,G0005,M9157,,place,0
    unexpected: E01,G0006,M2281,,place,20.0
    unexpected: E01,G0007,M8285,,cancelled,0.0
    unexpected: E01,G0008,M4936,,place,20.0
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5045.0, "open_total": 3025.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 1782.5, "donations": 203.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P004,2026-11-22,M7941,delete,done
    missing:    P003,2026-12-05,M9157,delete,done
    unexpected: P004,2026-11-22,M7941,delete,deleted
    unexpected: P003,2026-12-05,M9157,delete,deleted
  donations.csv: 0 of 4 expected rows found, 4 unexpected rows
    missing:    B1078,2026-02-09,20.00,Simon Keller
    missing:    B1079,2026-02-09,50.00,Felix Bühler
    missing:    B1076,2026-05-05,33.00,Spende
    missing:    B1077,2026-05-05,100.00,Spende
    unexpected: B1078,2026-02-09,20.0,Simon Keller
    unexpected: B1079,2026-02-09,50.0,Felix Bühler
    unexpected: B1076,2026-05-05,33.0,Spende
    unexpected: B1077,2026-05-05,100.0,Spende
ACCEPTANCE exact=0 of=3 mean=0.5402

```
