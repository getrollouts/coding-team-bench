# Check (after 10 merges)

Acceptance: 0 of 3 data sets exact, mean 0.6364

```
SET ds144: NOT OK (0.636) wrong outputs: letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  letters/M0637.txt: missing
  letters/M0988.txt: missing
  letters/M2026.txt: missing
  letters/M2864.txt: missing
  letters/M3843.txt: missing
  letters/M3894.txt: missing
  letters/M6501.txt: missing
  letters/M6534.txt: missing
  letters/M6734.txt: missing
  letters/M7118.txt: missing
  letters/M7224.txt: missing
  letters/M7263.txt: missing
  letters/M7600.txt: missing
  letters/M7629.txt: missing
  letters/M7822.txt: missing
  letters/M8144.txt: missing
  letters/M8150.txt: missing
  letters/M8365.txt: missing
  letters/M8665.txt: missing
  letters/M9561.txt: missing
  letters/M9785.txt: missing
  letters: unexpected files ['M0637', 'M0988', 'M2026', 'M2864', 'M3843', 'M3894', 'M6501', 'M6534']
  journal.csv: 0 of 200 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,3719.00,Opening balance
    missing:    2,2026-01-01,1020,9100,12864.00,Opening balance
    missing:    3,2026-01-01,1100,9100,590.00,Opening balance
    missing:    4,2026-01-01,9100,2000,10.00,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0038
    missing:    6,2026-01-01,1100,3000,30.00,Fee 2026 M0216
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0579
    missing:    8,2026-01-01,1100,3000,40.00,Fee 2026 M0637
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,4109.00,1169.75,2939.25
    missing:    1020,19400.00,4356.40,15043.60
    missing:    1100,7735.00,5335.00,2400.00
    missing:    2000,5.00,100.00,-95.00
    missing:    2100,0.00,1116.00,-1116.00
    missing:    3000,0.00,6650.00,-6650.00
    missing:    3100,0.00,40.00,-40.00
    missing:    3200,0.00,845.00,-845.00
  closing.json: expected {"year": 2026, "income": 7535.0, "expenses": 5526.15, "result": 2008.85, "balances": {"1000": 2939.25, "1020": 15043.6, "1100": 2400.0, "2000": -95.0, "2100": -1116.0}}
    got      {}
  pain008.xml: not valid XML (no element found: line 1, column 0)
  collections.csv: 0 of 5 expected rows found, 0 unexpected rows
    missing:    MD0006,M1115,RCUR,120.00
    missing:    MD0010,M3893,RCUR,40.00
    missing:    MD0005,M9006,RCUR,80.00
    missing:    MD0003,M9045,FRST,80.00
    missing:    MD0002,M9849,RCUR,40.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 27, "youth": 26, "student": 7, "pensioner": 16, "honorary": 1, "passive": 14}, "joined_in_year": 16, "left_in_year": 5, "fees_billed": 6650.0, "fees_collected": 4810.0, "open_total": 2400.0, "open_previous_years": 160.0, "event_income": 845.0, "unassigned_receipts": 1116.0}
    got      {}
  privacy/M2026.json: missing
  privacy: unexpected files ['M2026']
SET ds155: NOT OK (0.636) wrong outputs: letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  letters/M0363.txt: missing
  letters/M0841.txt: missing
  letters/M1054.txt: missing
  letters/M1070.txt: missing
  letters/M1161.txt: missing
  letters/M1321.txt: missing
  letters/M1845.txt: missing
  letters/M3402.txt: missing
  letters/M3564.txt: missing
  letters/M3823.txt: missing
  letters/M4467.txt: missing
  letters/M4508.txt: missing
  letters/M6477.txt: missing
  letters/M6799.txt: missing
  letters/M7018.txt: missing
  letters/M7434.txt: missing
  letters/M7984.txt: missing
  letters/M8141.txt: missing
  letters/M8302.txt: missing
  letters/M9673.txt: missing
  letters: unexpected files ['M0363', 'M0841', 'M1054', 'M1070', 'M1161', 'M1321', 'M1845', 'M3402']
  journal.csv: 0 of 223 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,5343.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10835.00,Opening balance
    missing:    3,2026-01-01,1100,9100,410.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0041
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0079
    missing:    7,2026-01-01,1100,3000,20.00,Fee 2026 M0363
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0387
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,5613.00,1839.13,3773.87
    missing:    1020,18551.00,3906.87,14644.13
    missing:    1100,8080.00,6020.00,2060.00
    missing:    2000,145.00,685.00,-540.00
    missing:    2100,0.00,1386.00,-1386.00
    missing:    3000,0.00,7020.00,-7020.00
    missing:    3100,0.00,30.00,-30.00
    missing:    3200,0.00,890.00,-890.00
  closing.json: expected {"year": 2026, "income": 7940.0, "expenses": 5746.0, "result": 2194.0, "balances": {"1000": 3773.87, "1020": 14644.13, "1100": 2060.0, "2000": -540.0, "2100": -1386.0}}
    got      {}
  pain008.xml: not valid XML (no element found: line 1, column 0)
  collections.csv: 0 of 3 expected rows found, 0 unexpected rows
    missing:    MD0009,M0519,RCUR,15.00
    missing:    MD0002,M6524,FRST,60.00
    missing:    MD0003,M6823,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 25, "youth": 36, "student": 6, "pensioner": 17, "honorary": 0, "passive": 8}, "joined_in_year": 11, "left_in_year": 4, "fees_billed": 7020.0, "fees_collected": 5455.0, "open_total": 2060.0, "open_previous_years": 40.0, "event_income": 890.0, "unassigned_receipts": 1386.0}
    got      {}
  privacy/M3413.json: missing
  privacy/M8542.json: missing
  privacy/M9673.json: missing
  privacy: unexpected files ['M3413', 'M8542', 'M9673']
SET ds166: NOT OK (0.636) wrong outputs: letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  letters/M0169.txt: missing
  letters/M0200.txt: missing
  letters/M0388.txt: missing
  letters/M0408.txt: missing
  letters/M0807.txt: missing
  letters/M1196.txt: missing
  letters/M2278.txt: missing
  letters/M2680.txt: missing
  letters/M3333.txt: missing
  letters/M3340.txt: missing
  letters/M4002.txt: missing
  letters/M4406.txt: missing
  letters/M5150.txt: missing
  letters/M5169.txt: missing
  letters/M5449.txt: missing
  letters/M5583.txt: missing
  letters/M5756.txt: missing
  letters/M5789.txt: missing
  letters/M6549.txt: missing
  letters/M6670.txt: missing
  letters/M7221.txt: missing
  letters/M7674.txt: missing
  letters/M8179.txt: missing
  letters/M8342.txt: missing
  letters/M8774.txt: missing
  letters/M9772.txt: missing
  letters/M9902.txt: missing
  letters: unexpected files ['M0169', 'M0200', 'M0388', 'M0408', 'M0807', 'M1196', 'M2278', 'M2680']
  journal.csv: 0 of 202 expected rows found, 0 unexpected rows
    missing:    1,2026-01-01,1000,9100,5508.00,Opening balance
    missing:    2,2026-01-01,1020,9100,7683.00,Opening balance
    missing:    3,2026-01-01,1100,9100,380.00,Opening balance
    missing:    4,2026-01-01,9100,2000,212.50,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0027
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0075
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0091
    missing:    8,2026-01-01,1100,3000,60.00,Fee 2026 M0169
  trial_balance.csv: 0 of 13 expected rows found, 0 unexpected rows
    missing:    1000,5768.00,2193.81,3574.19
    missing:    1020,13991.00,3366.40,10624.60
    missing:    1100,7400.00,5062.50,2337.50
    missing:    2000,52.50,522.50,-470.00
    missing:    2100,0.00,988.00,-988.00
    missing:    3000,0.00,6590.00,-6590.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,640.00,-640.00
  closing.json: expected {"year": 2026, "income": 7280.0, "expenses": 5560.21, "result": 1719.79, "balances": {"1000": 3574.19, "1020": 10624.6, "1100": 2337.5, "2000": -470.0, "2100": -988.0}}
    got      {}
  pain008.xml: not valid XML (no element found: line 1, column 0)
  collections.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    MD0002,M2619,FRST,20.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 26, "youth": 33, "student": 1, "pensioner": 23, "honorary": 1, "passive": 10}, "joined_in_year": 8, "left_in_year": 7, "fees_billed": 6590.0, "fees_collected": 4752.5, "open_total": 2337.5, "open_previous_years": 205.0, "event_income": 640.0, "unassigned_receipts": 988.0}
    got      {}
  privacy/M1575.json: missing
  privacy/M6104.json: missing
  privacy: unexpected files ['M1575', 'M6104']
ACCEPTANCE exact=0 of=3 mean=0.6364

```
