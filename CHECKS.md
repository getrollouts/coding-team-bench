# Check (after skeleton)

Acceptance: 0 of 3 data sets exact, mean 0.0000

```
SET ds77: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv
  members_current.csv: 0 of 101 expected rows found, 0 unexpected rows
    missing:    M0012,Nina,Ammann,1959-04-09,Hauptstrasse 111,4310,Rheinfelden,nina.ammann74@example.ch,,F001,regular,2000-03-05,2026-04-22
    missing:    M0040,Chloé,Ammann,1962-10-27,Hauptstrasse 111,4310,Rheinfelden,,CH7100201183162164778,F001,pensioner,2016-05-18,
    missing:    M0135,Felix,Ammann,2019-07-07,Hauptstrasse 111,4310,Rheinfelden,,CH3457868864684141225,F001,pensioner,2006-05-28,
    missing:    M0210,Stefan,Ammann,2020-12-02,Hauptstrasse 111,4310,Rheinfelden,stefan.ammann93@example.ch,,F001,regular,2025-10-22,
    missing:    M0282,Daniel,Ammann,2009-11-23,Hauptstrasse 111,4310,Rheinfelden,daniel.ammann49@example.ch,CH4157900727681601062,F001,student,2000-11-11,2025-09-24
    missing:    M0438,Noah,Schmid,1979-11-03,Kirchgasse 105,5400,Baden,noah.schmid95@example.ch,CH7337969683613945563,F002,pensioner,2014-09-23,2025-12-16
    missing:    M0465,Quirin,Schmid,1986-04-09,Kirchgasse 105,5400,Baden,quirin.schmid58@example.ch,CH7317914420496688966,F002,regular,2000-06-22,
    missing:    M0576,Simon,Schneider,2002-03-13,Bergstrasse 104,5400,Baden,simon.schneider57@example.ch,,F003,regular,2006-01-20,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M4887,M6388,email
  rejected_changes.csv: header expected ['change_id', 'member_id', 'field', 'reason'], got ['change_id', 'date', 'member_id', 'field', 'new_value', 'reason']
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
SET ds88: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv
  members_current.csv: 0 of 101 expected rows found, 0 unexpected rows
    missing:    M0129,Marco,Schmid,1975-03-21,Rebenweg 72,5070,Frick,marco.schmid79@example.ch,,,regular,2022-11-23,
    missing:    M0224,Martina,Huber,1947-06-06,Kirchgasse 68,5400,Baden,martina.huber90@example.ch,CH0455655766859624352,F001,regular,2001-08-17,
    missing:    M0237,Ines,Huber,1971-09-24,Kirchgasse 68,5400,Baden,ines.huber13@example.ch,,F001,regular,2016-04-01,
    missing:    M0246,Paul,Huber,2018-08-13,Kirchgasse 68,5400,Baden,paul.huber21@example.ch,,F001,regular,2010-08-05,
    missing:    M0340,Martina,Huber,2010-12-11,Kirchgasse 68,5400,Baden,martina.huber89@example.ch,CH4366604832160125038,F001,regular,1997-05-06,2025-04-11
    missing:    M0404,Jürg,Huber,2020-06-14,Kirchgasse 68,5400,Baden,juerg.huber90@example.ch,,F001,regular,2018-07-04,
    missing:    M0411,Felix,Moser,1997-02-06,Kirchgasse 49,4058,Basel,felix.moser28@example.ch,CH9260636140794484507,F002,regular,2003-10-11,
    missing:    M0565,Xenia,Moser,2008-05-20,Kirchgasse 49,4058,Basel,xenia.moser82@example.ch,,F002,regular,2008-01-11,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M2896,M8945,name_birth
  rejected_changes.csv: header expected ['change_id', 'member_id', 'field', 'reason'], got ['change_id', 'date', 'member_id', 'field', 'new_value', 'reason']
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
SET ds99: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv
  members_current.csv: 0 of 101 expected rows found, 0 unexpected rows
    missing:    M0093,Vera,Künzli,1988-02-17,Schulweg 109,5276,Wil AG,vera.kuenzli52@example.ch,CH5812056734341533647,,regular,1993-06-07,
    missing:    M0125,Renée,Huber,2000-06-26,Bergstrasse 54,5276,Wil AG,,CH9246997365350543246,,regular,2024-05-01,
    missing:    M0382,Noah,Zimmermann,1962-09-07,Seestrasse 111,5276,Wil AG,noah.zimmermann95@example.ch,CH8899430141900645899,F001,regular,2000-09-26,
    missing:    M0608,Yannick,Zimmermann,2000-07-13,Seestrasse 111,5276,Wil AG,yannick.zimmermann92@example.ch,CH4347962797218378015,F001,student,2011-03-05,
    missing:    M0699,Quirin,Zimmermann,2020-08-03,Seestrasse 111,5276,Wil AG,quirin.zimmermann76@example.ch,,F001,regular,2024-05-21,2026-06-14
    missing:    M0841,Jürg,Zimmermann,2014-01-02,Seestrasse 111,5276,Wil AG,juerg.zimmermann25@example.ch,CH2445183825811222810,F001,regular,2008-03-27,
    missing:    M0908,Hans,Egli,1984-03-11,Seestrasse 22,5276,Wil AG,hans.egli83@example.ch,,,student,2017-04-10,
    missing:    M0915,Björn,Müller,1981-08-24,Schulweg 49,4058,Basel,bjoern.mueller41@example.ch,CH9604220484417610529,,student,1995-03-27,
  duplicates.csv: 0 of 1 expected rows found, 0 unexpected rows
    missing:    M2930,M8115,email
  rejected_changes.csv: header expected ['change_id', 'member_id', 'field', 'reason'], got ['change_id', 'date', 'member_id', 'field', 'new_value', 'reason']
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
ACCEPTANCE exact=0 of=3 mean=0.0000

```
