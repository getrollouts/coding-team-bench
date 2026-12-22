# CI result (after merge round 0)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: FAILED

```
rc=1
--- output files:
owed.csv
--- owed.csv:
member_id,amount
M002,86.67
M003,43.33
M004,43.33
M010,120.00
M012,120.00
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M021,97.50
M022,65.00
--- log (last lines):
  File "<frozen runpy>", line 203, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "/work/repo/kasse/cli.py", line 118, in <module>
    main()
    ~~~~^^
  File "/work/repo/kasse/cli.py", line 58, in main
    generate_all_reminders(
    ~~~~~~~~~~~~~~~~~~~~~~^
        [m for m in members if m.amount_owed > 0], args.output_dir
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "/work/repo/kasse/reminders.py", line 30, in generate_all_reminders
    raise NotImplementedError
NotImplementedError

```
