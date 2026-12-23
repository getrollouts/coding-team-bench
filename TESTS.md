# Checks (after merge round 4)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: OK, owed.csv was written
tests: no RESULT line found

```
rc=0
--- owed.csv:
member_id,amount
M001,33.33
M002,33.33
M003,16.67
M004,16.67
M013,120.00
M014,20.00
M016,120.00
M017,60.00
M020,45.00
M021,45.00
M022,30.00
--- run.sh log (last lines):
--- tests:
tests exit code: 1
    "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,"Dorfstrasse 4, 5079 Zeihen",anna@example.ch,2015-02-01,,regular\nM002,Lea Huber,2012-05-09,"Dorfstrasse 4, 5079 Zeihen",,2018-03-15,,regular\nM003,Jonas Keller,2003-04-25,"Schulweg 7, 5072 Oeschgen",jonas@example.ch,2022-09-01,,student\nM004,Sandra Meier,1957-09-02,"Hauptstrasse 33, 5070 Frick",,2003-01-01,,pensioner\nM005,Ruth Brunner,1948-12-11,"Lindenweg 2, 5070 Frick",,1975-05-01,,honorary",
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?

```
