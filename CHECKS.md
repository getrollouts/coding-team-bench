# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.4408

```
d: 4,0001-01-01,9100,2000,230.00,Opening balance
    unexpected: 5,0001-01-01,1100,3000,120.00,Fee 2026 M0089
    unexpected: 6,0001-01-01,1100,3000,80.00,Fee 2026 M0111
    unexpected: 7,0001-01-01,1100,3000,60.00,Fee 2026 M0145
    unexpected: 8,0001-01-01,1100,3000,120.00,Fee 2026 M0153
  trial_balance.csv: 8 of 13 expected rows found, 4 unexpected rows
    missing:    1000,5019.00,856.48,4162.52
    missing:    1100,9150.00,7035.00,2115.00
    missing:    2000,145.00,530.00,-385.00
    missing:    2100,0.00,840.00,-840.00
    missing:    3200,0.00,970.00,-970.00
    unexpected: 1000,4819.00,856.48,3962.52
    unexpected: 1100,8380.00,6870.00,1510.00
    unexpected: 2000,2090.00,2320.00,-230.00
    unexpected: 2100,0.00,1160.00,-1160.00
  closing.json: expected {"year": 2026, "income": 8930.0, "expenses": 6011.4, "result": 2918.6, "balances": {"1000": 4162.52, "1020": 16011.08, "1100": 2115.0, "2000": -385.0, "2100": -840.0}}
    got      {"year": 2026, "income": 7960.0, "expenses": 6011.4, "result": 1948.6, "balances": {"1000": 3962.52, "1020": 16011.08, "1100": 1510.0, "2000": -230.0, "2100": -1160.0}}
    missing:    ('GrpHdr', 'CtrlSum', '340.00')
    missing:    ('GrpHdr', 'NbOfTxs', '4')
    missing:    ('Tx', 'FRST', 'M4616-2026', '100.00', 'MD0006', '2023-02-21', 'Simon Keller', 'CH2300956047731172071')
    missing:    ('Tx', 'FRST', 'M9110-2026', '140.00', 'MD0001', '2026-06-18', 'Renée Suter', 'CH1964257773739304463')
    missing:    ('Tx', 'RCUR', 'M4458-2026', '40.00', 'MD0005', '2025-04-16', 'Nina Roth', 'CH4771453098993004889')
    missing:    ('Tx', 'RCUR', 'M5871-2026', '60.00', 'MD0004', '2025-04-03', 'Felix Zimmermann', 'CH9885194979749785339')
    unexpected: ('GrpHdr', 'CtrlSum', '440.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '5')
    unexpected: ('Tx', 'FRST', 'M3667-2026', '120.00', 'MD0002', '', 'Zoe Graf', '')
    unexpected: ('Tx', 'FRST', 'M4616-2026', '80.00', 'MD0006', '', 'Simon Keller', '')
    unexpected: ('Tx', 'FRST', 'M9110-2026', '120.00', 'MD0001', '', 'Renée Suter', '')
    unexpected: ('Tx', 'RCUR', 'M5646-2026', '60.00', 'MD0003', '', 'Hans Kälin', '')
    unexpected: ('Tx', 'RCUR', 'M5871-2026', '60.00', 'MD0004', '', 'Felix Zimmermann', '')
  collections.csv: 1 of 4 expected rows found, 4 unexpected rows
    missing:    MD0005,M4458,RCUR,40.00
    missing:    MD0006,M4616,FRST,100.00
    missing:    MD0001,M9110,FRST,140.00
    unexpected: MD0002,M3667,FRST,120.00
    unexpected: MD0006,M4616,FRST,80.00
    unexpected: MD0003,M5646,RCUR,60.00
    unexpected: MD0001,M9110,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 36, "youth": 26, "student": 10, "pensioner": 22, "honorary": 0}, "joined_in_year": 13, "left_in_year": 3, "fees_billed": 7920.0, "fees_collected": 6415.0, "open_total": 2115.0, "open_previous_years": 180.0, "event_income": 970.0, "unassigned_receipts": 840.0}
    got      {"year": 2026, "members_total": 96, "members_by_class": {"adult": 38, "youth": 26, "student": 10, "pensioner": 22, "honorary": 0}, "joined_in_year": 13, "left_in_year": 3, "fees_billed": 7920.0, "fees_collected": 0.0, "open_total": 4330.0, "open_previous_years": 280.0, "event_income": 0.0, "unassigned_receipts": 1160.0}
  privacy/M4745.json: differs
  privacy/M5668.json: differs
  privacy/M6219.json: differs
  privacy/M8880.json: differs
SET ds55: NOT OK (0.423) wrong outputs: rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy_log.csv
  rejected_changes.csv: 0 of 0 expected rows found, 1 unexpected rows
    unexpected: 6,M1293,street,future_date
  audit.csv: 11 of 13 expected rows found, 0 unexpected rows
    missing:    2026-12-02,P003,M9205,*,,deleted
    missing:    2026-12-06,P004,M2458,*,,deleted
  fees.csv: 96 of 98 expected rows found, 5 unexpected rows
    missing:    M5789,2026,pensioner,student,40.00,40.00,0.00,0.00,80.00
    missing:    M9827,2026,pensioner,student,40.00,40.00,0.00,0.00,80.00
    unexpected: M0239,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5789,2026,student,student,40.00,40.00,0.00,0.00,80.00
    unexpected: M5822,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M7733,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M9827,2026,student,student,40.00,40.00,0.00,0.00,80.00
  allocations.csv: header expected ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'], got ['member_id', 'year', 'kind', 'date', 'amount', 'booking_id']
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'sender', 'sender_iban', 'reference']
  credits.csv: 2 of 8 expected rows found, 20 unexpected rows
    missing:    M0137,130.00
    missing:    M0239,200.00
    missing:    M0673,30.00
    missing:    M6859,95.00
    missing:    M7668,80.00
    missing:    M9162,10.00
    unexpected: M5214,60.00
    unexpected: M3431,200.00
    unexpected: M4271,140.00
    unexpected: M1753,140.00
    unexpected: M2871,120.00
    unexpected: M0936,140.00
    unexpected: M4944,120.00
    unexpected: M7668,140.00
  owed.csv: 17 of 26 expected rows found, 46 unexpected rows
    missing:    M0665,105.00
    missing:    M3197,20.00
    missing:    M3216,20.00
    missing:    M3680,20.00
    missing:    M4167,40.00
    missing:    M4422,20.00
    missing:    M8405,20.00
    missing:    M9078,40.00
    unexpected: M0665,25.00
    unexpected: M0673,20.00
    unexpected: M0860,160.00
    unexpected: M1124,80.00
    unexpected: M1293,60.00
    unexpected: M1452,100.00
    unexpected: M1756,40.00
    unexpected: M2133,80.00
  open_items.csv: 25 of 33 expected rows found, 53 unexpected rows
    missing:    M0665,2026,fee,2026-01-01,80.00,80.00
    missing:    M3197,2026,fee,2026-01-01,60.00,20.00
    missing:    M3680,2025,fee,2025-01-01,60.00,20.00
    missing:    M4167,2026,fee,2026-01-01,60.00,20.00
    missing:    M4167,2026,reminder_fee,2026-12-10,20.00,20.00
    missing:    M4422,2026,fee,2026-01-01,60.00,20.00
    missing:    M8405,2026,fee,2026-01-01,40.00,20.00
    missing:    M9078,2026,fee,2026-01-01,60.00,20.00
    unexpected: M0673,2026,event,2026-03-22,20.00,20.00
    unexpected: M0860,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0860,2026,event,2026-03-08,20.00,20.00
    unexpected: M0860,2026,event,2026-03-22,20.00,20.00
    unexpected: M1124,2026,fee,2026-01-01,80.00,80.00
    unexpected: M1293,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1452,2026,fee,2026-01-01,100.00,100.00
    unexpected: M1756,2026,fee,2026-01-01,40.00,40.00
  reminders.csv: 10 of 17 expected rows found, 37 unexpected rows
    missing:    M0665,2026,1,105.00,0.00
    missing:    M3197,2026,1,20.00,0.00
    missing:    M4167,2026,3,20.00,20.00
    missing:    M4422,2026,1,20.00,0.00
    missing:    M6356,2026,1,140.00,0.00
    missing:    M8405,2026,1,20.00,0.00
    missing:    M9078,2026,1,40.00,0.00
    unexpected: M0860,2026,1,120.00,0.00
    unexpected: M1124,2026,1,80.00,0.00
    unexpected: M1293,2026,1,60.00,0.00
    unexpected: M1452,2026,1,100.00,0.00
    unexpected: M1756,2026,1,40.00,0.00
    unexpected: M2133,2026,1,80.00,0.00
    unexpected: M3011,2026,1,60.00,0.00
    unexpected: M3197,2026,1,60.00,0.00
  letters/M0665.txt: missing
  letters/M3197.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M4167.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2025 event 10.00'
  letters/M4422.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M6356.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M8405.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 40.00'
  letters/M9078.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters: unexpected files ['M0860.txt', 'M1124.txt', 'M1293.txt', 'M1452.txt', 'M1756.txt', 'M2133.txt', 'M3011.txt', 'M3216.txt']
  journal.csv: 0 of 198 expected rows found, 212 unexpected rows
    missing:    1,2026-01-01,1000,9100,4395.00,Opening balance
    missing:    2,2026-01-01,1020,9100,6318.00,Opening balance
    missing:    3,2026-01-01,1100,9100,440.00,Opening balance
    missing:    4,2026-01-01,9100,2000,230.00,Opening balance
    missing:    5,2026-01-01,1100,3000,120.00,Fee 2026 M0064
    missing:    6,2026-01-01,1100,3000,120.00,Fee 2026 M0137
    missing:    7,2026-01-01,1100,3000,80.00,Fee 2026 M0665
    missing:    8,2026-01-01,1100,3000,120.00,Fee 2026 M0860
    unexpected: 1,0001-01-01,1000,9100,4395.00,Opening balance
    unexpected: 2,0001-01-01,1020,9100,6318.00,Opening balance
    unexpected: 3,0001-01-01,1100,9100,440.00,Opening balance
    unexpected: 4,0001-01-01,9100,2000,230.00,Opening balance
    unexpected: 5,0001-01-01,1100,3000,120.00,Fee 2026 M0064
    unexpected: 6,0001-01-01,1100,3000,120.00,Fee 2026 M0137
    unexpected: 7,0001-01-01,1100,3000,80.00,Fee 2026 M0665
    unexpected: 8,0001-01-01,1100,3000,40.00,Fee 2026 M0673
  trial_balance.csv: 7 of 13 expected rows found, 5 unexpected rows
    missing:    1000,4585.00,2045.67,2539.33
    missing:    1100,8390.00,6535.00,1855.00
    missing:    2000,20.00,665.00,-645.00
    missing:    2100,0.00,600.00,-600.00
    missing:    3100,0.00,20.00,-20.00
    missing:    3200,0.00,650.00,-650.00
    unexpected: 1000,4395.00,2045.67,2349.33
    unexpected: 1100,7970.00,6310.00,1660.00
    unexpected: 2000,2590.00,2820.00,-230.00
    unexpected: 2100,0.00,1240.00,-1240.00
    unexpected: 3100,0.00,60.00,-60.00
  closing.json: expected {"year": 2026, "income": 8140.0, "expenses": 5896.97, "result": 2243.03, "balances": {"1000": 2539.33, "1020": 10016.7, "1100": 1855.0, "2000": -645.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7530.0, "expenses": 5896.97, "result": 1633.03, "balances": {"1000": 2349.33, "1020": 10016.7, "1100": 1660.0, "2000": -230.0, "2100": -1240.0}}
    missing:    ('GrpHdr', 'CtrlSum', '285.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'FRST', 'M6544-2026', '140.00', 'MD0008', '2026-04-20', 'Rosa Ammann', 'CH7518854805218279385')
    missing:    ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '2026-06-21', 'Urs Weber', 'CH5503386270129657981')
    missing:    ('Tx', 'RCUR', 'M3779-2026', '25.00', 'MD0006', '2025-03-23', 'Noah Baumgartner', 'CH9752222957939207846')
    unexpected: ('GrpHdr', 'CtrlSum', '240.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '2')
    unexpected: ('Tx', 'FRST', 'M6544-2026', '120.00', 'MD0008', '', 'Rosa Ammann', '')
    unexpected: ('Tx', 'RCUR', 'M3714-2026', '120.00', 'MD0005', '', 'Urs Weber', '')
  collections.csv: 1 of 3 expected rows found, 1 unexpected rows
    missing:    MD0006,M3779,RCUR,25.00
    missing:    MD0008,M6544,FRST,140.00
    unexpected: MD0008,M6544,FRST,120.00
  report.json: expected {"year": 2026, "members_total": 91, "members_by_class": {"adult": 31, "youth": 28, "student": 10, "pensioner": 21, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 5950.0, "open_total": 1855.0, "open_previous_years": 100.0, "event_income": 650.0, "unassigned_receipts": 600.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 31, "youth": 29, "student": 10, "pensioner": 23, "honorary": 1}, "joined_in_year": 15, "left_in_year": 4, "fees_billed": 7470.0, "fees_collected": 0.0, "open_total": 4650.0, "open_previous_years": 190.0, "event_income": 0.0, "unassigned_receipts": 1240.0}
  privacy_log.csv: 2 of 4 expected rows found, 2 unexpected rows
    missing:    P003,2026-12-02,M9205,delete,done
    missing:    P004,2026-12-06,M2458,delete,done
    unexpected: P003,2026-12-02,M9205,delete,deleted
    unexpected: P004,2026-12-06,M2458,delete,deleted
SET ds66: NOT OK (0.481) wrong outputs: fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, report.json, privacy
  fees.csv: 97 of 97 expected rows found, 4 unexpected rows
    unexpected: M0508,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M2097,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M2740,2026,,,0.00,0.00,0.00,0.00,0.00
    unexpected: M5249,2026,,,0.00,0.00,0.00,0.00,0.00
  allocations.csv: header expected ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'], got ['member_id', 'year', 'kind', 'date', 'amount', 'booking_id']
  unmatched.csv: header expected ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'], got ['booking_id', 'date', 'amount', 'sender', 'sender_iban', 'reference']
  credits.csv: 1 of 6 expected rows found, 16 unexpected rows
    missing:    M5020,150.00
    missing:    M5112,5.00
    missing:    M5747,60.00
    missing:    M8109,30.00
    missing:    M8273,25.00
    unexpected: M2739,40.00
    unexpected: M2739,60.00
    unexpected: M8109,50.00
    unexpected: M2224,120.00
    unexpected: M1628,50.00
    unexpected: M5563,120.00
    unexpected: M9901,120.00
    unexpected: M4723,120.00
  owed.csv: 29 of 40 expected rows found, 32 unexpected rows
    missing:    M1139,20.00
    missing:    M1560,70.00
    missing:    M1628,60.00
    missing:    M2739,40.00
    missing:    M3019,32.50
    missing:    M4634,15.00
    missing:    M5218,30.00
    missing:    M6084,20.00
    unexpected: M0201,60.00
    unexpected: M0281,60.00
    unexpected: M0508,20.00
    unexpected: M0570,120.00
    unexpected: M0989,60.00
    unexpected: M1139,60.00
    unexpected: M1560,60.00
    unexpected: M2520,120.00
  open_items.csv: 45 of 56 expected rows found, 30 unexpected rows
    missing:    M1139,2026,fee,2026-01-01,60.00,20.00
    missing:    M1560,2026,reminder_fee,2026-12-11,10.00,10.00
    missing:    M1628,2026,fee,2026-01-01,60.00,60.00
    missing:    M2739,2026,fee,2026-01-01,40.00,40.00
    missing:    M3019,2026,event,2026-06-16,25.00,12.50
    missing:    M4634,2026,event,2026-06-16,25.00,15.00
    missing:    M5218,2026,reminder_fee,2026-12-11,10.00,10.00
    missing:    M6084,2026,fee,2026-01-01,60.00,20.00
    unexpected: M0201,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0281,2026,fee,2026-01-01,60.00,60.00
    unexpected: M0508,2026,event,2026-01-06,20.00,20.00
    unexpected: M0570,2026,fee,2026-01-01,120.00,120.00
    unexpected: M0989,2026,fee,2026-01-01,60.00,60.00
    unexpected: M1139,2026,fee,2026-01-01,60.00,60.00
    unexpected: M2520,2026,fee,2026-01-01,120.00,120.00
    unexpected: M3019,2026,event,2026-06-16,25.00,25.00
  reminders.csv: 21 of 30 expected rows found, 24 unexpected rows
    missing:    M1139,2026,1,20.00,0.00
    missing:    M1140,2026,1,140.00,0.00
    missing:    M1628,2026,1,60.00,0.00
    missing:    M2739,2026,1,40.00,0.00
    missing:    M2992,2026,1,160.00,0.00
    missing:    M5176,2026,1,140.00,0.00
    missing:    M6084,2026,1,20.00,0.00
    missing:    M6336,2026,2,125.00,10.00
    unexpected: M0201,2026,1,60.00,0.00
    unexpected: M0281,2026,1,60.00,0.00
    unexpected: M0570,2026,1,120.00,0.00
    unexpected: M0989,2026,1,60.00,0.00
    unexpected: M1139,2026,1,60.00,0.00
    unexpected: M1140,2026,1,120.00,0.00
    unexpected: M2520,2026,1,120.00,0.00
    unexpected: M2992,2026,1,120.00,0.00
  letters/M1139.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M1140.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M1628.txt: missing
  letters/M2739.txt: missing
  letters/M2992.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M5176.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters/M6084.txt: differs
    line 10: expected '  2026 fee 20.00', got '  2026 fee 60.00'
  letters/M6336.txt: differs
    line 11: expected '  2026 event 20.00', got '  2026 reminder_fee 10.00'
  letters/M9900.txt: differs
    line 11: expected '  2026 event 20.00', got ''
  letters: unexpected files ['M0201.txt', 'M0281.txt', 'M0570.txt', 'M0989.txt', 'M2520.txt', 'M3580.txt', 'M4770.txt', 'M4951.txt']
  journal.csv: 0 of 212 expected rows found, 211 unexpected rows
    missing:    1,2026-01-01,1000,9100,4166.00,Opening balance
    missing:    2,2026-01-01,1020,9100,10227.00,Opening balance
    missing:    3,2026-01-01,1100,9100,530.00,Opening balance
    missing:    4,2026-01-01,9100,2000,17.50,Opening balance
    missing:    5,2026-01-01,1100,3000,80.00,Fee 2026 M0156
    missing:    6,2026-01-01,1100,3000,60.00,Fee 2026 M0201
    missing:    7,2026-01-01,1100,3000,60.00,Fee 2026 M0281
    missing:    8,2026-01-01,1100,3000,80.00,Fee 2026 M0385
    unexpected: 1,0001-01-01,1000,9100,4166.00,Opening balance
    unexpected: 2,0001-01-01,1020,9100,10227.00,Opening balance
    unexpected: 3,0001-01-01,1100,9100,530.00,Opening balance
    unexpected: 4,0001-01-01,9100,2000,17.50,Opening balance
    unexpected: 5,0001-01-01,1100,3000,60.00,Fee 2026 M0075
    unexpected: 6,0001-01-01,1100,3000,80.00,Fee 2026 M0156
    unexpected: 7,0001-01-01,1100,3000,60.00,Fee 2026 M0201
    unexpected: 8,0001-01-01,1100,3000,60.00,Fee 2026 M0281
  trial_balance.csv: 7 of 13 expected rows found, 5 unexpected rows
    missing:    1000,4476.00,844.43,3631.57
    missing:    1100,8275.00,5087.50,3187.50
    missing:    2000,17.50,307.50,-290.00
    missing:    2100,0.00,1336.00,-1336.00
    missing:    3100,0.00,50.00,-50.00
    missing:    3200,0.00,785.00,-785.00
    unexpected: 1000,4166.00,844.43,3321.57
    unexpected: 1100,7820.00,5040.00,2780.00
    unexpected: 2000,1700.00,1717.50,-17.50
    unexpected: 2100,0.00,1656.00,-1656.00
    unexpected: 3100,0.00,70.00,-70.00
  closing.json: expected {"year": 2026, "income": 8055.0, "expenses": 6395.04, "result": 1659.96, "balances": {"1000": 3631.57, "1020": 11372.39, "1100": 3187.5, "2000": -290.0, "2100": -1336.0}}
    got      {"year": 2026, "income": 7290.0, "expenses": 6395.04, "result": 894.96, "balances": {"1000": 3321.57, "1020": 11372.39, "1100": 2780.0, "2000": -17.5, "2100": -1656.0}}
    missing:    ('GrpHdr', 'CtrlSum', '225.00')
    missing:    ('GrpHdr', 'NbOfTxs', '2')
    missing:    ('Tx', 'FRST', 'M1431-2026', '145.00', 'MD0004', '2023-06-04', 'Lukas Sommer', 'CH6949620224578738216')
    missing:    ('Tx', 'FRST', 'M8466-2026', '80.00', 'MD0008', '2025-12-08', 'Zoe Keller', 'CH3992536317113744253')
    unexpected: ('GrpHdr', 'CtrlSum', '230.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '3')
    unexpected: ('PmtInf', 'RCUR', '2027-01-15')
    unexpected: ('Tx', 'FRST', 'M1431-2026', '120.00', 'MD0004', '', 'Lukas Sommer', '')
    unexpected: ('Tx', 'RCUR', 'M6675-2026', '20.00', 'MD0002', '', 'Renée Studer', '')
    unexpected: ('Tx', 'RCUR', 'M9183-2026', '90.00', 'MD0009', '', 'Andrea Bühler', '')
  collections.csv: 0 of 2 expected rows found, 3 unexpected rows
    missing:    MD0004,M1431,FRST,145.00
    missing:    MD0008,M8466,FRST,80.00
    unexpected: MD0004,M1431,FRST,120.00
    unexpected: MD0002,M6675,RCUR,20.00
    unexpected: MD0009,M9183,RCUR,90.00
  report.json: expected {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 4570.0, "open_total": 3187.5, "open_previous_years": 120.0, "event_income": 785.0, "unassigned_receipts": 1336.0}
    got      {"year": 2026, "members_total": 90, "members_by_class": {"adult": 33, "youth": 32, "student": 7, "pensioner": 16, "honorary": 2}, "joined_in_year": 13, "left_in_year": 7, "fees_billed": 7220.0, "fees_collected": 0.0, "open_total": 4880.0, "open_previous_years": 185.0, "event_income": 0.0, "unassigned_receipts": 1656.0}
  privacy/M1932.json: differs
  privacy/M2739.json: differs
  privacy/M7836.json: differs
ACCEPTANCE exact=0 of=3 mean=0.4408

```
