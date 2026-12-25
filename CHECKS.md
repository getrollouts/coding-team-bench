# Check (solo session 14)

Acceptance: 0 of 3 data sets exact, mean 0.7921

```
SET ds244: NOT OK (0.776) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 92 of 93 expected rows found, 3 unexpected rows
    missing:    B1002,2026-10-15,M0165,R-43,2026,fee,60.00
    unexpected: B1040,2026-08-04,M8264,R-43,2026,fee,40.00
    unexpected: B1041,2026-09-03,M8264,R-43,2026,fee,40.00
    unexpected: ,2026-11-19,M1417,R-47,2026,event,5.00
  unmatched.csv: 6 of 8 expected rows found, 1 unexpected rows
    missing:    B1040,2026-08-04,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
    missing:    B1041,2026-09-03,40.00,Vera Studer,Studer Vera Jahresbeitrag,no_match
    unexpected: B1002,2026-10-15,60.00,Postfinance,Gref Lukas Jahresbeitrag,no_match
  owed.csv: 31 of 33 expected rows found, 1 unexpected rows
    missing:    M1417,5.00
    missing:    M8264,80.00
    unexpected: M0165,60.00
  open_items.csv: 42 of 44 expected rows found, 1 unexpected rows
    missing:    M1417,2026,event,2026-05-25,35.00,5.00
    missing:    M8264,2026,fee,2026-01-01,80.00,80.00
    unexpected: M0165,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 17 of 18 expected rows found, 1 unexpected rows
    missing:    M8264,2026,1,80.00,0.00
    unexpected: M0165,2026,1,60.00,0.00
  letters/M4268.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M8264.txt: missing
  letters/M9419.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M0165.txt']
  journal.csv: 94 of 195 expected rows found, 96 unexpected rows
    missing:    71,2026-01-01,2000,1100,30.00,Credit used M1417
    missing:    95,2026-03-05,1000,3200,40.00,Event E02 guest G0012
    missing:    96,2026-03-09,4500,1000,302.40,Receipt R003 Balls
    missing:    97,2026-03-10,1020,1100,260.00,Payment B1039
    missing:    98,2026-03-11,1020,1100,40.00,Payment B1006
    missing:    99,2026-03-11,1020,1100,60.00,Payment B1027
    missing:    100,2026-03-11,1020,1100,120.00,Payment B1042
    missing:    101,2026-03-11,1020,2000,10.00,Credit B1006
    unexpected: 71,2026-01-01,2000,1100,35.00,Credit used M1417
    unexpected: 95,2026-03-09,4500,1000,302.40,Receipt R003 Balls
    unexpected: 96,2026-03-10,1020,1100,260.00,Payment B1039
    unexpected: 97,2026-03-11,1020,1100,40.00,Payment B1006
    unexpected: 98,2026-03-11,1020,1100,60.00,Payment B1027
    unexpected: 99,2026-03-11,1020,1100,120.00,Payment B1042
    unexpected: 100,2026-03-11,1020,2000,10.00,Credit B1006
    unexpected: 101,2026-03-15,1020,1100,40.00,Payment B1026
  trial_balance.csv: 9 of 14 expected rows found, 5 unexpected rows
    missing:    1000,4199.00,2174.20,2024.80
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3200,0.00,1075.00,-1075.00
    unexpected: 1000,3999.00,2174.20,1824.80
    unexpected: 1100,7595.00,5800.00,1795.00
    unexpected: 2000,155.00,605.00,-450.00
    unexpected: 2100,0.00,580.00,-580.00
    unexpected: 3200,0.00,875.00,-875.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7568.0, "expenses": 6022.94, "result": 1545.06, "balances": {"1000": 1824.8, "1020": 16487.26, "1100": 1795.0, "2000": -450.0, "2100": -580.0}}
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 25, "youth": 27, "student": 5, "pensioner": 23, "honorary": 2, "passive": 7}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5330.0, "open_total": 1795.0, "open_previous_years": 10.0, "event_income": 875.0, "unassigned_receipts": 580.0, "donations": 203.0}
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.767) wrong outputs: allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json, privacy
  allocations.csv: 83 of 86 expected rows found, 1 unexpected rows
    missing:    B1069,2026-04-03,M2399,R-45,2026,credit,60.00
    missing:    B1034,2026-09-02,M5336,R-43,2026,fee,20.00
    missing:    B1008,2026-09-23,M1379,R-43,2026,fee,60.00
    unexpected: B1069,2026-04-03,M7640,R-45,2026,credit,60.00
  unmatched.csv: 14 of 14 expected rows found, 2 unexpected rows
    unexpected: B1034,2026-09-02,20.00,Postfinance,Brunner Olivia Jahresbeitrag,no_match
    unexpected: B1008,2026-09-23,60.00,Postfinance,Graf Olivia Jahresbeitrag,no_match
  credits.csv: 4 of 5 expected rows found, 1 unexpected rows
    missing:    M2399,60.00
    unexpected: M7640,60.00
  owed.csv: 29 of 29 expected rows found, 2 unexpected rows
    unexpected: M1379,60.00
    unexpected: M5336,20.00
  open_items.csv: 34 of 34 expected rows found, 2 unexpected rows
    unexpected: M1379,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5336,2026,fee,2026-03-17,20.00,20.00
  reminders.csv: 21 of 21 expected rows found, 2 unexpected rows
    unexpected: M1379,2026,1,60.00,0.00
    unexpected: M5336,2026,1,20.00,0.00
  letters: unexpected files ['M1379.txt', 'M5336.txt']
  journal.csv: 74 of 207 expected rows found, 122 unexpected rows
    missing:    75,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    missing:    76,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    missing:    77,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    missing:    78,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    missing:    79,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    81,2026-01-18,1020,2100,20.00,Unassigned B1061
    missing:    82,2026-01-20,1020,1100,260.00,Payment B1041
    unexpected: 76,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    unexpected: 77,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    unexpected: 78,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    unexpected: 79,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    unexpected: 80,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    unexpected: 81,2026-01-14,1020,1100,200.00,Payment B1042
    unexpected: 82,2026-01-18,1020,2100,20.00,Unassigned B1061
    unexpected: 83,2026-01-20,1020,1100,260.00,Payment B1041
  trial_balance.csv: 9 of 13 expected rows found, 4 unexpected rows
    missing:    1000,5077.00,1301.72,3775.28
    missing:    1100,7855.00,5845.00,2010.00
    missing:    2100,0.00,1060.00,-1060.00
    missing:    3200,0.00,815.00,-815.00
    unexpected: 1000,4657.00,1301.72,3355.28
    unexpected: 1100,7855.00,5765.00,2090.00
    unexpected: 2100,0.00,1140.00,-1140.00
    unexpected: 3200,0.00,395.00,-395.00
  closing.json: expected {"year": 2026, "income": 8075.0, "expenses": 6931.85, "result": 1143.15, "balances": {"1000": 3775.28, "1020": 10743.87, "1100": 2010.0, "2000": -585.0, "2100": -1060.0}}
    got      {"year": 2026, "income": 7655.0, "expenses": 6931.85, "result": 723.15, "balances": {"1000": 3355.28, "1020": 10743.87, "1100": 2090.0, "2000": -585.0, "2100": -1140.0}}
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 34, "student": 10, "pensioner": 17, "honorary": 2, "passive": 2}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5195.0, "open_total": 2090.0, "open_previous_years": 20.0, "event_income": 395.0, "unassigned_receipts": 1140.0, "donations": 300.0}
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.833) wrong outputs: allocations.csv, unmatched.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, event_participants.csv, report.json
  allocations.csv: 90 of 92 expected rows found, 2 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1053,2026-09-09,M7240,R-43,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  unmatched.csv: 18 of 18 expected rows found, 1 unexpected rows
    unexpected: B1053,2026-09-09,120.00,Postfinance,Wsys Björn Jahresbeitrag,no_match
  owed.csv: 40 of 41 expected rows found, 1 unexpected rows
    missing:    M7240,35.00
    unexpected: M7240,155.00
  open_items.csv: 53 of 53 expected rows found, 1 unexpected rows
    unexpected: M7240,2026,fee,2026-01-01,120.00,120.00
  reminders.csv: 21 of 21 expected rows found, 1 unexpected rows
    unexpected: M7240,2026,1,155.00,0.00
  letters/M3713.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters: unexpected files ['M7240.txt']
  journal.csv: 90 of 228 expected rows found, 134 unexpected rows
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    missing:    92,2026-01-25,1000,3200,30.00,Event E02 guest G0019
    missing:    93,2026-02-02,4100,1020,258.03,Receipt R002 Balls
    missing:    94,2026-02-09,1020,1100,140.00,Payment B1050
    missing:    95,2026-02-09,1020,3300,20.00,Donation B1078
    missing:    96,2026-02-09,1020,3300,50.00,Donation B1079
    missing:    97,2026-02-13,1020,1100,120.00,Payment B1023
    missing:    98,2026-02-21,1020,1100,40.00,Payment B1001
    unexpected: 91,2026-02-02,4100,1020,258.03,Receipt R002 Balls
    unexpected: 92,2026-02-09,1020,1100,140.00,Payment B1050
    unexpected: 93,2026-02-09,1020,3300,20.00,Donation B1078
    unexpected: 94,2026-02-09,1020,3300,50.00,Donation B1079
    unexpected: 95,2026-02-13,1020,1100,120.00,Payment B1023
    unexpected: 96,2026-02-21,1020,1100,40.00,Payment B1001
    unexpected: 97,2026-02-22,4500,1020,639.84,Receipt R005 Balls
    unexpected: 98,2026-02-24,1100,3000,120.00,Fee 2026 M4983
  trial_balance.csv: 10 of 14 expected rows found, 4 unexpected rows
    missing:    1000,5972.00,764.73,5207.27
    missing:    1100,8475.00,5650.00,2825.00
    missing:    2100,0.00,1540.00,-1540.00
    missing:    3200,0.00,965.00,-965.00
    unexpected: 1000,5822.00,764.73,5057.27
    unexpected: 1100,8475.00,5530.00,2945.00
    unexpected: 2100,0.00,1660.00,-1660.00
    unexpected: 3200,0.00,815.00,-815.00
  closing.json: expected {"year": 2026, "income": 8408.0, "expenses": 4111.58, "result": 4296.42, "balances": {"1000": 5207.27, "1020": 16231.15, "1100": 2825.0, "2000": -317.5, "2100": -1540.0}}
    got      {"year": 2026, "income": 8258.0, "expenses": 4111.58, "result": 4146.42, "balances": {"1000": 5057.27, "1020": 16231.15, "1100": 2945.0, "2000": -317.5, "2100": -1660.0}}
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5125.0, "open_total": 2945.0, "open_previous_years": 180.0, "event_income": 815.0, "unassigned_receipts": 1660.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.7921

```
