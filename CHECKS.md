# Check (after skeleton)

Acceptance: 0 of 3 data sets exact, mean 0.0678

```
SET ds11: NOT OK (0.068) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: 91 of 101 expected rows found, 10 unexpected rows
    missing:    M0488,Clara,Bühler,1957-04-13,Dorfstrasse 52,4058,Basel,clara.buehler36@example.ch,,F003,regular,2003-03-05,
    missing:    M1543,Paul,Bühler,1976-11-07,Kirchgasse 109,5400,Baden,paul.buehler52@example.ch,CH3601444588868917189,F006,regular,1991-02-20,
    missing:    M2206,Simon,Hofstetter,2010-02-25,Seestrasse 96,5276,Wil AG,new4@example.ch,,F008,regular,1991-04-17,2026-03-19
    missing:    M3499,Chloé,Bösch,2017-02-16,Seestrasse 90,5276,Wil AG,new11@example.ch,CH6191858866050496695,F011,regular,2016-05-16,
    missing:    M3964,Marco,Roth,2008-05-01,Hauptstrasse 32,5000,Aarau,,CH0355702838330145462,F012,pensioner,2010-08-05,
    missing:    M4971,Quirin,Widmer,2014-07-03,Schulweg 21,4310,Rheinfelden,new10@example.ch,,F013,regular,2007-10-01,
    missing:    M5346,Marco,Sommer,2000-06-08,Bahnhofstrasse 27,5276,Wil AG,marco.steiner98@example.ch,,F014,regular,2003-03-02,
    missing:    M6288,Jürg,Meyer,1966-06-01,Rebenweg 22,5000,Aarau,juerg.meyer9@example.ch,CH7766028447570293434,F015,regular,1994-11-02,
    unexpected: M0488,Clara,Bühler,1957-04-13,Kirchgasse 26,4058,Basel,clara.buehler36@example.ch,,F003,regular,2003-03-05,
    unexpected: M1543,Paul,Bühler,1976-11-07,Schulweg 65,5400,Baden,paul.buehler52@example.ch,CH3601444588868917189,F006,regular,1991-02-20,
    unexpected: M2206,Simon,Hofstetter,2010-02-25,Seestrasse 96,5276,Wil AG,,,F008,regular,1991-04-17,2026-03-19
    unexpected: M3499,Chloé,Bösch,2017-02-16,Seestrasse 90,5276,Wil AG,chloe.boesch89@example.ch,CH6191858866050496695,F011,regular,2016-05-16,
    unexpected: M3964,Marco,Roth,2008-05-01,Hauptstrasse 32,5000,Aarau,,CH0355702838330145462,F012,regular,2010-08-05,
    unexpected: M4971,Quirin,Widmer,2014-07-03,Schulweg 21,4310,Rheinfelden,quirin.widmer73@example.ch,,F013,regular,2007-10-01,
    unexpected: M5346,Marco,Steiner,2000-06-08,Bahnhofstrasse 27,5276,Wil AG,marco.steiner98@example.ch,,F014,regular,2003-03-02,
    unexpected: M6288,Jürg,Meyer,1966-06-01,Rebenweg 117,5000,Aarau,juerg.meyer9@example.ch,CH7766028447570293434,F015,regular,1994-11-02,
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0180.txt: missing
  letters/M0246.txt: missing
  letters/M0277.txt: missing
  letters/M0493.txt: missing
  letters/M1428.txt: missing
  letters/M1543.txt: missing
  letters/M1656.txt: missing
  letters/M1769.txt: missing
  letters/M1909.txt: missing
  letters/M2581.txt: missing
  letters/M3112.txt: missing
  letters/M3117.txt: missing
  letters/M3201.txt: missing
  letters/M3964.txt: missing
  letters/M5346.txt: missing
  letters/M6470.txt: missing
  letters/M6491.txt: missing
  letters/M6665.txt: missing
  letters/M7317.txt: missing
  letters/M7403.txt: missing
  letters/M7493.txt: missing
  letters/M7618.txt: missing
  letters/M7701.txt: missing
  letters/M8321.txt: missing
  letters/M9278.txt: missing
  letters/M9683.txt: missing
  letters/M9756.txt: missing
  letters/M9825.txt: missing
SET ds22: NOT OK (0.069) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: 93 of 101 expected rows found, 8 unexpected rows
    missing:    M5234,Stefan,Müller,1947-08-26,Bahnhofstrasse 9,5070,Frick,stefan.mueller22@example.ch,CH5611184205825887194,,regular,2001-02-01,2025-10-01
    missing:    M5379,Felix,Gerber,1987-02-22,Seestrasse 42,4058,Basel,new7@example.ch,CH2511163310216074975,F012,regular,2008-02-25,
    missing:    M6508,David,Brunner,1992-01-22,Dorfstrasse 29,4058,Basel,david.brunner87@example.ch,CH4261664343713353251,F014,student,2009-02-24,
    missing:    M6907,Tina,Schneider,1978-08-27,Hauptstrasse 21,4058,Basel,new8@example.ch,CH3463509674420122853,F015,regular,2024-05-01,2026-08-22
    missing:    M7002,Sabine,Meier,2016-05-11,Hauptstrasse 21,4058,Basel,,CH5171304990838588866,F015,regular,2004-11-17,2026-06-08
    missing:    M7520,Simon,Roth,1966-09-06,Bergstrasse 12,5000,Aarau,new6@example.ch,CH7456709902543764028,F017,regular,2008-08-25,
    missing:    M8443,Andrea,Roth,2014-03-26,Bergstrasse 12,5000,Aarau,new1@example.ch,CH6793994454659066187,F017,regular,1990-10-07,
    missing:    M9549,Hans,Gisler,1958-07-27,Schulweg 50,4058,Basel,hans.gisler4@example.ch,,F021,regular,2009-07-20,2026-11-07
    unexpected: M5234,Stefan,Müller,1947-08-26,Dorfstrasse 42,5070,Frick,stefan.mueller22@example.ch,CH5611184205825887194,,regular,2001-02-01,2025-10-01
    unexpected: M5379,Felix,Gerber,1987-02-22,Seestrasse 42,4058,Basel,felix.gerber62@example.ch,CH2511163310216074975,F012,regular,2008-02-25,
    unexpected: M6508,David,Brunner,1992-01-22,Dorfstrasse 29,4058,Basel,david.brunner87@example.ch,,F014,student,2009-02-24,
    unexpected: M6907,Tina,Schneider,1978-08-27,Hauptstrasse 21,4058,Basel,tina.schneider82@example.ch,CH3463509674420122853,F015,regular,2024-05-01,2026-08-22
    unexpected: M7002,Sabine,Schneider,2016-05-11,Hauptstrasse 21,4058,Basel,,CH0926267904830671336,F015,regular,2004-11-17,2026-06-08
    unexpected: M7520,Simon,Roth,1966-09-06,Bergstrasse 12,5000,Aarau,simon.roth16@example.ch,CH7456709902543764028,F017,regular,2008-08-25,
    unexpected: M8443,Andrea,Roth,2014-03-26,Bergstrasse 12,5000,Aarau,andrea.roth84@example.ch,CH6793994454659066187,F017,regular,1990-10-07,
    unexpected: M9549,Hans,Gisler,1958-07-27,Schulweg 50,4058,Basel,hans.gisler4@example.ch,,F021,regular,2009-07-20,
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0387.txt: missing
  letters/M0529.txt: missing
  letters/M1306.txt: missing
  letters/M1484.txt: missing
  letters/M1976.txt: missing
  letters/M2331.txt: missing
  letters/M3032.txt: missing
  letters/M6509.txt: missing
  letters/M7345.txt: missing
  letters/M7520.txt: missing
  letters/M9197.txt: missing
  letters/M9546.txt: missing
  letters/M9660.txt: missing
  letters/M9759.txt: missing
  letters/M9850.txt: missing
SET ds33: NOT OK (0.067) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters
  members_current.csv: 90 of 101 expected rows found, 11 unexpected rows
    missing:    M0105,Ines,Bösch,1981-07-17,Seestrasse 3,4310,Rheinfelden,new8@example.ch,CH3831551740007495582,F001,regular,2026-03-14,
    missing:    M0549,Katrin,Graf,1987-12-13,Kirchgasse 94,4310,Rheinfelden,katrin.graf5@example.ch,CH2657262312862981619,F002,student,2015-02-12,2026-07-10
    missing:    M0862,Sabine,Graf,1982-02-26,Kirchgasse 94,4310,Rheinfelden,,CH0444969926817300075,F002,pensioner,2003-09-28,
    missing:    M1160,Hans,Gerber,1985-06-27,Rebenweg 71,4058,Basel,hans.gerber32@example.ch,,F004,regular,1999-04-19,2026-08-07
    missing:    M1819,Reto,Studer,2016-03-28,Schulweg 65,5000,Aarau,reto.bachmann21@example.ch,,F005,regular,2007-11-25,
    missing:    M3325,Noah,Suter,1962-10-04,Kirchgasse 103,5276,Wil AG,noah.suter68@example.ch,,F008,regular,2012-09-28,
    missing:    M5798,Ines,Egli,2014-04-26,Kirchgasse 63,5276,Wil AG,ines.egli29@example.ch,CH5988754250757673608,F014,regular,2026-04-03,2026-01-13
    missing:    M5867,Clara,Fischer,2002-09-21,Bahnhofstrasse 34,5276,Wil AG,clara.fischer59@example.ch,CH2298229082496524950,,regular,2023-11-05,2026-10-13
    unexpected: M0105,Ines,Bösch,1981-07-17,Seestrasse 3,4310,Rheinfelden,ines.boesch3@example.ch,CH3831551740007495582,F001,regular,2026-03-14,
    unexpected: M0549,Katrin,Graf,1987-12-13,Kirchgasse 94,4310,Rheinfelden,katrin.graf5@example.ch,CH2657262312862981619,F002,student,2015-02-12,
    unexpected: M0862,Sabine,Graf,1982-02-26,Kirchgasse 94,4310,Rheinfelden,,CH9736404274044347034,F002,pensioner,2003-09-28,
    unexpected: M1160,Hans,Gerber,1985-06-27,Rebenweg 71,4058,Basel,hans.gerber32@example.ch,,F004,regular,1999-04-19,
    unexpected: M1819,Reto,Bachmann,2016-03-28,Schulweg 65,5000,Aarau,reto.bachmann21@example.ch,,F005,regular,2007-11-25,
    unexpected: M3325,Noah,Suter,1962-10-04,Hauptstrasse 35,5276,Wil AG,noah.suter68@example.ch,,F008,regular,2012-09-28,
    unexpected: M5798,Ines,Egli,2014-04-26,Kirchgasse 63,5276,Wil AG,ines.egli29@example.ch,CH5988754250757673608,F014,regular,2026-04-03,
    unexpected: M5867,Clara,Fischer,2002-09-21,Bahnhofstrasse 34,5276,Wil AG,clara.fischer59@example.ch,CH2298229082496524950,,regular,2023-11-05,
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0050.txt: missing
  letters/M0549.txt: missing
  letters/M1086.txt: missing
  letters/M1529.txt: missing
  letters/M1804.txt: missing
  letters/M1819.txt: missing
  letters/M3039.txt: missing
  letters/M3056.txt: missing
  letters/M3822.txt: missing
  letters/M3977.txt: missing
  letters/M5245.txt: missing
  letters/M5867.txt: missing
  letters/M5924.txt: missing
  letters/M5974.txt: missing
  letters/M8491.txt: missing
  letters/M8597.txt: missing
  letters/M9955.txt: missing
ACCEPTANCE exact=0 of=3 mean=0.0678

```
