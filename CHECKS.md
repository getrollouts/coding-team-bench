# Check (after skeleton)

Acceptance: 0 of 3 data sets exact, mean 0.3646

```
SET ds77: NOT OK (0.362) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv
  members_current.csv: 91 of 101 expected rows found, 10 unexpected rows
    missing:    M0438,Noah,Schmid,1979-11-03,Kirchgasse 105,5400,Baden,noah.schmid95@example.ch,CH7337969683613945563,F002,pensioner,2014-09-23,2025-12-16
    missing:    M0917,Chloé,Bösch,1982-01-16,Hauptstrasse 66,4058,Basel,,CH3858390922834540881,F004,regular,1991-02-01,2026-06-16
    missing:    M1429,Urs,Zimmermann,1951-08-25,Kirchgasse 8,5400,Baden,,CH0445130787156096438,,pensioner,2010-02-01,
    missing:    M3697,Felix,Zimmermann,2011-11-21,Dorfstrasse 119,5000,Aarau,felix.zimmermann76@example.ch,CH1344267575164603065,F011,regular,2016-11-22,
    missing:    M4587,Ben,Sommer,2009-04-14,Bergstrasse 6,5276,Wil AG,ben.sommer46@example.ch,CH6941055994467897811,F013,regular,2021-08-19,
    missing:    M7092,Elena,Wyss,1962-01-24,Seestrasse 46,4310,Rheinfelden,elena.wyss79@example.ch,,F016,student,2017-12-08,
    missing:    M7738,Hans,Huber,2012-08-19,Schulweg 96,5070,Frick,new2@example.ch,CH1479725185110284700,F017,pensioner,2026-02-10,
    missing:    M8679,Laura,Sommer,1958-02-18,Rebenweg 59,4058,Basel,laura.sommer43@example.ch,,F019,student,2016-06-06,
    unexpected: M0438,Noah,Schmid,1979-11-03,Kirchgasse 105,5400,Baden,noah.schmid95@example.ch,CH7337969683613945563,F002,regular,2014-09-23,2025-12-16
    unexpected: M0917,Chloé,Bösch,1982-01-16,Hauptstrasse 66,4058,Basel,chloe.boesch69@example.ch,CH3858390922834540881,F004,regular,1991-02-01,2026-06-16
    unexpected: M1429,Urs,Zimmermann,1951-08-25,Kirchgasse 8,5400,Baden,,CH0445130787156096438,,regular,2010-02-01,
    unexpected: M3697,Felix,Zimmermann,2011-11-21,Dorfstrasse 119,5000,Aarau,felix.zimmermann76@example.ch,CH5669292816965146191,F011,regular,2016-11-22,
    unexpected: M4587,Ben,Sommer,2009-04-14,Bergstrasse 6,5276,Wil AG,ben.sommer46@example.ch,CH0865749336302439342,F013,regular,2021-08-19,
    unexpected: M7092,Elena,Wyss,1962-01-24,Seestrasse 46,4310,Rheinfelden,elena.wyss79@example.ch,,F016,pensioner,2017-12-08,
    unexpected: M7738,Hans,Huber,2012-08-19,Schulweg 96,5070,Frick,hans.huber74@example.ch,CH1479725185110284700,F017,regular,2026-02-10,
    unexpected: M8679,Laura,Sommer,1958-02-18,Rebenweg 59,4058,Basel,laura.sommer43@example.ch,,F019,regular,2016-06-06,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M4887,M6388,email
  audit.csv: 0 of 11 expected rows found, 0 unexpected rows
    missing:    2026-02-05,6,M4587,iban,CH0865749336302439342,CH6941055994467897811
    missing:    2026-02-08,11,M0917,email,chloe.boesch69@example.ch,
    missing:    2026-03-28,12,M0438,status,regular,pensioner
    missing:    2026-04-25,2,M7738,email,hans.huber74@example.ch,new2@example.ch
    missing:    2026-07-01,8,M9141,left,,2026-07-01
    missing:    2026-07-18,7,M1429,status,regular,pensioner
    missing:    2026-07-19,9,M7092,status,pensioner,student
    missing:    2026-08-18,1,M9383,last_name,Fischer,Studer
  fees.csv: 0 of 99 expected rows found, 0 unexpected rows
    missing:    M0012,2026,pensioner,,40.00,0.00,0.00,0.00,40.00
    missing:    M0040,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0135,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0210,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0465,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0576,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0647,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0856,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
SET ds88: NOT OK (0.368) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv
  members_current.csv: 94 of 101 expected rows found, 7 unexpected rows
    missing:    M2005,Andrea,Müller,1982-05-26,Rebenweg 68,5000,Aarau,andrea.mueller97@example.ch,CH1700588080377595368,,pensioner,2019-08-10,
    missing:    M3660,Martina,Keller,2013-06-03,Bahnhofstrasse 73,5070,Frick,martina.keller47@example.ch,,F010,pensioner,1990-03-23,
    missing:    M4683,Katrin,Baumann,2019-12-25,Kirchgasse 85,5070,Frick,,CH3790920217500464332,F011,regular,2017-02-27,
    missing:    M4903,Werner,Baumann,1972-03-03,Kirchgasse 3,5000,Aarau,werner.baumann74@example.ch,CH0430940977646268888,F012,regular,2011-03-12,
    missing:    M5085,Simon,Baumann,2017-12-19,Kirchgasse 3,5000,Aarau,new2@example.ch,,F012,pensioner,1990-12-15,
    missing:    M6752,Noah,Gisler,1954-09-08,Rebenweg 93,5000,Aarau,noah.gisler55@example.ch,CH8711561669100283587,F017,pensioner,1991-06-26,
    missing:    M7262,Paul,Bühler,2016-09-14,Rebenweg 7,5000,Aarau,paul.buehler56@example.ch,,F018,student,2007-06-15,
    unexpected: M2005,Andrea,Müller,1982-05-26,Rebenweg 68,5000,Aarau,andrea.mueller97@example.ch,CH6714279175495971904,,pensioner,2019-08-10,
    unexpected: M3660,Martina,Keller,2013-06-03,Dorfstrasse 63,5070,Frick,martina.keller47@example.ch,,F010,pensioner,1990-03-23,
    unexpected: M4683,Katrin,Baumann,2019-12-25,Kirchgasse 22,5070,Frick,,CH3790920217500464332,F011,regular,2017-02-27,
    unexpected: M4903,Werner,Baumann,1972-03-03,Kirchgasse 3,5000,Aarau,werner.baumann74@example.ch,CH0430940977646268888,F012,student,2011-03-12,
    unexpected: M5085,Simon,Baumann,2017-12-19,Kirchgasse 3,5000,Aarau,simon.baumann22@example.ch,,F012,student,1990-12-15,
    unexpected: M6752,Noah,Gisler,1954-09-08,Rebenweg 93,5000,Aarau,noah.gisler55@example.ch,CH8661891699936539595,F017,pensioner,1991-06-26,
    unexpected: M7262,Paul,Bühler,2016-09-14,Rebenweg 7,5000,Aarau,paul.buehler56@example.ch,,F018,regular,2007-06-15,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M2896,M8945,name_birth
  audit.csv: 0 of 8 expected rows found, 0 unexpected rows
    missing:    2026-02-27,4,M7262,status,regular,student
    missing:    2026-06-07,1,M4683,street,Kirchgasse 22,Kirchgasse 85
    missing:    2026-06-25,7,M3660,street,Dorfstrasse 63,Bahnhofstrasse 73
    missing:    2026-07-17,11,M2005,iban,CH6714279175495971904,CH1700588080377595368
    missing:    2026-08-15,6,M5085,status,student,pensioner
    missing:    2026-09-03,3,M6752,iban,CH8661891699936539595,CH8711561669100283587
    missing:    2026-09-12,2,M5085,email,simon.baumann22@example.ch,new2@example.ch
    missing:    2026-09-20,5,M4903,status,student,regular
  fees.csv: 0 of 99 expected rows found, 0 unexpected rows
    missing:    M0129,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0224,2026,pensioner,pensioner,40.00,40.00,0.00,0.00,80.00
    missing:    M0237,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0246,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0404,2026,youth,youth,30.00,30.00,0.00,60.00,0.00
    missing:    M0411,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0565,2026,youth,adult,30.00,60.00,0.00,0.00,90.00
    missing:    M0729,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
SET ds99: NOT OK (0.364) wrong outputs: members_current.csv, duplicates.csv, audit.csv, fees.csv
  members_current.csv: 92 of 101 expected rows found, 9 unexpected rows
    missing:    M1799,Jonas,Hofstetter,1966-09-05,Kirchgasse 65,5276,Wil AG,jonas.hofstetter44@example.ch,,,pensioner,2012-10-17,2025-09-14
    missing:    M2184,Anna,Bösch,1986-06-25,Dorfstrasse 34,5276,Wil AG,anna.marti83@example.ch,CH7703093262287490040,F004,student,1994-01-27,
    missing:    M2465,Stefan,Studer,2010-08-19,Rebenweg 51,5276,Wil AG,stefan.widmer77@example.ch,CH7971707315706650321,F005,regular,2020-08-15,
    missing:    M2933,Elena,Meyer,1955-08-26,Kirchgasse 111,5400,Baden,elena.meyer34@example.ch,CH7508062090345314514,F008,regular,2002-03-06,
    missing:    M3465,Olivia,Bühler,1991-06-19,Schulweg 66,5276,Wil AG,new11@example.ch,CH5651980378807680317,F010,regular,2010-12-06,
    missing:    M3551,Simon,Bühler,2016-05-15,Schulweg 66,5276,Wil AG,,CH0349799960391782327,F010,regular,1992-08-06,2026-03-19
    missing:    M5229,Nina,Hofstetter,2015-03-07,Schulweg 77,5276,Wil AG,nina.hofstetter45@example.ch,CH2055411385463546481,F012,regular,1990-03-18,
    missing:    M6359,Daniel,Weber,1968-12-02,Dorfstrasse 42,4058,Basel,,CH3671567285572020953,F014,student,2006-07-11,2026-06-27
    unexpected: M1799,Jonas,Hofstetter,1966-09-05,Kirchgasse 65,5276,Wil AG,jonas.hofstetter44@example.ch,,,student,2012-10-17,2025-09-14
    unexpected: M2184,Anna,Marti,1986-06-25,Dorfstrasse 34,5276,Wil AG,anna.marti83@example.ch,CH7703093262287490040,F004,student,1994-01-27,
    unexpected: M2465,Stefan,Widmer,2010-08-19,Rebenweg 51,5276,Wil AG,stefan.widmer77@example.ch,CH7971707315706650321,F005,regular,2020-08-15,
    unexpected: M2933,Elena,Meyer,1955-08-26,Kirchgasse 111,5400,Baden,elena.meyer34@example.ch,CH3388097979494872878,F008,regular,2002-03-06,
    unexpected: M3465,Olivia,Bühler,1991-06-19,Schulweg 66,5276,Wil AG,olivia.buehler60@example.ch,CH5651980378807680317,F010,regular,2010-12-06,
    unexpected: M3551,Simon,Bühler,2016-05-15,Schulweg 66,5276,Wil AG,,CH0349799960391782327,F010,regular,1992-08-06,
    unexpected: M5229,Nina,Hofstetter,2015-03-07,Seestrasse 17,5276,Wil AG,nina.hofstetter45@example.ch,CH2055411385463546481,F012,regular,1990-03-18,
    unexpected: M6359,Daniel,Weber,1968-12-02,Dorfstrasse 42,4058,Basel,,CH3671567285572020953,F014,student,2006-07-11,2026-05-12
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M2930,M8115,email
  audit.csv: 0 of 10 expected rows found, 0 unexpected rows
    missing:    2026-02-18,8,M5229,street,Seestrasse 17,Schulweg 77
    missing:    2026-03-19,9,M3551,left,,2026-03-19
    missing:    2026-03-23,7,M2184,last_name,Marti,Bösch
    missing:    2026-05-05,4,M2933,iban,CH3388097979494872878,CH7508062090345314514
    missing:    2026-06-27,6,M6359,left,2026-05-12,2026-06-27
    missing:    2026-07-19,10,M8937,email,nina.studer83@example.ch,new10@example.ch
    missing:    2026-09-15,3,M3246,status,regular,regular
    missing:    2026-09-27,11,M3465,email,olivia.buehler60@example.ch,new11@example.ch
  fees.csv: 0 of 96 expected rows found, 0 unexpected rows
    missing:    M0093,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0125,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0382,2026,adult,adult,60.00,60.00,0.00,0.00,120.00
    missing:    M0608,2026,student,student,40.00,40.00,0.00,0.00,80.00
    missing:    M0699,2026,youth,,30.00,0.00,0.00,30.00,0.00
    missing:    M0841,2026,youth,youth,30.00,30.00,0.00,0.00,60.00
    missing:    M0908,2026,student,student,40.00,40.00,0.00,0.00,80.00
    missing:    M0915,2026,student,student,40.00,40.00,0.00,0.00,80.00
ACCEPTANCE exact=0 of=3 mean=0.3646

```
