# CI result (solo session 2)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: FAILED

```
rc=1
--- output files:
--- owed.csv:
head: cannot open '/tmp/ci_out/owed.csv' for reading: No such file or directory
--- log (last lines):
  File "/work/repo/main.py", line 213
    owed_csv = 'member_id,amount
               ^
SyntaxError: unterminated string literal (detected at line 213)

```
