# Review packet (collected by the orchestrator)

## 1. run.sh on the example files
exit code: 1
output files:
last lines of output:
Traceback (most recent call last):
  File "<frozen runpy>", line 203, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/work/repo/kasse/cli.py", line 61, in <module>
    main()
    ~~~~^^
  File "/work/repo/kasse/cli.py", line 48, in main
    reminders: List[ReminderLetter] = generate_reminders(owed, members)
                                      ~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "/work/repo/kasse/reminders.py", line 26, in generate_reminders
    raise NotImplementedError
NotImplementedError

## 2. owed.csv produced for the example files
cat: /tmp/out/owed.csv: No such file or directory

## 3. interface test (tests/test_interfaces.py)
MISSING: tests/test_interfaces.py does not exist (architect)

## 4. functions that are still empty stubs
kasse/reminders.py: generate_reminders() is still an empty stub
kasse/report.py: generate_yearly_summary() is still an empty stub
done

## 5. python syntax check of all modules
done


## 6. expected owed.csv for the example files, from SPEC.md

### 9.4. Expected owed.csv

```
member_id,amount
M013,120
M014,20
M016,60
M017,60
M020,22.5
M021,22.5
M022,15
```

**Reasoning per line:**
- **M013** (Stefan Muller): Regular adult, fee 120. No payment matched. Owes 120.
- **M014** (Fabienne Schmid): Student, fee 80. Paid 60 (P9, misspelled as "Schmidt"). Owes 20.
- **M016** (Mia Weber): Regular, under 18 (age 17), fee 60. No payment matched. Owes 60.
- **M017** (Daniel Graf): Regular adult, joined 2026-07-01 (after June), half fee = 60. No payment matched. Owes 60.
- **M020** (Peter Zimmermann): F03 member. Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50.
- **M021** (Sabine Zimmermann): F03 member. Effective fee 97.50. Same calculation: 22.50.
- **M022** (Tim Zimmermann): F03 member. Effective fee 65.00. Same calculation: 15.00.

**Members NOT in owed.csv (fully paid or no obligation):**
- M001-M004: F01 fully paid (260 cap met)
- M005: Overpaid (paid 120, owed 60)
- M006: Fully paid (80)
- M007: Fully paid (40)
- M008: Honorary (0)
- M009-M010: F02 fully paid (180)
- M011: Fully paid (60)
- M012: Fully paid (120)
- M015: Fully paid (80)
- M018: Overpaid (paid 150, owed 120)
- M019: Fully paid (60)
- M023: Honorary (0)
- M024: Overpaid (paid 120, owed 60)

