# Checks (solo session 1)

In a fresh copy of the repository: `bash run.sh examples/members.csv examples/bank.csv <output_dir>` and `python tests/run_all.py`.
run.sh: FAILED
tests: no RESULT line found

```
rc=127
--- owed.csv:
head: cannot open '/tmp/ci_out/owed.csv' for reading: No such file or directory
--- run.sh log (last lines):
bash: run.sh: No such file or directory
--- tests:
tests/run_all.py does not exist

```
