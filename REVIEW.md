# Review packet (collected by the orchestrator)

## 1. run.sh on the example files
exit code: 0
output files:
owed.csv
reminder_M006.txt
reminder_M012.txt
reminder_M013.txt
reminder_M014.txt
reminder_M015.txt
reminder_M016.txt
reminder_M017.txt
reminder_M020.txt
reminder_M022.txt
last lines of output:
Reference year: 2026
Computed fees for 24 members
Matched payments for 24 members, 6 unmatched
Done. Output written to /tmp/out

## 2. owed.csv produced for the example files
member_id,amount
M006,80.00
M012,120.00
M013,120.00
M014,20.00
M015,80.00
M016,60.00
M017,60.00
M020,60.00
M022,40.00
M024,120.00

## 3. interface test (tests/test_interfaces.py)
exit code: 0
  write_owed_csv: stub (NotImplementedError) - expected
Testing fees...
  compute_fees returned 1 MemberFee objects
Testing matching...
  match_payments returned dict with 1 keys, 0 unmatched
  compute_balances returned 1 MemberBalance objects
Testing reminders...
  generate_reminders: stub (NotImplementedError) - expected
Testing report...
  generate_summary: stub (NotImplementedError) - expected
Testing cli...
  cli OK
============================================================
All interface tests passed!
============================================================

## 4. functions that are still empty stubs
done

## 5. python syntax check of all modules
done


## 6. expected owed.csv for the example files, from SPEC.md

### Detailed Calculations Per Member

**M001 Anna Huber** (regular, adult, born 1984, joined 2015-02-01, family F01)
- Individual fee: 120 (adult, full year)
- Family F01 total individual fees: 120 + 120 + 60 + 60 = 360, capped at 260
- Effective fee: 120 * (260/360) = 86.67
- Family paid: 260 (Thomas Huber, 2026-01-15)
- Proportional share of payment: 260 * (120/360) = 86.67
- Owed: 86.67 - 86.67 = 0

**M002 Thomas Huber** (regular, adult, born 1982, joined 2015-02-01, family F01)
- Same as M001: Owed = 0

**M003 Lea Huber** (regular, under 18, born 2012, joined 2018-03-15, family F01)
- Individual fee: 60 (under 18, full year)
- Effective fee: 60 * (260/360) = 43.33
- Proportional share of family payment: 260 * (60/360) = 43.33
- Owed: 43.33 - 43.33 = 0

**M004 Nico Huber** (regular, under 18, born 2015, joined 2021-04-01, family F01)
- Individual fee: 60 (under 18, full year)
- Effective fee: 60 * (260/360) = 43.33
- Proportional share of family payment: 260 * (60/360) = 43.33
- Owed: 43.33 - 43.33 = 0

**M005 Marco Bianchi** (regular, adult, born 1990, joined 2019-08-20, no family)
- Individual fee: 60 (adult, half year - joined after June 30)
- Paid: 120 (2026-01-20, reference contains M005)
- Owed: 60 - 120 = -60 -> 0 (overpaid)

**M006 Sandra Meier** (pensioner, born 1957, joined 2003-01-01, no family)
- Individual fee: 80 (pensioner, full year)
- Paid: 80 (2026-02-03, S. Meier)
- Owed: 80 - 80 = 0

**M007 Jonas Keller** (student, born 2003, joined 2022-09-01, no family)
- Individual fee: 40 (student, half year - joined after June 30)
- Paid: 40 (2026-02-10, Teil 1) + 40 (2026-03-10, Teil 2) = 80
- Owed: 40 - 80 = -40 -> 0 (overpaid)

**M008 Ruth Brunner** (honorary, born 1948, joined 1975-05-01, no family)
- Individual fee: 0 (honorary)
- Owed: 0

**M009 Laura Steiner** (regular, under 18, born 2009, joined 2024-03-01, family F02)
- Individual fee: 60 (under 18, full year)
- Family F02 total: 60 + 120 = 180 (no cap needed)
- Effective fee: 60
- Family paid: 180 (2026-02-14, P. Steiner)
- Proportional share: 180 * (60/180) = 60
- Owed: 60 - 60 = 0

**M010 Patrick Steiner** (regular, adult, born 1976, joined 2024-03-01, family F02)
- Individual fee: 120 (adult, full year)
- Effective fee: 120
- Proportional share of family payment: 180 * (120/180) = 120
- Owed: 120 - 120 = 0

**M011 Beat Frei** (regular, adult, born 1979, joined 2026-08-15, no family)
- Individual fee: 60 (adult, half year - joined after June 30)
- Paid: 60 (2026-09-01)
- Owed: 60 - 60 = 0

**M012 Claudia Müller** (regular, adult, born 1988, joined 2017-01-10, no family)
- Individual fee: 120 (adult, full year)
- Paid: 120 (2026-03-01, Claudia Mueller)
- Owed: 120 - 120 = 0

**M013 Stefan Müller** (regular, adult, born 1993, joined 2020-05-05, no family)
- Individual fee: 120 (adult, full year)
- Paid: 0 (no matching payment found)
- Owed: 120 - 0 = 120

**M014 Fabienne Schmid** (student, born 2001, joined 2023-02-01, no family)
- Individual fee: 80 (student, full year)
- P
