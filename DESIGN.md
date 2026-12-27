# Club Administration System - Design Document

## Architecture

The system follows a modular architecture where each module corresponds to a ticket in backlog.json.

### Package Structure

```
clubadmin/
  __init__.py          # Package marker
  types.py             # Shared data types (dataclasses)
  input_reader.py      # Input file reading utilities
  output_writer.py     # Output file writing utilities
  main.py              # Main orchestration flow
  members.py           # T02, T03, T04 - Member changes, duplicates, audit
  fees.py              # T05 - Fee computation
  open_items.py        # T06 - Open items management
  payments.py          # T07, T08, T09, T10 - Bank processing, matching, allocation
  reminders.py         # T11 - Reminder processing
  direct_debit.py      # T12 - SEPA direct debit
  bookkeeping.py       # T13 - Double-entry bookkeeping
  events.py            # T14 - Event management
  privacy.py           # T15 - Privacy requests
  report.py            # T16 - Yearly report
  server.py            # T17 - HTTP interface
```

### Data Flow

1. **Input Reading** (`input_reader.py`): Reads all input files from the input directory
2. **Member Processing** (`members.py`): Applies changes, detects duplicates, generates audit log
3. **Fee Computation** (`fees.py`): Computes fees based on member status and family rules
4. **Open Items** (`open_items.py`): Creates open items from fees and previous items
5. **Payments** (`payments.py`): Reads bank data, matches payments, allocates to open items
6. **Reminders** (`reminders.py`): Processes overdue payments and generates reminder letters
7. **Direct Debit** (`direct_debit.py`): Generates SEPA direct debit file
8. **Bookkeeping** (`bookkeeping.py`): Creates journal entries and financial statements
9. **Events** (`events.py`): Processes event registrations
10. **Privacy** (`privacy.py`): Handles access and deletion requests
11. **Report** (`report.py`): Generates yearly summary report

### Processing Order (per section 2.2 of CLIENT_SPEC.md)

1. Apply member changes (T02)
2. Compute fees (T05)
3. Create open items (T06)
4. Use previous credits (R-47)
5. Process bank lines and returns (T07-T10)
6. Use credits again (R-47)
7. Reminders (T11)
8. Direct debit (T12)
9. Bookkeeping (T13)
10. Privacy requests (T15)
11. Report (T16)

### Key Design Decisions

- **Separation of concerns**: Each module handles one area of business logic
- **Fail-safe execution**: Each step is wrapped in try/except to allow partial output
- **Dataclasses**: All data structures use dataclasses for clarity and type safety
- **Standard library only**: No external dependencies beyond pandas and duckdb
- **UTF-8 encoding**: All files use UTF-8 encoding
- **CSV format**: All CSV outputs use comma separation, \n line endings, no index

### Module Responsibilities

| Module | Tickets | Functions |
|--------|---------|----------|
| members.py | T02, T03, T04 | apply_member_changes, detect_duplicates, normalize_name, levenshtein_distance, generate_audit_entries |
| fees.py | T05 | compute_fees, get_fee_class |
| open_items.py | T06 | create_open_items |
| payments.py | T07, T08, T09, T10 | read_and_merge_bank_lines, match_payment, allocate_payments, process_returns |
| reminders.py | T11 | process_reminders, generate_letter |
| direct_debit.py | T12 | process_direct_debit |
| bookkeeping.py | T13 | create_journal |
| events.py | T14 | process_events |
| privacy.py | T15 | process_privacy_requests |
| report.py | T16 | generate_report |
| server.py | T17 | run_server, ClubHandler |

### Output Files

| File | Module | Ticket |
|------|--------|--------|
| members_current.csv | members.py | T02 (F-01) |
| duplicates.csv | members.py | T03 (F-02) |
| rejected_changes.csv | members.py | T02 (F-03) |
| audit.csv | members.py | T04 (F-04) |
| fees.csv | fees.py | C12 (F-10) |
| open_items.csv | open_items.py | T06 (F-24) |
| allocations.csv | payments.py | T09 (F-20) |
| unmatched.csv | payments.py | T09 (F-21) |
| credits.csv | payments.py | T09 (F-22) |
| owed.csv | payments.py | T09 (F-23) |
| reminders.csv | reminders.py | T11 (F-40) |
| letters/*.txt | reminders.py | T11 (F-41) |
| pain008.xml | direct_debit.py | T12 (F-50) |
| collections.csv | direct_debit.py | T12 (F-51) |
| journal.csv | bookkeeping.py | T13 (F-30) |
| trial_balance.csv | bookkeeping.py | T13 (F-31) |
| closing.json | bookkeeping.py | T13 (F-32) |
| event_participants.csv | events.py | T14 (F-60) |
| events_summary.csv | events.py | T14 (F-61) |
| privacy_log.csv | privacy.py | T15 (F-80) |
| privacy/*.json | privacy.py | T15 (R-90) |
| report.json | report.py | C23 (F-70) |

### Change Request 1: Passive Members

Tickets C11, C12, C13 add support for the new `passive` membership status:

- **C11**: Updates `get_fee_class()` in fees.py to check for `passive` status after `honorary` (R-20, R-24). A member with status `passive` gets class `passive` regardless of age. R-24: `status` may also be `passive`. A passive member supports the club but does not take part in training.
- **C12**: Updates fee computation in fees.py to use `config['fees']['passive']` for passive members. Passive members can appear in fees.csv and participate in family cap calculations.
- **C13**: Updates report.py to include `passive` in the `members_by_class` dictionary in report.json (F-70).

Status changes to/from `passive` follow the existing R-10 and R-21 rules like every other status.



### Change Request 2: Donations

Tickets C21, C22, C23 add support for donations:

- **C21**: Implements R-39 in `payments.py`. Before R-40 matching, check if a received payment (amount > 0) has normalised reference or normalised sender (R-11) containing the word "spende" or "donation". Such payments are donations - they pay no items and create no credit. Write F-25 `donations.csv` with columns: booking_id, date, amount, sender, in processing order. Donations are excluded from allocation, unmatched, and credit tracking.

- **C22**: Implements R-48 extension for donations in `payments.py` and `bookkeeping.py`. A return (R-48) of a donation reverses the journal entry #8 (debit 1020, credit 3300) of the original donation, with text "Return <booking_id of the return line>" on the return date. No return fee is added. The donation is removed from F-25. In `bookkeeping.py`, add journal entry #8 for donations: debit 1020, credit 3300, payment date, text "Donation <booking_id>". For R-48 returns of donations, create reverse entry #9 (debit 3300, credit 1020) without return fee.

- **C23**: Adds the `donations` key to F-70 `report.json` = credit - debit of account 3300. F-32 `closing.json` income already includes account 3300 since it is in the 3000-3999 range. In `report.py`, compute the donations value from the journal entries (account 3300: credit - debit).

New account 3300 (Donations) is added to the chart of accounts (R-50). Donations are tracked in a new output file `donations.csv` (F-25).
