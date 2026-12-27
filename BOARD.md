# Board

| Ticket | Title | Status | Attempts | Outputs |
|---|---|---|---|---|
| C11 | Update fee class computation (R-20) for passive members | merged | 1 |  |
| C12 | Update fees.csv output (F-10) to include passive class | merged | 1 | fees.csv |
| C13 | Update report.json (F-70) to include passive in members_by_c | merged | 1 | report.json |
| C21 | Detect donations in bank payments (R-39, F-25) | merged | 2 | donations.csv |
| C22 | Handle donation returns and journal entry (R-48, R-51 #8) | open | 0 |  |
| C23 | Add donations to report.json (F-70) and closing.json (F-32) | open | 0 | report.json |
| T01 | Project skeleton and infrastructure | merged | 1 |  |
| T02 | Member changes and current members (F-01, F-03) | merged | 2 | members_current.csv, rejected_changes.csv |
| T03 | Duplicates detection (F-02) | merged | 1 | duplicates.csv |
| T04 | Audit log (F-04) | merged | 1 | audit.csv |
| T05 | Fee computation (F-10) | merged | 3 | fees.csv |
| T06 | Open items (F-24) | merged | 2 |  |
| T07 | Bank input reading (CSV and CAMT.053) | merged | 1 |  |
| T08 | Payment matching (R-40 to R-45) | merged | 2 |  |
| T09 | Payment allocation and credits (R-46, R-47, F-20, F-21, F-22 | merged | 3 | credits.csv, owed.csv |
| T10 | Payment returns (R-48) | split | 3 | allocations.csv, unmatched.csv |
| T10a | Identify and classify return bank lines (R-48 part 1) | split | 5 |  |
| T10aa | Identify return bank lines and extract booking references (R | merged | 21 |  |
| T10ab | Undo allocations and restore open items for known returns (R | merged | 8 |  |
| T10ac | Add return_fee items and handle unmatched returns (R-48 part | merged | 2 |  |
| T10b | Reverse matched payments and write allocations.csv (R-48 par | merged | 1 | allocations.csv |
| T10c | Handle unknown returns and write unmatched.csv (R-48 part 3) | merged | 1 | unmatched.csv |
| T11 | Reminders (R-60 to R-63, F-40, F-41) | merged | 2 | reminders.csv, letters, open_items.csv |
| T12 | Direct debit (R-80 to R-82, F-50, F-51) | merged | 2 | pain008.xml, collections.csv |
| T13 | Bookkeeping (R-50, R-51, F-30, F-31, F-32) | merged | 1 | journal.csv, trial_balance.csv, closing.json |
| T14 | Events (R-70 to R-72, F-60, F-61) | merged | 1 | event_participants.csv, events_summary.csv |
| T15 | Privacy requests (R-90, R-91, F-80) | merged | 1 | privacy_log.csv, privacy |
| T16 | Report (F-70) | merged | 3 | report.json |
| T17 | HTTP interface (Section 13) | open_at_guard | 1 | http |
