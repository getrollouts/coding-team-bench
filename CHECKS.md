# Check (solo session 8)

Acceptance: 0 of 3 data sets exact, mean 0.7447

```
SET ds244: NOT OK (0.680) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy, donations.csv
  allocations.csv: 78 of 93 expected rows found, 15 unexpected rows
    missing:    B1009,2026-03-01,M1655,R-41,2025,reminder_fee,10.00
    missing:    B1009,2026-03-01,M1891,R-41,2025,event,10.00
    missing:    B1009,2026-03-01,M1891,R-41,2026,event,20.00
    missing:    B1039,2026-03-10,M8042,R-41,2026,fee,50.00
    missing:    B1024,2026-04-28,M5387,R-41,2026,event,35.00
    missing:    B1024,2026-04-28,M5473,R-41,2026,fee,25.00
    missing:    B1007,2026-05-10,M0635,R-41,2026,credit,60.00
    missing:    B1007,2026-05-10,M0703,R-41,2025,reminder_fee,10.00
    unexpected: B1057,2026-02-09,M8042,R-40,2026,fee,20.00
    unexpected: B1009,2026-03-01,M1575,R-41,2026,credit,20.00
    unexpected: B1009,2026-03-01,M1907,R-41,2026,fee,20.00
    unexpected: B1039,2026-03-10,M7666,R-41,2026,credit,20.00
    unexpected: B1039,2026-03-10,M8042,R-41,2026,fee,30.00
    unexpected: B1024,2026-04-28,M5473,R-41,2026,fee,60.00
    unexpected: B1007,2026-05-10,M0635,R-41,2026,credit,70.00
    unexpected: B1016,2026-06-12,M3405,R-41,2026,fee,40.00
  credits.csv: 6 of 7 expected rows found, 4 unexpected rows
    missing:    M0635,60.00
    unexpected: M0635,70.00
    unexpected: M1575,20.00
    unexpected: M7666,20.00
    unexpected: M8449,50.00
  owed.csv: 26 of 33 expected rows found, 8 unexpected rows
    missing:    M1891,50.00
    missing:    M1907,20.00
    missing:    M3405,35.00
    missing:    M4507,5.00
    missing:    M4524,55.00
    missing:    M5473,35.00
    missing:    M6504,35.00
    unexpected: M0703,10.00
    unexpected: M1655,10.00
    unexpected: M1891,80.00
    unexpected: M3359,35.00
    unexpected: M4501,25.00
    unexpected: M4524,35.00
    unexpected: M5387,35.00
    unexpected: M6441,35.00
  open_items.csv: 37 of 44 expected rows found, 9 unexpected rows
    missing:    M1891,2026,event,2026-03-05,35.00,15.00
    missing:    M1907,2026,fee,2026-01-01,20.00,20.00
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4507,2026,fee,2026-01-01,120.00,5.00
    missing:    M4524,2026,fee,2026-02-04,20.00,20.00
    missing:    M5473,2026,fee,2026-01-01,60.00,35.00
    missing:    M6504,2026,fee,2026-01-01,40.00,35.00
    unexpected: M0703,2025,reminder_fee,2025-01-01,10.00,10.00
    unexpected: M1655,2025,reminder_fee,2025-01-01,10.00,10.00
    unexpected: M1891,2025,event,2025-01-01,10.00,10.00
    unexpected: M1891,2026,event,2026-03-05,35.00,35.00
    unexpected: M3359,2026,event,2026-03-05,35.00,35.00
    unexpected: M4501,2026,event,2026-09-26,35.00,25.00
    unexpected: M5387,2026,event,2026-05-25,35.00,35.00
    unexpected: M6441,2026,event,2026-05-25,35.00,35.00
  reminders.csv: 12 of 18 expected rows found, 0 unexpected rows
    missing:    M1907,2026,1,20.00,0.00
    missing:    M3405,2026,1,35.00,0.00
    missing:    M4507,2026,1,5.00,0.00
    missing:    M4524,2026,1,55.00,0.00
    missing:    M5473,2026,1,35.00,0.00
    missing:    M6504,2026,1,35.00,0.00
  letters/M1907.txt: missing
  letters/M3405.txt: missing
  letters/M4268.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M4507.txt: missing
  letters/M4524.txt: missing
  letters/M5473.txt: missing
  letters/M6504.txt: missing
  letters/M9419.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  journal.csv: 70 of 195 expected rows found, 136 unexpected rows
    missing:    71,2026-01-01,2000,1100,30.00,Credit used M1417
    missing:    72,2026-01-01,2000,1100,120.00,Credit used M8844
    missing:    73,2026-01-07,1100,3000,40.00,Fee 2026 M3405
    missing:    74,2026-01-17,1100,3000,40.00,Fee 2026 M5705
    missing:    75,2026-01-17,1020,1100,260.00,Payment B1028
    missing:    76,2026-01-19,1020,1100,260.00,Payment B1008
    missing:    77,2026-01-28,4200,1020,785.04,Receipt R012 Balls
    missing:    78,2026-02-02,4500,1020,65.48,Receipt R011 Insurance
    unexpected: 71,2026-01-07,1100,3000,40.00,Fee 2026 M3405
    unexpected: 72,2026-01-17,1100,3000,40.00,Fee 2026 M5705
    unexpected: 73,2026-02-04,1100,3000,20.00,Fee 2026 M4524
    unexpected: 74,2026-02-07,1100,3000,40.00,Fee 2026 M4818
    unexpected: 75,2026-02-09,1100,3000,90.00,Fee 2026 M8034
    unexpected: 76,2026-02-18,1100,3000,60.00,Fee 2026 M1043
    unexpected: 77,2026-04-01,1100,3000,40.00,Fee 2026 M3066
    unexpected: 78,2026-05-20,1100,3000,120.00,Fee 2026 M3431
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3300,0.00,203.00,-203.00
    unexpected: 1100,7625.00,5745.00,1880.00
    unexpected: 2000,160.00,715.00,-555.00
    unexpected: 3100,0.00,50.00,-50.00
    unexpected: 3300,0.00,133.00,-133.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7728.0, "expenses": 6022.94, "result": 1705.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1880.0, "2000": -555.0, "2100": -600.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('GrpHdr', 'CtrlSum', '130.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
    unexpected: ('Tx', 'RCUR', 'M4501-2026', '25.00', 'MD0006', '2023-03-08', 'Marco Bachmann', 'CH9328976428879616860')
  collections.csv: 3 of 3 expected rows found, 1 unexpected rows
    unexpected: MD0006,M4501,RCUR,25.00
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5460.0, "open_total": 1810.0, "open_previous_years": 40.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 133.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
  donations.csv: 2 of 4 expected rows found, 0 unexpected rows
    missing:    B1057,2026-02-09,20.00,Werner Marti
    missing:    B1056,2026-07-09,50.00,Olivia Suter
SET ds255: NOT OK (0.757) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, report.json, privacy, donations.csv
  allocations.csv: 79 of 86 expected rows found, 7 unexpected rows
    missing:    B1053,2026-03-21,M7481,R-41,2024,event,80.00
    missing:    B1031,2026-07-02,M4873,R-41,2026,credit,15.00
    missing:    B1031,2026-07-02,M5034,R-41,2026,event,25.00
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    missing:    B1037,2026-11-04,M5778,R-41,2026,event,25.00
    missing:    B1037,2026-11-04,M6062,R-41,2026,fee,35.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,event,20.00
    unexpected: B1074,2026-02-09,M5336,R-40,2026,fee,20.00
    unexpected: B1074,2026-02-09,M5336,R-40,2026,credit,30.00
    unexpected: B1053,2026-03-21,M7481,R-41,2026,credit,80.00
    unexpected: B1031,2026-07-02,M4873,R-41,2026,credit,40.00
    unexpected: B1034,2026-09-02,M5336,R-43,2026,credit,20.00
    unexpected: B1037,2026-11-04,M6062,R-41,2026,fee,60.00
    unexpected: B1004,2026-11-21,M0757,R-41,2026,fee,20.00
  credits.csv: 4 of 5 expected rows found, 2 unexpected rows
    missing:    M4873,15.00
    unexpected: M4873,40.00
    unexpected: M5336,50.00
  owed.csv: 27 of 29 expected rows found, 3 unexpected rows
    missing:    M0757,20.00
    missing:    M6062,25.00
    unexpected: M0382,20.00
    unexpected: M5034,25.00
    unexpected: M5778,25.00
  open_items.csv: 32 of 34 expected rows found, 5 unexpected rows
    missing:    M0757,2026,fee,2026-01-01,20.00,20.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    unexpected: M0382,2026,event,2026-08-26,20.00,20.00
    unexpected: M5034,2026,event,2026-04-23,25.00,25.00
    unexpected: M5778,2026,event,2026-05-02,25.00,25.00
    unexpected: M8540,2026,credit,2026-01-01,120.00,120.00
    unexpected: M9665,2026,credit,2026-01-01,200.00,200.00
  reminders.csv: 19 of 21 expected rows found, 0 unexpected rows
    missing:    M0757,2026,1,20.00,0.00
    missing:    M6062,2026,1,25.00,0.00
  letters/M0757.txt: missing
  letters/M6062.txt: missing
  journal.csv: 73 of 207 expected rows found, 139 unexpected rows
    missing:    74,2026-01-01,2000,1100,80.00,Credit used M8540
    missing:    75,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    missing:    76,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    missing:    77,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    missing:    78,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    missing:    79,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    81,2026-01-18,1020,2100,20.00,Unassigned B1061
    unexpected: 74,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    unexpected: 75,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    unexpected: 76,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    unexpected: 77,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    unexpected: 78,2026-01-27,1100,3000,120.00,Fee 2026 M5795
    unexpected: 79,2026-02-25,1100,3000,120.00,Fee 2026 M9304
    unexpected: 80,2026-03-07,1100,3000,80.00,Fee 2026 M8455
    unexpected: 81,2026-03-17,1100,3000,20.00,Fee 2026 M5336
  trial_balance.csv: 10 of 13 expected rows found, 3 unexpected rows
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2000,80.00,665.00,-585.00
    missing:    3300,0.00,300.00,-300.00
    unexpected: 1100,7855.00,5820.00,2035.00
    unexpected: 2000,160.00,820.00,-660.00
    unexpected: 3300,0.00,250.00,-250.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 8025.0, "expenses": 6931.85, "result": 1093.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2035.0, "2000": -660.0, "2100": -1060.0}}
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 32, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5320.0, "open_total": 2015.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 250.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
  donations.csv: 3 of 4 expected rows found, 0 unexpected rows
    missing:    B1074,2026-02-09,50.00,Olivia Brunner
SET ds266: NOT OK (0.797) wrong outputs: allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, collections.csv, report.json, donations.csv
  allocations.csv: 83 of 92 expected rows found, 8 unexpected rows
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1072,2026-03-14,M9383,R-41,2026,fee,100.00
    missing:    B1071,2026-06-22,M8878,R-41,2026,event,20.00
    missing:    B1071,2026-06-22,M8996,R-41,2026,fee,40.00
    missing:    B1073,2026-09-10,M9978,R-40,2026,fee,80.00
    missing:    B1045,2026-10-04,M5534,R-41,2026,credit,25.00
    unexpected: B1050,2026-02-09,M6899,R-41,2026,fee,60.00
    unexpected: B1078,2026-02-09,M9978,R-40,2026,fee,20.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9901,R-41,2026,fee,20.00
    unexpected: B1071,2026-06-22,M8996,R-41,2026,fee,60.00
    unexpected: B1073,2026-09-10,M9978,R-40,2026,fee,60.00
    unexpected: B1073,2026-09-10,M9978,R-40,2026,event,20.00
    unexpected: B1045,2026-10-04,M5534,R-41,2026,credit,60.00
  credits.csv: 8 of 9 expected rows found, 1 unexpected rows
    missing:    M5534,25.00
    unexpected: M5534,60.00
  owed.csv: 36 of 41 expected rows found, 5 unexpected rows
    missing:    M6899,35.00
    missing:    M8996,20.00
    missing:    M9383,55.00
    missing:    M9901,20.00
    missing:    M9978,20.00
    unexpected: M5869,35.00
    unexpected: M6843,35.00
    unexpected: M8878,20.00
    unexpected: M9312,40.00
    unexpected: M9383,35.00
  open_items.csv: 48 of 53 expected rows found, 5 unexpected rows
    missing:    M6899,2026,fee,2026-01-01,60.00,35.00
    missing:    M8996,2026,fee,2026-01-01,60.00,20.00
    missing:    M9383,2026,fee,2026-01-01,120.00,20.00
    missing:    M9901,2026,fee,2026-12-27,20.00,20.00
    missing:    M9978,2026,event,2026-04-20,20.00,20.00
    unexpected: M5869,2026,event,2026-02-24,35.00,35.00
    unexpected: M6843,2026,event,2026-02-24,35.00,35.00
    unexpected: M8878,2026,event,2026-04-20,20.00,20.00
    unexpected: M9312,2026,event,2026-04-20,20.00,20.00
    unexpected: M9312,2026,event,2026-04-20,20.00,20.00
  reminders.csv: 18 of 21 expected rows found, 0 unexpected rows
    missing:    M6899,2026,1,35.00,0.00
    missing:    M8996,2026,1,20.00,0.00
    missing:    M9383,2026,1,55.00,0.00
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M6899.txt: missing
  letters/M8996.txt: missing
  letters/M9383.txt: missing
  journal.csv: 83 of 228 expected rows found, 148 unexpected rows
    missing:    84,2026-01-01,1020,1100,70.00,Payment B1011
    missing:    85,2026-01-01,2000,1100,5.00,Credit used M4287
    missing:    86,2026-01-01,2000,1100,12.50,Credit used M7089
    missing:    87,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    missing:    88,2026-01-12,1020,2100,60.00,Unassigned B1057
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    90,2026-01-25,1100,3200,25.00,Event E02 M2419
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    unexpected: 84,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    unexpected: 85,2026-02-24,1100,3000,120.00,Fee 2026 M4983
    unexpected: 86,2026-02-25,1100,3000,120.00,Fee 2026 M0605
    unexpected: 87,2026-08-21,1100,3000,60.00,Fee 2026 M1527
    unexpected: 88,2026-08-21,1100,3000,60.00,Fee 2026 M8389
    unexpected: 89,2026-08-28,1100,3000,40.00,Fee 2026 M0124
    unexpected: 90,2026-11-01,1100,3000,40.00,Fee 2026 M1939
    unexpected: 91,2026-11-07,1100,3000,60.00,Fee 2026 M0544
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2000,17.50,335.00,-317.50
    missing:    3100,0.00,10.00,-10.00
    missing:    3300,0.00,203.00,-203.00
    unexpected: 1100,8485.00,5635.00,2850.00
    unexpected: 2000,17.50,370.00,-352.50
    unexpected: 3100,0.00,20.00,-20.00
    unexpected: 3300,0.00,183.00,-183.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8398.0, "expenses": 4111.58, "result": 4286.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2850.0, "2000": -352.5, "2100": -1540.0}}
  collections.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 34, "youth": 31, "student": 6, "pensioner": 20, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5340.0, "open_total": 2660.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 183.0}
  donations.csv: 3 of 4 expected rows found, 0 unexpected rows
    missing:    B1078,2026-02-09,20.00,Simon Keller
ACCEPTANCE exact=0 of=3 mean=0.7447

```
