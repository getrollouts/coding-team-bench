# CI result (after merge round 0)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: FAILED

```
rc=1
--- output files:
--- owed.csv:
head: cannot open '/tmp/ci_out/owed.csv' for reading: No such file or directory
--- log (last lines):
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

```
