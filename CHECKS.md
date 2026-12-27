# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.5276

```
^^^^^^^^^^^^^^^^^^^
  File "/work/repo/main.py", line 1117, in process_batch
    process_full_version(input_dir, output_dir, config, members_by_id, members_df,
    ~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                       open_items, allocations, credit_map, open_items_prev_df, credits_prev_df,
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<4 lines>...
                       member_status_history, unmatched, unique_bank_lines, audit_lines, [],
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                       owed_output, status_changes)
                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/main.py", line 1568, in process_full_version
    if left_date and left_date <= parse_date(req_date) and total_open <= 0 and credit_amt <= 0:
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: '<=' not supported between instances of 'datetime.date' and 'NoneType'
  members_current.csv: 99 of 101 expected rows found, 2 unexpected rows
    missing:    M2458,deleted,,2010-11-13,,,,,,F004,regular,2024-05-01,2026-04-18
    missing:    M9205,deleted,,1967-03-04,,,,,,,regular,2012-10-26,2026-07-09
    unexpected: M2458,Katrin,Wenger,2010-11-13,Bergstrasse 85,5070,Frick,katrin.wenger29@example.ch,CH5335214729161384385,F004,regular,2024-05-01,2026-04-18
    unexpected: M9205,Nina,Lüthi,1967-03-04,Seestrasse 82,5070,Frick,nina.luethi87@example.ch,CH0817187866199740779,,regular,2012-10-26,2026-07-09
  audit.csv: missing
  fees.csv: 97 of 98 expected rows found, 4 unexpected rows
    missing:    M9599,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    unexpected: M0239,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5822,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M7733,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9599,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 63 of 103 expected rows found, 18 unexpected rows
    missing:    ,2026-01-01,M9162,R-47,2026,event,20.00
    missing:    B1032,2026-01-09,M5214,R-41,2026,fee,60.00
    missing:    B1032,2026-01-09,M5292,R-41,2026,fee,60.00
    missing:    B1018,2026-02-04,M3431,R-41,2026,event,20.00
    missing:    B1018,2026-02-04,M3680,R-41,2025,fee,40.00
    missing:    B1038,2026-02-06,M6428,R-43,2025,fee,40.00
    missing:    B1038,2026-02-06,M6428,R-43,2026,fee,20.00
    missing:    B1022,2026-02-16,M4271,R-41,2026,fee,120.00
    unexpected: B1032,2026-01-09,M5214,R-43,2026,fee,60.00
    unexpected: B1032,2026-01-09,M5214,R-43,2026,credit,60.00
    unexpected: B1018,2026-02-04,M3680,R-41,2025,fee,60.00
    unexpected: B1022,2026-02-16,M4271,R-43,2026,fee,120.00
    unexpected: B1022,2026-02-16,M4271,R-43,2026,credit,140.00
    unexpected: B1009,2026-02-19,M1753,R-43,2026,fee,120.00
    unexpected: B1009,2026-02-19,M1753,R-43,2026,credit,140.00
    unexpected: B1015,2026-03-08,M2871,R-42,2026,fee,80.00
  unmatched.csv: 7 of 8 expected rows found, 3 unexpected rows
    missing:    B1003,2026-07-07,80.00,Simon Bühler,Beitrag Simon Bühler,no_match
    unexpected: B1038,2026-02-06,60.00,Postfinance,Mitgliedschaft Chloé Meyar,no_match
    unexpected: B1034,2026-06-01,60.00,Postfinance,Mitgliedschaft Laura Moer,no_match
    unexpected: B1054,2026-09-27,80.00,Postfinance,Baohmann Olivia Jahresbeitrag,no_match
  credits.csv: 2 of 8 expected rows found, 9 unexpected rows
    missing:    M0137,130.00
    missing:    M0239,200.00
    missing:    M0673,30.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    missing:    M9162,10.00
    unexpected: M0137,170.00
    unexpected: M0673,50.00
    unexpected: M1753,140.00
    unexpected: M2871,120.00
    unexpected: M4215,20.00
    unexpected: M4271,140.00
    unexpected: M5214,60.00
    unexpected: M8225,180.00
  owed.csv: 12 of 26 expected rows found, 18 unexpected rows
    missing:    M0665,105.00
    missing:    M3197,20.00
    missing:    M3216,20.00
    missing:    M3680,20.00
    missing:    M3779,25.00
    missing:    M4167,40.00
    missing:    M4422,20.00
    missing:    M4887,40.00
    unexpected: M1452,100.00
    unexpected: M1756,40.00
    unexpected: M3011,60.00
    unexpected: M3197,60.00
    unexpected: M4296,80.00
    unexpected: M4422,60.00
    unexpected: M5292,60.00
    unexpected: M5762,60.00
  open_items.csv: 15 of 33 expected rows found, 17 unexpected rows
    missing:    M0665,2026,fee,2026-01-01,80.00,80.00
    missing:    M0665,2026,event,2026-02-25,25.00,25.00
    missing:    M3197,2026,fee,2026-01-01,60.00,20.00
    missing:    M3216,2026,event,2026-03-22,20.00,20.00
    missing:    M3680,2025,fee,2025-01-01,60.00,20.00
    missing:    M3779,2026,event,2026-02-25,25.00,25.00
    missing:    M4167,2026,fee,2026-01-01,60.00,20.00
    missing:    M4167,2026,reminder_fee,2026-12-10,20.00,20.00
    unexpected: M1452,2026,fee,2026-01-01,100.00,100.00
    unexpected: M1756,2026,fee,2026-01-01,40.00,40.00
    unexpected: M3011,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3197,2026,fee,2026-01-01,60.00,60.00
    unexpected: M4296,2026,fee,2026-01-01,80.00,80.00
    unexpected: M4422,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5292,2026,fee,2026-01-01,60.00,60.00
    unexpected: M5762,2026,fee,2026-01-01,60.00,60.00
  reminders.csv: 10 of 17 expected rows found, 16 unexpected rows
    missing:    M0665,2026,1,105.00,0.00
    missing:    M3197,2026,1,20.00,0.00
    missing:    M4167,2026,3,20.00,20.00
    missing:    M4422,2026,1,20.00,0.00
    missing:    M6356,2026,1,140.00,0.00
    missing:    M8405,2026,1,20.00,0.00
    missing:    M9078,2026,1,40.00,0.00
    unexpected: M1452,2026,1,100.00,0.00
    unexpected: M1756,2026,1,40.00,0.00
    unexpected: M3011,2026,1,60.00,0.00
    unexpected: M3197,2026,1,60.00,0.00
    unexpected: M4296,2026,2,80.00,10.00
    unexpected: M4422,2026,1,60.00,0.00
    unexpected: M5292,2026,1,60.00,0.00
    unexpected: M5762,2026,2,60.00,10.00
  letters/M0665.txt: missing
  letters/M3197.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M4167.txt: missing
  letters/M4422.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M6356.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M8405.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 40.00'
  letters/M9078.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters: unexpected files ['M1452.txt', 'M1756.txt', 'M3011.txt', 'M4296.txt', 'M5292.txt', 'M5762.txt', 'M6428.txt', 'M8140.txt']
  journal.csv: 80 of 198 expected rows found, 103 unexpected rows
    missing:    81,2026-01-01,2000,1100,20.00,Credit used M9162
    missing:    82,2026-01-03,4100,1000,845.22,Receipt R008 Trainer
    missing:    83,2026-01-09,1020,1100,240.00,Payment B1028
    missing:    84,2026-01-09,1020,1100,120.00,Payment B1032
    missing:    85,2026-01-23,1020,1100,60.00,Payment B1039
    missing:    86,2026-02-04,1020,1100,320.00,Payment B1018
    missing:    87,2026-02-06,1020,1100,60.00,Payment B1038
    missing:    88,2026-02-08,1100,3000,120.00,Fee 2026 M6859
    unexpected: 81,2026-01-01,2000,1100,200.00,Credit used M0239
    unexpected: 82,2026-01-01,2000,1100,30.00,Credit used M9162
    unexpected: 83,2026-01-03,4100,1000,845.22,Receipt R008 Trainer
    unexpected: 84,2026-01-09,1020,1100,240.00,Payment B1028
    unexpected: 85,2026-01-09,1020,1100,60.00,Payment B1032
    unexpected: 86,2026-01-09,1020,2000,60.00,Credit B1032
    unexpected: 87,2026-01-23,1020,1100,60.00,Payment B1039
    unexpected: 88,2026-02-04,1020,1100,320.00,Payment B1018
  trial_balance.csv: 6 of 13 expected rows found, 7 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1020,13868.00,3851.30,10016.70
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
    unexpected: 1000,4395.00,2045.67,2349.33
    unexpected: 1020,13668.00,3851.30,9816.70
    unexpected: 1100,8460.00,5740.00,2720.00
    unexpected: 2000,230.00,1350.00,-1120.00
    unexpected: 2100,0.00,720.00,-720.00
    unexpected: 3100,0.00,30.00,-30.00
    unexpected: 3200,0.00,520.00,-520.00
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {"year": 2026, "income": 0, "expenses": 5896.97, "result": -5896.97, "balances": {"1000": 2349.33, "1020": 9816.7, "1100": 2720.0, "2000": -1120.0, "2100": -720.0}}
    missing:    ('GrpHdr', 'CtrlSum', '285.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('PmtInf', 'RCUR', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M6544-2026', '140.00', 'MD0008', '2026-04-20', 'Rosa Ammann', 'CH7518854805218279385')
    missing:    ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '2026-06-21', 'Urs Weber', 'CH5503386270129657981')
    missing:    ('Tx', 'RCUR', 'M3779-2026', '25.00', 'MD0006', '2025-03-23', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('GrpHdr', 'CtrlSum', '240.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 1 of 3 expected rows found, 1 unexpected rows
    missing:    MD0006,M3779,RCUR,25.00
    missing:    MD0008,M6544,FRST,140.00
    unexpected: MD0008,M6544,FRST,120.00
  event_participants.csv: 34 of 48 expected rows found, 3 unexpected rows
    missing:    E01,G0013,M3680,,cancelled,0.00
    missing:    E01,G0014,M9078,,cancelled,0.00
    missing:    E02,G0017,,Rosa Ammann,cancelled,0.00
    missing:    E02,G0022,M4271,,cancelled,0.00
    missing:    E02,G0028,M2057,,cancelled,0.00
    missing:    E02,G0019,M4422,,cancelled,0.00
    missing:    E03,G0035,M7393,,cancelled,0.00
    missing:    E03,G0042,M0137,,cancelled,0.00
    unexpected: E04,G0044,M7890,,place,20.00
    unexpected: E04,G0046,M6356,,place,20.00
    unexpected: E04,G0047,M3797,,place,20.00
  events_summary.csv: 3 of 4 expected rows found, 1 unexpected rows
    missing:    E04,General assembly dinner,2026-12-11,5,5,0,0.00,0.00
    unexpected: E04,General assembly dinner,2026-12-11,5,5,0,60.00,0.00
  report.json: missing or not valid JSON
  privacy_log.csv: missing
SET ds66: NOT OK (0.579) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  fees.csv: 95 of 97 expected rows found, 6 unexpected rows
    missing:    M1270,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    missing:    M6008,2026,honorary,honorary,0.00,0.00,0.00,0.00,0.00
    unexpected: M0508,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M1270,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M2097,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M2740,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5249,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M6008,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: 58 of 82 expected rows found, 14 unexpected rows
    missing:    B1027,2026-01-02,M3580,R-43,2026,fee,20.00
    missing:    B1005,2026-03-11,M0281,R-43,2026,fee,60.00
    missing:    B1054,2026-03-11,M8109,R-42,2026,event,20.00
    missing:    B1054,2026-03-11,M8109,R-42,2026,credit,30.00
    missing:    B1038,2026-04-06,M5563,R-41,2026,fee,60.00
    missing:    B1038,2026-04-06,M5626,R-41,2026,fee,120.00
    missing:    B1056,2026-06-04,M8273,R-40,2026,event,25.00
    missing:    B1056,2026-06-04,M8273,R-40,2026,credit,25.00
    unexpected: B1057,2026-02-18,M8466,R-43,2026,fee,80.00
    unexpected: B1054,2026-03-11,M8109,R-42,2026,credit,50.00
    unexpected: B1038,2026-04-06,M5563,R-43,2026,fee,60.00
    unexpected: B1038,2026-04-06,M5563,R-43,2026,credit,120.00
    unexpected: B1056,2026-06-04,M8273,R-40,2026,credit,50.00
    unexpected: B1007,2026-06-23,M1139,R-41,2026,fee,60.00
    unexpected: B1030,2026-07-07,M4634,R-42,2026,credit,10.00
    unexpected: B1023,2026-07-23,M3019,R-42,2026,credit,12.50
  unmatched.csv: 18 of 19 expected rows found, 3 unexpected rows
    missing:    B1057,2026-02-18,80.00,Zoe Keller,Beitrag Zoe Keler,no_match
    unexpected: B1027,2026-01-02,20.00,Postfinance,Msoer Simon Jahresbeitrag,no_match
    unexpected: B1005,2026-03-11,60.00,Postfinance,Beitrag Martina Zimmeraann,no_match
    unexpected: B1034,2026-08-26,100.00,Postfinance,Beitrag Noah Gsiler,no_match
  credits.csv: 1 of 6 expected rows found, 7 unexpected rows
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    missing:    M8109,30.00
    missing:    M8273,25.00
    unexpected: M3019,12.50
    unexpected: M4634,10.00
    unexpected: M5563,120.00
    unexpected: M5747,180.00
    unexpected: M8109,50.00
    unexpected: M8273,50.00
    unexpected: M9176,90.00
  owed.csv: 20 of 40 expected rows found, 16 unexpected rows
    missing:    M0156,20.00
    missing:    M1139,20.00
    missing:    M1140,140.00
    missing:    M1431,145.00
    missing:    M1560,70.00
    missing:    M1631,25.00
    missing:    M1640,25.00
    missing:    M2992,160.00
    unexpected: M0281,60.00
    unexpected: M1140,120.00
    unexpected: M1431,120.00
    unexpected: M1560,60.00
    unexpected: M2992,120.00
    unexpected: M3580,20.00
    unexpected: M5112,90.00
    unexpected: M5176,120.00
  open_items.csv: 31 of 56 expected rows found, 8 unexpected rows
    missing:    M0156,2026,event,2026-01-06,20.00,20.00
    missing:    M1139,2026,fee,2026-01-01,60.00,20.00
    missing:    M1140,2026,event,2026-01-06,20.00,20.00
    missing:    M1431,2026,event,2026-06-16,25.00,25.00
    missing:    M1560,2026,reminder_fee,2026-12-11,10.00,10.00
    missing:    M1631,2026,event,2026-06-16,25.00,25.00
    missing:    M1640,2026,event,2026-06-16,25.00,25.00
    missing:    M2992,2026,event,2026-01-06,20.00,20.00
    unexpected: M0281,2026,fee,2026-01-01,60.00,60.00
    unexpected: M3580,2026,fee,2026-01-01,20.00,20.00
    unexpected: M5112,2024,fee,2024-01-01,60.00,50.00
    unexpected: M5112,2026,fee,2026-10-23,40.00,40.00
    unexpected: M5626,2026,fee,2026-01-01,120.00,120.00
    unexpected: M5786,2026,fee,2026-01-01,120.00,120.00
    unexpected: M9183,2025,fee,2025-01-01,10.00,10.00
    unexpected: M9183,2026,fee,2026-01-01,80.00,80.00
  reminders.csv: 23 of 30 expected rows found, 10 unexpected rows
    missing:    M1139,2026,1,20.00,0.00
    missing:    M1140,2026,1,140.00,0.00
    missing:    M2992,2026,1,160.00,0.00
    missing:    M5176,2026,1,140.00,0.00
    missing:    M6084,2026,1,20.00,0.00
    missing:    M6336,2026,2,125.00,10.00
    missing:    M9900,2026,1,80.00,0.00
    unexpected: M0281,2026,1,60.00,0.00
    unexpected: M1140,2026,1,120.00,0.00
    unexpected: M2992,2026,1,120.00,0.00
    unexpected: M3580,2026,1,20.00,0.00
    unexpected: M5112,2026,1,90.00,0.00
    unexpected: M5176,2026,1,120.00,0.00
    unexpected: M5626,2026,1,120.00,0.00
    unexpected: M5786,2026,1,120.00,0.00
  letters/M1139.txt: missing
  letters/M1140.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M1560.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M2992.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M5176.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M5218.txt: differs
    line 12: expected '', got '  2026 reminder_fee 10.00'
  letters/M6084.txt: missing
  letters/M6336.txt: differs
    line 11: expected '  2026 event 20.00', got '  2026 reminder_fee 10.00'
  letters/M7677.txt: differs
    line 12: expected '', got '  2026 reminder_fee 20.00'
  letters/M9900.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters: unexpected files ['M0281.txt', 'M3580.txt', 'M5112.txt', 'M5626.txt', 'M5786.txt']
  journal.csv: 82 of 212 expected rows found, 105 unexpected rows
    missing:    83,2026-01-02,1020,1100,20.00,Payment B1027
    missing:    84,2026-01-06,1100,3200,20.00,Event E01 M0156
    missing:    85,2026-01-06,1100,3200,20.00,Event E01 M0508
    missing:    86,2026-01-06,1100,3200,20.00,Event E01 M1140
    missing:    87,2026-01-06,1100,3200,20.00,Event E01 M2992
    missing:    88,2026-01-06,1100,3200,20.00,Event E01 M2992
    missing:    89,2026-01-06,1100,3200,20.00,Event E01 M6336
    missing:    90,2026-01-06,1100,3200,20.00,Event E01 M7762
    unexpected: 83,2026-01-02,1020,2100,20.00,Unassigned B1027
    unexpected: 84,2026-01-06,1100,3200,200.00,Event E01
    unexpected: 85,2026-01-07,4000,1000,427.54,Receipt R011 Drinks
    unexpected: 86,2026-01-08,1020,1100,120.00,Payment B1006
    unexpected: 87,2026-01-08,1020,2100,80.00,Unassigned B1028
    unexpected: 88,2026-01-09,1020,1100,80.00,Payment B1032
    unexpected: 89,2026-01-13,1020,1100,60.00,Payment B1001
    unexpected: 90,2026-01-27,1020,2100,120.00,Unassigned B1008
  trial_balance.csv: 7 of 13 expected rows found, 6 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1020,16923.00,5550.61,11372.39
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3200,0.00,785.00,-785.00
    unexpected: 1000,4166.00,844.43,3321.57
    unexpected: 1020,16773.00,5550.61,11222.39
    unexpected: 1100,8275.00,4595.00,3680.00
    unexpected: 2000,17.50,550.00,-532.50
    unexpected: 2100,0.00,1436.00,-1436.00
    unexpected: 3200,0.00,475.00,-475.00
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {"year": 2026, "income": 0, "expenses": 6395.04, "result": -6395.04, "balances": {"1000": 3321.57, "1020": 11222.39, "1100": 3680.0, "2000": -532.5, "2100": -1436.0}}
    missing:    ('GrpHdr', 'CtrlSum', '225.00')
    missing:    ('PmtInf', 'FRST', '2027-01-15')
    missing:    ('Tx', 'FRST', 'M1431-2026', '145.00', 'MD0004', '2023-06-04', 'Lukas Sommer', 'CH6949620224578738216')
    missing:    ('Tx', 'FRST', 'M8466-2026', '80.00', 'MD0008', '2025-12-08', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('GrpHdr', 'CtrlSum', '210.00')
    unexpected: ('PmtInf', '', '2027-01-15')
  collections.csv: 0 of 2 expected rows found, 2 unexpected rows
    missing:    MD0004,M1431,FRST,145.00
    missing:    MD0008,M8466,FRST,80.00
    unexpected: MD0004,M1431,FRST,120.00
    unexpected: MD0009,M9183,RCUR,90.00
  event_participants.csv: 39 of 60 expected rows found, 0 unexpected rows
    missing:    E01,G0010,M3019,,cancelled,0.00
    missing:    E01,G0014,M4035,,cancelled,0.00
    missing:    E01,G0001,M1631,,cancelled,0.00
    missing:    E01,G0013,M7121,,cancelled,0.00
    missing:    E01,G0019,M5218,,cancelled,0.00
    missing:    E01,G0021,M6012,,cancelled,0.00
    missing:    E01,G0007,M1840,,cancelled,0.00
    missing:    E01,G0002,M1659,,cancelled,0.00
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4250.0, "open_total": 3150.0, "open_previous_years": 180.0, "event_income": 475.0, "unassigned_receipts": 1436.0}
  privacy/M2739.json: differs
  privacy/M7836.json: differs
ACCEPTANCE exact=0 of=3 mean=0.5276

```
