# Checks (after merge round 0)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>`, the client's acceptance check (unchanged original) and `python tests/run_all.py`.
run.sh: FAILED
client acceptance: 0 of 3 data sets exact, 0.0000 of all lines correct
own tests: passed=0 failed=16

```
rc=1
--- owed.csv:
head: cannot open '/tmp/ci_out/owed.csv' for reading: No such file or directory
--- run.sh log (last lines):
Traceback (most recent call last):
  File "<string>", line 4, in <module>
    from kasse.cli import main
  File "/work/repo/kasse/__init__.py", line 9, in <module>
    from kasse.cli import main, process
  File "/work/repo/kasse/cli.py", line 11, in <module>
    from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
ImportError: cannot import name 'write_reminder_files' from 'kasse.reminders' (/work/repo/kasse/reminders.py)
--- acceptance:
SET ds11: FAILED (run.sh exit code 1, owed.csv missing)
Traceback (most recent call last):
  File "<string>", line 4, in <module>
    from kasse.cli import main
  File "/work/repo/kasse/__init__.py", line 9, in <module>
    from kasse.cli import main, process
  File "/work/repo/kasse/cli.py", line 11, in <module>
    from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
ImportError: cannot import name 'write_reminder_files' from 'kasse.reminders' (/work/repo/kasse/reminders.py)

SET ds22: FAILED (run.sh exit code 1, owed.csv missing)
Traceback (most recent call last):
  File "<string>", line 4, in <module>
    from kasse.cli import main
  File "/work/repo/kasse/__init__.py", line 9, in <module>
    from kasse.cli import main, process
  File "/work/repo/kasse/cli.py", line 11, in <module>
    from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
ImportError: cannot import name 'write_reminder_files' from 'kasse.reminders' (/work/repo/kasse/reminders.py)

SET ds33: FAILED (run.sh exit code 1, owed.csv missing)
Traceback (most recent call last):
  File "<string>", line 4, in <module>
    from kasse.cli import main
  File "/work/repo/kasse/__init__.py", line 9, in <module>
    from kasse.cli import main, process
  File "/work/repo/kasse/cli.py", line 11, in <module>
    from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
ImportError: cannot import name 'write_reminder_files' from 'kasse.reminders' (/work/repo/kasse/reminders.py)

ACCEPTANCE exact=0 of=3 mean=0.0000
--- tests:
tests exit code: 1
FAIL: test_interfaces - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_acceptance_ds11 - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_acceptance_ds22 - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_acceptance_ds33 - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_child_student - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_child_under_18 - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_family_partial_payment - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_family_with_cap - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_half_year_rule - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_honorary_member - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_overpayment - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_pensioner_fee - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_single_adult_no_payment - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_split_payments - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_student_fee - Traceback (most recent call last):
FAIL: acceptance_test_acceptance_unmatched_payments - Traceback (most recent call last):
    ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "
RESULT passed=0 failed=16

```
