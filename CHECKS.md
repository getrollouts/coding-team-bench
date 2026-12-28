# Check (solo session 1)

Acceptance: 1 of 3 data sets exact, mean 0.9691

```
SET ds77: OK (1.000)
SET ds88: NOT OK (0.955) wrong outputs: members_current.csv, fees.csv
  members_current.csv: 100 of 101 expected rows found, 0 unexpected rows
    missing:    M7020,Hans,Gisler,2013-01-05,Rebenweg 93,5000,Aarau,,CH8024872783485277658,F017,regular,2026-12-13,
  fees.csv: 97 of 99 expected rows found, 1 unexpected rows
    missing:    M7020,2026,,youth,0.00,30.00,0.00,0.00,30.00
    missing:    M7037,2026,youth,youth,30.00,30.00,0.00,50.00,10.00
    unexpected: M7037,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
SET ds99: NOT OK (0.953) wrong outputs: members_current.csv, fees.csv
  members_current.csv: 100 of 101 expected rows found, 0 unexpected rows
    missing:    M8498,Rosa,Studer,1973-11-01,Dorfstrasse 9,4310,Rheinfelden,rosa.studer98@example.ch,CH1494202897927373409,F019,pensioner,2026-12-25,
  fees.csv: 93 of 96 expected rows found, 2 unexpected rows
    missing:    M8498,2026,,pensioner,0.00,40.00,0.00,0.00,40.00
    missing:    M8663,2026,youth,youth,30.00,30.00,0.00,20.00,40.00
    missing:    M8697,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    unexpected: M8663,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    unexpected: M8697,2026,youth,youth,30.00,30.00,0.00,40.00,20.00
ACCEPTANCE exact=1 of=3 mean=0.9691

```
