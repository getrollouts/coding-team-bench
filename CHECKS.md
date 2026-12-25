# Check (solo session 16)

Acceptance: 0 of 3 data sets exact, mean 0.9537

```
SET ds244: NOT OK (0.948) wrong outputs: allocations.csv, event_participants.csv, privacy
  allocations.csv: 93 of 93 expected rows found, 0 unexpected rows, order differs
  event_participants.csv: 56 of 56 expected rows found, 0 unexpected rows, order differs
  privacy/M2167.json: differs
  privacy/M7439.json: differs
SET ds255: NOT OK (0.923) wrong outputs: journal.csv, event_participants.csv, privacy
  journal.csv: 75 of 207 expected rows found, 132 unexpected rows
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
  event_participants.csv: 46 of 46 expected rows found, 0 unexpected rows, order differs
  privacy/M2399.json: differs
  privacy/M5778.json: differs
  privacy/M6062.json: differs
SET ds266: NOT OK (0.990) wrong outputs: allocations.csv, event_participants.csv
  allocations.csv: 91 of 92 expected rows found, 2 unexpected rows
    missing:    B1072,2026-03-14,M9312,R-41,2026,event,40.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
    unexpected: B1072,2026-03-14,M9312,R-41,2026,event,20.00
  event_participants.csv: 51 of 51 expected rows found, 0 unexpected rows, order differs
ACCEPTANCE exact=0 of=3 mean=0.9537

```
