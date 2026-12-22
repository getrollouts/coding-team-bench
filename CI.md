# CI result (solo session 1)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: OK, owed.csv was written

```
rc=0
--- output files:
owed.csv
reminders
summary.txt
--- owed.csv:
member_id,amount
M001,33.33
M002,33.33
M003,16.67
M004,16.67
M013,120.0
M014,20.0
M016,120.0
M017,60.0
M020,45.0
M021,45.0
M022,30.0
--- log (last lines):
  2026-03-05: 150.00 from Elena Rossi -> ['M018'] (Beitrag 2026)
  2026-03-10: 40.00 from Jonas Keller -> ['M007'] (Beitrag Teil 2)
  2026-03-22: 60.00 from Fabienne Schmidt -> ['M014'] (M014 Beitrag)
  2026-04-02: 80.00 from Hr. Weber -> ['M015'] (Beitrag Urs)
  2026-04-18: 50.00 from R. Kunz -> [] (Spende Grillfest)
  2026-05-07: 120.00 from N. Lehmann -> ['M024'] (Mitgliedschaft)
  2026-06-12: 60.00 from Baumann Kevin -> ['M019'] (Beitrag)
  2026-09-01: 60.00 from Beat Frei -> ['M011'] (Beitrag 2026)
  2026-09-14: 35.00 from Sammelkonto Kuchenverkauf -> [] (Kuchenstand Dorffest)
  2026-10-02: 100.00 from Zimmermann -> ['M020', 'M021', 'M022'] (Familie Zimmermann Teilzahlung)
  2026-11-03: 100.00 from Sabine Zimmermann -> ['M020', 'M021', 'M022'] (Rest Familie)

--- Unmatched Payments ---
  2026-04-18: 50.00 from R. Kunz - Spende Grillfest
  2026-09-14: 35.00 from Sammelkonto Kuchenverkauf - Kuchenstand Dorffest

```
