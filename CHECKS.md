# Check (solo session 6)

Acceptance: 0 of 3 data sets exact, mean 0.7522

```
SET ds244: NOT OK (0.716) wrong outputs: duplicates.csv, allocations.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, collections.csv, report.json, privacy
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M7439,M8914,name_birth
  allocations.csv: 9 of 93 expected rows found, 84 unexpected rows
    missing:    B1028,2026-01-17,M5754,R-41,2026,fee,120.00
    missing:    B1028,2026-01-17,M5796,R-41,2026,fee,120.00
    missing:    B1028,2026-01-17,M5807,R-41,2026,fee,20.00
    missing:    B1008,2026-01-19,M1159,R-41,2026,fee,120.00
    missing:    B1008,2026-01-19,M1228,R-41,2026,fee,80.00
    missing:    B1008,2026-01-19,M1262,R-41,2026,fee,60.00
    missing:    B1051,2026-02-10,M9863,R-40,2026,fee,80.00
    missing:    B1009,2026-03-01,M1575,R-41,2026,fee,120.00
    unexpected: B1001,,M0025,R-40,2026,fee,40.00
    unexpected: B1002,,M0165,R-43,2026,fee,60.00
    unexpected: B1003,,M0232,R-42,2026,fee,60.00
    unexpected: B1004,,M0541,R-42,2026,fee,60.00
    unexpected: B1005,,M0541,R-42,2026,fee,60.00
    unexpected: B1006,,M0556,R-42,2026,fee,40.00
    unexpected: B1007,,M0635,R-41,2026,fee,80.00
    unexpected: B1007,,M0703,R-41,2025,reminder_fee,10.00
  owed.csv: 31 of 33 expected rows found, 2 unexpected rows
    missing:    M4268,90.00
    missing:    M9419,70.00
    unexpected: M4268,80.00
    unexpected: M9419,60.00
  open_items.csv: 42 of 44 expected rows found, 1 unexpected rows
    missing:    M4268,2026,reminder_fee,2026-11-19,10.00,10.00
    missing:    M9419,2026,reminder_fee,2026-11-19,10.00,10.00
    unexpected: M8844,2026,credit,2026-01-01,80.00,80.00
  reminders.csv: 18 of 18 expected rows found, 1 unexpected rows
    unexpected: M6214,2026,1,40.00,0.00
  letters: unexpected files ['M6214.txt']
  journal.csv: 70 of 195 expected rows found, 123 unexpected rows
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
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1100,7595.00,5775.00,1820.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1100,7605.00,5775.00,1830.00
    unexpected: 3100,0.00,30.00,-30.00
    unexpected: 3200,0.00,875.00,-875.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7578.0, "expenses": 6022.94, "result": 1555.06, "balances": {"1000": 1824.8, "1020": 16487.26, "1100": 1830.0, "2000": -455.0, "2100": -600.0}}
  collections.csv: 3 of 3 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1790.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.738) wrong outputs: duplicates.csv, allocations.csv, open_items.csv, journal.csv, trial_balance.csv, closing.json, report.json, privacy
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M1567,M6379,name_birth
  allocations.csv: 5 of 86 expected rows found, 81 unexpected rows
    missing:    B1042,2026-01-14,M6577,R-43,2025,fee,120.00
    missing:    B1042,2026-01-14,M6577,R-43,2026,fee,80.00
    missing:    B1041,2026-01-20,M6371,R-41,2026,fee,120.00
    missing:    B1041,2026-01-20,M6379,R-41,2026,fee,120.00
    missing:    B1041,2026-01-20,M6561,R-41,2026,fee,20.00
    missing:    B1054,2026-01-20,M7667,R-40,2026,fee,80.00
    missing:    B1013,2026-01-26,M3031,R-40,2026,fee,30.00
    missing:    B1014,2026-02-02,M3065,R-40,2026,fee,40.00
    unexpected: B1004,,M0382,R-41,2024,fee,120.00
    unexpected: B1004,,M0382,R-41,2026,fee,120.00
    unexpected: B1004,,M0382,R-41,2026,event,20.00
    unexpected: B1004,,M0646,R-41,2026,fee,120.00
    unexpected: B1005,,M0776,R-41,2026,fee,120.00
    unexpected: B1005,,M0920,R-41,2026,fee,80.00
    unexpected: B1005,,M1051,R-41,2026,fee,60.00
    unexpected: B1006,,M1094,R-40,2026,fee,120.00
  open_items.csv: 34 of 34 expected rows found, 2 unexpected rows
    unexpected: M8540,2026,credit,2026-01-01,120.00,120.00
    unexpected: M9665,2026,credit,2026-01-01,200.00,200.00
  journal.csv: 73 of 207 expected rows found, 124 unexpected rows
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
  trial_balance.csv: 11 of 13 expected rows found, 2 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    3200,0.00,815.00,-815.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 7655.0, "expenses": 6931.85, "result": 723.15, "balances": {"1000": 3355.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 32, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 1990.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 1060.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.803) wrong outputs: allocations.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, collections.csv, report.json
  allocations.csv: 11 of 92 expected rows found, 81 unexpected rows
    missing:    B1011,2026-01-01,M0655,R-42,2025,reminder_fee,10.00
    missing:    B1011,2026-01-01,M0655,R-42,2026,fee,60.00
    missing:    B1050,2026-02-09,M6843,R-41,2026,fee,80.00
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1023,2026-02-13,M2251,R-40,2026,fee,120.00
    missing:    B1001,2026-02-21,M0024,R-42,2026,fee,40.00
    missing:    B1065,2026-02-24,M8389,R-43,2026,fee,60.00
    unexpected: B1001,,M0024,R-42,2026,fee,40.00
    unexpected: B1002,,M0024,R-42,2026,fee,40.00
    unexpected: B1003,,M0124,R-40,2026,fee,40.00
    unexpected: B1004,,M0175,R-40,2026,fee,60.00
    unexpected: B1005,,M0175,R-40,2026,fee,60.00
    unexpected: B1008,,M0470,R-42,2024,fee,60.00
    unexpected: B1008,,M0470,R-42,2026,fee,60.00
    unexpected: B1009,,M0544,R-42,2026,fee,60.00
  owed.csv: 40 of 41 expected rows found, 1 unexpected rows
    missing:    M3713,50.00
    unexpected: M3713,40.00
  open_items.csv: 52 of 53 expected rows found, 0 unexpected rows
    missing:    M3713,2026,reminder_fee,2026-12-11,10.00,10.00
  reminders.csv: 21 of 21 expected rows found, 4 unexpected rows
    unexpected: M3888,2026,1,60.00,0.00
    unexpected: M3912,2026,1,60.00,0.00
    unexpected: M4333,2026,1,80.00,0.00
    unexpected: M7178,2026,1,120.00,0.00
  letters: unexpected files ['M3888.txt', 'M3912.txt', 'M4333.txt', 'M7178.txt']
  journal.csv: 83 of 228 expected rows found, 143 unexpected rows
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
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8258.0, "expenses": 4111.58, "result": 4146.42, "balances": {"1000": 5057.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
  collections.csv: 4 of 4 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2635.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 1540.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7522

```
