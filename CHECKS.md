# Check (solo session 1)

Acceptance: 0 of 3 data sets exact, mean 0.0152

```
SET ds44: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  run.sh exit code 1: Traceback (most recent call last):
  File "/work/repo/club_admin.py", line 1047, in <module>
    main()
    ~~~~^^
  File "/work/repo/club_admin.py", line 322, in main
    run_batch(env_input, env_output)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 420, in run_batch
    all_allocations, unmatched, credits = process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files)
                                          ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 573, in process_payments
    mid_or_list, rule_label = result
    ^^^^^^^^^^^^^^^^^^^^^^^
ValueError: too many values to unpack (expected 2)
  members_current.csv: missing
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0145.txt: missing
  letters/M0240.txt: missing
  letters/M1206.txt: missing
  letters/M1765.txt: missing
  letters/M3157.txt: missing
  letters/M3262.txt: missing
  letters/M3822.txt: missing
  letters/M4233.txt: missing
  letters/M4488.txt: missing
  letters/M4578.txt: missing
  letters/M4745.txt: missing
  letters/M4812.txt: missing
  letters/M5344.txt: missing
  letters/M6219.txt: missing
  letters/M7132.txt: missing
  letters/M8581.txt: missing
  letters/M9318.txt: missing
  letters/M9504.txt: missing
  journal.csv: missing
  trial_balance.csv: missing
  closing.json: missing or not valid JSON
  pain008.xml: missing
  collections.csv: missing
  event_participants.csv: missing
  events_summary.csv: missing
  report.json: missing or not valid JSON
  privacy_log.csv: missing
  privacy/M4745.json: missing
  privacy/M5668.json: missing
  privacy/M6219.json: missing
  privacy/M8880.json: missing
SET ds55: NOT OK (0.045) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv
  run.sh exit code 1: Traceback (most recent call last):
  File "/work/repo/club_admin.py", line 1047, in <module>
    main()
    ~~~~^^
  File "/work/repo/club_admin.py", line 322, in main
    run_batch(env_input, env_output)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 420, in run_batch
    all_allocations, unmatched, credits = process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files)
                                          ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 577, in process_payments
    alloc_r45(line, mid_or_list, open_items, all_allocations)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 669, in alloc_r45
    items = open_items.get(mid_or_list, [])
                           ^^^^^^^^^^^
NameError: name 'mid_or_list' is not defined
  members_current.csv: missing
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0064.txt: missing
  letters/M0665.txt: missing
  letters/M1375.txt: missing
  letters/M1451.txt: missing
  letters/M2656.txt: missing
  letters/M2858.txt: missing
  letters/M3197.txt: missing
  letters/M4167.txt: missing
  letters/M4422.txt: missing
  letters/M4608.txt: missing
  letters/M5322.txt: missing
  letters/M6356.txt: missing
  letters/M7538.txt: missing
  letters/M8405.txt: missing
  letters/M9078.txt: missing
  letters/M9670.txt: missing
  letters/M9875.txt: missing
  journal.csv: missing
  trial_balance.csv: missing
  closing.json: missing or not valid JSON
  pain008.xml: missing
  collections.csv: missing
  event_participants.csv: missing
  events_summary.csv: missing
  report.json: missing or not valid JSON
  privacy_log.csv: missing
SET ds66: NOT OK (0.000) wrong outputs: members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv, fees.csv, allocations.csv, unmatched.csv, credits.csv, owed.csv, open_items.csv, reminders.csv, letters, journal.csv, trial_balance.csv, closing.json, pain008.xml, collections.csv, event_participants.csv, events_summary.csv, report.json, privacy_log.csv, privacy
  run.sh exit code 1: Traceback (most recent call last):
  File "/work/repo/club_admin.py", line 1047, in <module>
    main()
    ~~~~^^
  File "/work/repo/club_admin.py", line 322, in main
    run_batch(env_input, env_output)
    ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 420, in run_batch
    all_allocations, unmatched, credits = process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files)
                                          ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/work/repo/club_admin.py", line 573, in process_payments
    mid_or_list, rule_label = result
    ^^^^^^^^^^^^^^^^^^^^^^^
ValueError: too many values to unpack (expected 2)
  members_current.csv: missing
  duplicates.csv: missing
  rejected_changes.csv: missing
  audit.csv: missing
  fees.csv: missing
  allocations.csv: missing
  unmatched.csv: missing
  credits.csv: missing
  owed.csv: missing
  open_items.csv: missing
  reminders.csv: missing
  letters/M0385.txt: missing
  letters/M1139.txt: missing
  letters/M1140.txt: missing
  letters/M1146.txt: missing
  letters/M1560.txt: missing
  letters/M1628.txt: missing
  letters/M1879.txt: missing
  letters/M2739.txt: missing
  letters/M2861.txt: missing
  letters/M2992.txt: missing
  letters/M3299.txt: missing
  letters/M4478.txt: missing
  letters/M4818.txt: missing
  letters/M5176.txt: missing
  letters/M5218.txt: missing
  letters/M5272.txt: missing
  letters/M5444.txt: missing
  letters/M6084.txt: missing
  letters/M6336.txt: missing
  letters/M6916.txt: missing
  letters/M6982.txt: missing
  letters/M7503.txt: missing
  letters/M7510.txt: missing
  letters/M7677.txt: missing
  letters/M7751.txt: missing
  letters/M7836.txt: missing
  letters/M8562.txt: missing
  letters/M8770.txt: missing
  letters/M9537.txt: missing
  letters/M9900.txt: missing
  journal.csv: missing
  trial_balance.csv: missing
  closing.json: missing or not valid JSON
  pain008.xml: missing
  collections.csv: missing
  event_participants.csv: missing
  events_summary.csv: missing
  report.json: missing or not valid JSON
  privacy_log.csv: missing
  privacy/M1932.json: missing
  privacy/M2739.json: missing
  privacy/M7836.json: missing
ACCEPTANCE exact=0 of=3 mean=0.0152

```
