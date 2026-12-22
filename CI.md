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
  File "/work/repo/kasse/cli.py", line 169, in <module>
    main()
    ~~~~^^
  File "/work/repo/kasse/cli.py", line 141, in main
    write_owed_csv(os.path.join(output_dir, 'owed.csv'), owed_balances)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/kasse/storage.py", line 95, in write_owed_csv
    amount = b['amount']
             ~^^^^^^^^^^
KeyError: 'amount'

```
