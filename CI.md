# CI result (after merge round 1)

Command: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.
Status: OK, owed.csv was written

```
rc=0
--- output files:
M013_reminder1.txt
M013_reminder2.txt
M014_reminder1.txt
M014_reminder2.txt
M016_reminder1.txt
M016_reminder2.txt
M017_reminder1.txt
M017_reminder2.txt
M020_reminder1.txt
M020_reminder2.txt
M021_reminder1.txt
M021_reminder2.txt
M022_reminder1.txt
M022_reminder2.txt
owed.csv
summary.txt
--- owed.csv:
member_id,amount
M013,120
M014,20
M016,60
M017,60
M020,60
M021,60
M022,40
--- log (last lines):
Processing complete. Output written to /tmp/ci_out

```
