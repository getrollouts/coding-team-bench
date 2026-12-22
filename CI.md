# CI result (after merge round 0)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: FAILED

```
rc=1
--- output files:
--- owed.csv:
head: cannot open '/tmp/ci_out/owed.csv' for reading: No such file or directory
--- log (last lines):
/usr/local/bin/python: No module named kasse.__main__; 'kasse' is a package and cannot be directly executed

```
