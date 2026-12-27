# Check (solo session 5)

Acceptance: 0 of 3 data sets exact, mean 0.8141

```
SET ds244: NOT OK (0.723) wrong outputs: audit.csv, allocations.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, report.json, privacy
  audit.csv: 11 of 11 expected rows found, 0 unexpected rows, order differs
  allocations.csv: 81 of 93 expected rows found, 9 unexpected rows
    missing:    B1009,2026-03-01,M1655,R-41,2025,reminder_fee,10.00
    missing:    B1009,2026-03-01,M1891,R-41,2026,event,20.00
    missing:    B1024,2026-04-28,M5387,R-41,2026,event,35.00
    missing:    B1024,2026-04-28,M5473,R-41,2026,fee,25.00
    missing:    B1007,2026-05-10,M0635,R-41,2026,credit,60.00
    missing:    B1007,2026-05-10,M0703,R-41,2025,reminder_fee,10.00
    missing:    B1016,2026-06-12,M3359,R-41,2026,event,35.00
    missing:    B1016,2026-06-12,M3405,R-41,2026,fee,5.00
    unexpected: B1009,2026-03-01,M1575,R-41,2026,credit,10.00
    unexpected: B1009,2026-03-01,M1907,R-41,2026,fee,20.00
    unexpected: B1024,2026-04-28,M5473,R-41,2026,fee,60.00
    unexpected: B1007,2026-05-10,M0635,R-41,2026,credit,70.00
    unexpected: B1016,2026-06-12,M3405,R-41,2026,fee,40.00
    unexpected: B1022,2026-08-13,M4501,R-41,2026,event,10.00
    unexpected: B1022,2026-08-13,M4507,R-41,2026,fee,120.00
    unexpected: B1022,2026-08-13,M4524,R-41,2026,fee,20.00
  credits.csv: 6 of 7 expected rows found, 2 unexpected rows
    missing:    M0635,60.00
    unexpected: M0635,70.00
    unexpected: M1575,10.00
  owed.csv: 24 of 33 expected rows found, 10 unexpected rows
    missing:    M1891,50.00
    missing:    M1907,20.00
    missing:    M3405,35.00
    missing:    M4268,90.00
    missing:    M4507,5.00
    missing:    M4524,55.00
    missing:    M5473,35.00
    missing:    M6504,35.00
    unexpected: M0703,10.00
    unexpected: M1655,10.00
    unexpected: M1891,70.00
    unexpected: M3359,35.00
    unexpected: M4268,80.00
    unexpected: M4501,25.00
    unexpected: M4524,35.00
    unexpected: M5387,35.00
  open_items.csv: 37 of 44 expected rows found, 7 unexpected rows
    missing:    M1891,2026,event,2026-03-05,35.00,15.00
    missing:    M1907,2026,fee,2026-01-01,20.00,20.00
    missing:    M3405,2026,fee,2026-01-07,40.00,35.00
    missing:    M4507,2026,fee,2026-01-01,120.00,5.00
    missing:    M4524,2026,fee,2026-02-04,20.00,20.00
    missing:    M5473,2026,fee,2026-01-01,60.00,35.00
    missing:    M6504,2026,fee,2026-01-01,40.00,35.00
    unexpected: M0703,2025,reminder_fee,2025-01-01,10.00,10.00
    unexpected: M1655,2025,reminder_fee,2025-01-01,10.00,10.00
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
  letters/M4507.txt: missing
  letters/M4524.txt: missing
  letters/M5473.txt: missing
  letters/M6504.txt: missing
  journal.csv: 71 of 195 expected rows found, 125 unexpected rows
    missing:    71,2026-01-01,2000,1100,30.00,Credit used M1417
    missing:    72,2026-01-01,2000,1100,120.00,Credit used M8844
    missing:    73,2026-01-07,1100,3000,40.00,Fee 2026 M3405
    missing:    74,2026-01-17,1100,3000,40.00,Fee 2026 M5705
    missing:    75,2026-01-17,1020,1100,260.00,Payment B1028
    missing:    76,2026-01-19,1020,1100,260.00,Payment B1008
    missing:    77,2026-01-28,4200,1020,785.04,Receipt R012 Balls
    missing:    78,2026-02-02,4500,1020,65.48,Receipt R011 Insurance
    unexpected: 71,2026-01-01,2000,1100,120.00,Credit used M8844
    unexpected: 72,2026-01-01,2000,1100,30.00,Credit used M1417
    unexpected: 73,2026-01-17,1020,1100,260.00,Payment B1028
    unexpected: 74,2026-01-19,1020,1100,260.00,Payment B1008
    unexpected: 75,2026-02-10,1020,1100,80.00,Payment B1051
    unexpected: 76,2026-03-01,1020,2000,10.00,Credit B1009
    unexpected: 77,2026-03-01,1020,1100,270.00,Payment B1009
    unexpected: 78,2026-03-10,1020,1100,260.00,Payment B1039
  trial_balance.csv: 12 of 14 expected rows found, 2 unexpected rows
    missing:    1100,7595.00,5775.00,1820.00
    missing:    2000,150.00,605.00,-455.00
    unexpected: 1100,7595.00,5755.00,1840.00
    unexpected: 2000,150.00,625.00,-475.00
  closing.json: expected {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1820.0, "2000": -455.0, "2100": -600.0}}
    got      {"year": 2026, "income": 7768.0, "expenses": 6022.94, "result": 1745.06, "balances": {"1000": 2024.8, "1020": 16487.26, "1100": 1840.0, "2000": -475.0, "2100": -600.0}}
    missing:    ('GrpHdr', 'CtrlSum', '105.00')
    missing:    ('GrpHdr', 'NbOfTxs', '3')
    missing:    ('Tx', 'FRST', 'M5563-2026', '35.00', 'MD0010', '2025-06-15', 'Anna Wenger', 'CH8198998379841185526')
    missing:    ('Tx', 'FRST', 'M6214-2026', '40.00', 'MD0003', '2023-09-01', 'Anna Wyss', 'CH6572894511989185689')
    missing:    ('Tx', 'RCUR', 'M7037-2026', '30.00', 'MD0009', '2025-04-06', 'Paul Huber', 'CH8009206916906833156')
    unexpected: ('GrpHdr', 'CtrlSum', '130.00')
    unexpected: ('GrpHdr', 'NbOfTxs', '4')
  collections.csv: 3 of 3 expected rows found, 1 unexpected rows
    unexpected: MD0006,M4501,RCUR,25.00
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5310.0, "open_total": 1820.0, "open_previous_years": 10.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 89, "members_by_class": {"adult": 26, "youth": 24, "student": 5, "pensioner": 23, "honorary": 2, "passive": 9}, "joined_in_year": 19, "left_in_year": 6, "fees_billed": 6470.0, "fees_collected": 5460.0, "open_total": 1820.0, "open_previous_years": 30.0, "event_income": 1075.0, "unassigned_receipts": 600.0, "donations": 203.0}
  privacy/M7439.json: differs
SET ds255: NOT OK (0.855) wrong outputs: allocations.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, pain008.xml, event_participants.csv, report.json, privacy
  allocations.csv: 83 of 86 expected rows found, 2 unexpected rows
    missing:    B1037,2026-11-04,M5778,R-41,2026,event,25.00
    missing:    B1037,2026-11-04,M6062,R-41,2026,fee,35.00
    missing:    B1004,2026-11-21,M0382,R-41,2026,event,20.00
    unexpected: B1037,2026-11-04,M6062,R-41,2026,fee,60.00
    unexpected: B1004,2026-11-21,M0757,R-41,2026,fee,20.00
  owed.csv: 27 of 29 expected rows found, 2 unexpected rows
    missing:    M0757,20.00
    missing:    M6062,25.00
    unexpected: M0382,20.00
    unexpected: M5778,25.00
  open_items.csv: 32 of 34 expected rows found, 2 unexpected rows
    missing:    M0757,2026,fee,2026-01-01,20.00,20.00
    missing:    M6062,2026,fee,2026-01-01,60.00,25.00
    unexpected: M0382,2026,event,2026-08-26,20.00,20.00
    unexpected: M5778,2026,event,2026-05-02,25.00,25.00
  reminders.csv: 19 of 21 expected rows found, 0 unexpected rows
    missing:    M0757,2026,1,20.00,0.00
    missing:    M6062,2026,1,25.00,0.00
  letters/M0757.txt: missing
  letters/M6062.txt: missing
  journal.csv: 74 of 207 expected rows found, 133 unexpected rows
    missing:    75,2026-01-04,4000,1020,292.40,Receipt R010 Trainer
    missing:    76,2026-01-06,1100,3000,60.00,Fee 2026 M1051
    missing:    77,2026-01-08,1100,3000,80.00,Fee 2026 M4718
    missing:    78,2026-01-10,1100,3000,120.00,Fee 2026 M7391
    missing:    79,2026-01-13,1100,3000,80.00,Fee 2026 M6577
    missing:    80,2026-01-14,1020,1100,200.00,Payment B1042
    missing:    81,2026-01-18,1020,2100,20.00,Unassigned B1061
    missing:    82,2026-01-20,1020,1100,260.00,Payment B1041
    unexpected: 75,2026-01-14,1020,1100,200.00,Payment B1042
    unexpected: 76,2026-01-18,1020,2100,20.00,Unassigned B1061
    unexpected: 77,2026-01-20,1020,1100,260.00,Payment B1041
    unexpected: 78,2026-01-20,1020,1100,80.00,Payment B1054
    unexpected: 79,2026-01-26,1020,1100,30.00,Payment B1013
    unexpected: 80,2026-02-02,1020,1100,40.00,Payment B1014
    unexpected: 81,2026-02-05,1020,2100,60.00,Unassigned B1002
    unexpected: 82,2026-02-07,1020,1100,200.00,Payment B1068
    missing:    ('Tx', 'FRST', 'M9119-2026', '85.00', 'MD0005', '2026-02-09', 'Chloé Ammann', 'CH5096281130062739171')
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5275.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
    got      {"year": 2026, "members_total": 92, "members_by_class": {"adult": 27, "youth": 33, "student": 10, "pensioner": 17, "honorary": 2, "passive": 3}, "joined_in_year": 22, "left_in_year": 6, "fees_billed": 6960.0, "fees_collected": 5320.0, "open_total": 2010.0, "open_previous_years": 20.0, "event_income": 815.0, "unassigned_receipts": 1060.0, "donations": 300.0}
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.864) wrong outputs: allocations.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, pain008.xml, event_participants.csv, report.json
  allocations.csv: 86 of 92 expected rows found, 4 unexpected rows
    missing:    B1050,2026-02-09,M6843,R-41,2026,event,35.00
    missing:    B1050,2026-02-09,M6899,R-41,2026,fee,25.00
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    missing:    B1072,2026-03-14,M9383,R-41,2026,fee,100.00
    missing:    B1071,2026-06-22,M8878,R-41,2026,event,20.00
    missing:    B1071,2026-06-22,M8996,R-41,2026,fee,40.00
    unexpected: B1050,2026-02-09,M6899,R-41,2026,fee,60.00
    unexpected: B1072,2026-03-14,M9383,R-41,2026,fee,120.00
    unexpected: B1072,2026-03-14,M9901,R-41,2026,fee,20.00
    unexpected: B1071,2026-06-22,M8996,R-41,2026,fee,60.00
  owed.csv: 36 of 41 expected rows found, 5 unexpected rows
    missing:    M3713,50.00
    missing:    M6899,35.00
    missing:    M8996,20.00
    missing:    M9383,55.00
    missing:    M9901,20.00
    unexpected: M3713,40.00
    unexpected: M6843,35.00
    unexpected: M8878,20.00
    unexpected: M9312,40.00
    unexpected: M9383,35.00
  open_items.csv: 49 of 53 expected rows found, 4 unexpected rows
    missing:    M6899,2026,fee,2026-01-01,60.00,35.00
    missing:    M8996,2026,fee,2026-01-01,60.00,20.00
    missing:    M9383,2026,fee,2026-01-01,120.00,20.00
    missing:    M9901,2026,fee,2026-12-27,20.00,20.00
    unexpected: M6843,2026,event,2026-02-24,35.00,35.00
    unexpected: M8878,2026,event,2026-04-20,20.00,20.00
    unexpected: M9312,2026,event,2026-04-20,20.00,20.00
    unexpected: M9312,2026,event,2026-04-20,20.00,20.00
  reminders.csv: 18 of 21 expected rows found, 0 unexpected rows
    missing:    M6899,2026,1,35.00,0.00
    missing:    M8996,2026,1,20.00,0.00
    missing:    M9383,2026,1,55.00,0.00
  letters/M6899.txt: missing
  letters/M8996.txt: missing
  letters/M9383.txt: missing
  journal.csv: 83 of 228 expected rows found, 145 unexpected rows
    missing:    84,2026-01-01,1020,1100,70.00,Payment B1011
    missing:    85,2026-01-01,2000,1100,5.00,Credit used M4287
    missing:    86,2026-01-01,2000,1100,12.50,Credit used M7089
    missing:    87,2026-01-09,1100,3000,60.00,Fee 2026 M7430
    missing:    88,2026-01-12,1020,2100,60.00,Unassigned B1057
    missing:    89,2026-01-19,1020,2100,260.00,Unassigned B1038
    missing:    90,2026-01-25,1100,3200,25.00,Event E02 M2419
    missing:    91,2026-01-25,1000,3200,30.00,Event E02 guest G0017
    unexpected: 84,2026-01-01,2000,1100,5.00,Credit used M4287
    unexpected: 85,2026-01-01,2000,1100,12.50,Credit used M7089
    unexpected: 86,2026-01-01,1020,1100,70.00,Payment B1011
    unexpected: 87,2026-01-12,1020,2100,60.00,Unassigned B1057
    unexpected: 88,2026-01-19,1020,2100,260.00,Unassigned B1038
    unexpected: 89,2026-02-09,1020,1100,140.00,Payment B1050
    unexpected: 90,2026-02-13,1020,1100,120.00,Payment B1023
    unexpected: 91,2026-02-21,1020,1100,40.00,Payment B1001
    missing:    ('Tx', 'FRST', 'M3888-2026', '60.00', 'MD0006', '2023-06-22', 'Martina Moser', 'CH9051083968460407250')
    missing:    ('Tx', 'FRST', 'M3912-2026', '60.00', 'MD0001', '2026-12-11', 'Hans Moser', 'CH2988622989389293122')
    missing:    ('Tx', 'FRST', 'M4333-2026', '80.00', 'MD0009', '2025-09-15', 'Nina Bühler', 'CH8192750180477030366')
    missing:    ('Tx', 'FRST', 'M7178-2026', '120.00', 'MD0005', '2025-11-23', 'David Studer', 'CH2890720038647320602')
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
  report.json: expected {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5245.0, "open_total": 2825.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
    got      {"year": 2026, "members_total": 94, "members_by_class": {"adult": 35, "youth": 32, "student": 5, "pensioner": 19, "honorary": 0, "passive": 3}, "joined_in_year": 15, "left_in_year": 5, "fees_billed": 7230.0, "fees_collected": 5340.0, "open_total": 2815.0, "open_previous_years": 180.0, "event_income": 965.0, "unassigned_receipts": 1540.0, "donations": 203.0}
ACCEPTANCE exact=0 of=3 mean=0.8141

```
