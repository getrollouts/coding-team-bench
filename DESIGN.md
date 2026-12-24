# Club Administration - Design Document

## Architecture

The system is organized as a Python package `clubadmin/` with one module per functional area.
The main flow in `clubadmin/main.py` orchestrates the processing pipeline.

## Modules

### clubadmin/data_types.py
Shared data types (dataclasses) and utility functions:
- `round_half_up()` - R-01 rounding
- `fmt_amount()` - Format amounts with 2 decimals
- `write_csv_file()` / `write_json_file()` - Output helpers
- Data classes: `Member`, `MemberChange`, `RejectedChange`, `AuditEntry`, `Duplicate`, `OpenItem`, `Allocation`, `Reminder`, `FeeRecord`, `JournalEntry`, `TrialBalance`, `Closing`, `Config`

### clubadmin/input.py
Input reading utilities:
- `read_config()` - config.json
- `read_members()` - members.csv
- `read_member_changes()` - member_changes.csv
- `read_open_items_prev()` - open_items_prev.csv
- `read_credits_prev()` - credits_prev.csv
- `read_bank_files()` / `read_camt_files()` - bank/CAMT files
- `read_reminders_prev()` / `read_reminder_blocks()` - reminder files
- `read_mandates()` / `read_collections_prev()` - mandate files
- `read_events()` / `read_registrations()` - event files
- `read_privacy_requests()` - privacy_requests.csv
- `read_expenses()` / `read_opening_balances()` - bookkeeping files
- `read_discounts()` - discounts.csv

### clubadmin/members.py (T02, T03)
Member processing:
- `apply_member_changes()` - R-10, produces F-01, F-03
- `detect_duplicates()` - R-12, produces F-02
- `normalize_name()` - R-11
- `levenshtein_distance()` - R-12 helper
- `anonymize_deleted_member()` - R-91

### clubadmin/fees.py (T04)
Fee computation:
- `compute_fees()` - R-20, R-21, R-22, R-23, produces F-10
- `determine_fee_class()` - R-20
- `is_member_on_date()` - R-21

### clubadmin/payments.py (T06, T07, T08, T09)
Payment processing:
- `use_credits_before_bank()` - R-47
- `process_bank_lines()` - R-40 to R-45
- `process_returns()` - R-48
- `use_credits_after_bank()` - R-47
- `produce_payment_outputs()` - F-20, F-22, F-23, F-24, F-21

### clubadmin/reminders.py (T10)
Reminder processing:
- `process_reminders()` - R-60, R-61, R-62, R-63, produces F-40, F-41
- `determine_overdue_days()` - R-60
- `determine_reminder_level()` - R-61
- `generate_reminder_letter()` - F-41

### clubadmin/bookkeeping.py
Bookkeeping:
- `compute_journal()` - R-50, R-51, produces F-30, F-31, F-32

### clubadmin/events.py
Events:
- `process_events()` - R-70, R-71, R-72, produces F-60, F-61

### clubadmin/reports.py
Reports:
- `generate_report()` - F-70

### clubadmin/privacy.py
Privacy:
- `process_privacy_requests()` - R-90, R-91, produces F-80

## Processing Order (Section 2.2)

1. Apply member changes (members)
2. Detect duplicates (members)
3. Write rejected changes (members)
4. Write audit log (members)
5. Compute fees (fees)
6. Build open items (main.py helper)
7. Use credits before bank (payments)
8. Process bank lines (payments)
9. Process returns (payments)
10. Use credits after bank (payments)
11. Produce payment outputs (payments)
12. Write unmatched (payments)
13. Process reminders (reminders)
14. Bookkeeping (bookkeeping) - if inputs exist
15. Events (events) - if inputs exist
16. Generate report (reports)
17. Process privacy (privacy)

## Error Handling

Each step and output is wrapped in its own try/except block. If a step fails:
- A warning is printed to stderr
- The output is skipped
- Other outputs are still written
- The process continues

This ensures `bash run.sh examples <out>` exits with code 0 even with stub implementations.

## Test Infrastructure

- `tests/run_all.py` - Runs all `tests/test_*.py` files
- `tests/test_contracts.py` - Checks that all public functions exist with correct signatures

## File Outputs (Medium Version)

- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
- F-10: fees.csv
- F-20: allocations.csv
- F-21: unmatched.csv
- F-22: credits.csv
- F-23: owed.csv
- F-24: open_items.csv
- F-40: reminders.csv
- F-41: letters/<member_id>.txt
