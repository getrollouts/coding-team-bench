# BUGS.md - Sports Club Fee Management System

## Bug 1: Late Join Discount - Wrong Year Check

- **Owner**: dev-b (fees.py)
- **What fails**: `apply_late_join_discount` checks if `member.joined > date(current_year, 6, 30)`, but the late-join rule should apply based on the year the member joined, not the current fee year.
- **Expected**: M005 (joined 2019-08-20) should get half fee because August > June 30 in 2019. M007 (joined 2022-09-01) should get half fee. M024 (joined 2018-09-01) should get half fee.
- **Actual**: These members get full fee because their joined dates (2019-08-20, 2022-09-01, 2018-09-01) are compared against 2026-06-30, and they are all earlier.
- **Fix**: Change the check to `member.joined > date(member.joined.year, 6, 30)` instead of `date(current_year, 6, 30)`.

## Bug 2: Family Payment Matching - Only Finds First Family Member

- **Owner**: dev-c (matching.py)
- **What fails**: When matching "Familie Huber", "Familie Steiner", "Familie Zimmermann", the code only matches the first family member instead of all family members.
- **Expected**: "Familie Huber" should match M001, M002, M003, M004. "Familie Steiner" should match M009, M010. "Familie Zimmermann" should match M020, M021, M022.
- **Actual**: "Familie Huber" matches only M001. "Familie Steiner" matches only M009. "Familie Zimmermann" matches only M020.
- **Fix**: The `find_family_by_reference` function needs to find all members with the matching family_id, not just return the first match. The current implementation iterates through members but has a bug where it breaks or only appends one member.

## Bug 3: Reminder Letters - NotImplementedError

- **Owner**: dev-c (reminders.py)
- **What fails**: `generate_all_reminders` raises `NotImplementedError`.
- **Expected**: The program should generate reminder letter text files for all members who owe money.
- **Actual**: Program crashes with `NotImplementedError` when trying to generate reminder letters.
- **Fix**: Implement `generate_all_reminders` to write reminder letter files for each member with debt.

## Bug 4: Report Generation - NotImplementedError

- **Owner**: dev-c (report.py)
- **What fails**: `generate_summary_report`, `compute_income_by_category`, `compute_total_owed`, `compute_total_expected` all raise `NotImplementedError`.
- **Expected**: The program should generate a yearly summary report.
- **Actual**: Program crashes because cli.py calls `generate_summary_report` which raises `NotImplementedError`.
- **Fix**: Implement all functions in report.py.

## Impact on owed.csv

Due to Bug 1 (late join), members M005, M007, M011, M024 who should have half fees get full fees, affecting their owed amounts.
Due to Bug 2 (family matching), family payments are only applied to one member, leaving other family members with full owed amounts.
Due to Bug 3 and 4, the program crashes before producing any output.

The expected owed.csv (from SPEC.md section 9.5) is:
```
member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
```

But due to bugs, the actual output has 11 rows with wrong values.
