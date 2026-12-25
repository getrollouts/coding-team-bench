# Design Document

## Architecture Overview

The club administration system is organized as a Python package `club_admin/` with one module per functional area as planned in `backlog.json`.

## Module Structure

```
club_admin/
├── __init__.py          # Package marker
├── main.py              # Main entry point, batch/serve modes, orchestration
├── models.py            # Shared data types (dataclasses for all input/output)
├── io.py                # Input/output utilities (CSV, JSON, XML reading)
├── members.py           # T02/T03: Member changes, duplicate detection
├── events.py            # T06: Event management
├── fees.py              # T05: Fee computation
├── openitems.py         # T07: Open items and credit management
├── payments.py          # T08: Bank payment processing
├── reminders.py         # T09: Reminder letters
├── directdebit.py       # T10: Direct debit (SEPA)
├── bookkeeping.py       # T11: Bookkeeping
├── report.py            # T12: Reports
├── privacy.py           # T13: Privacy requests
└── serve.py             # T14: HTTP interface
```

## Processing Order (Section 2.2 of CLIENT_SPEC.md)

1. **T02** - Apply member changes → F-01, F-03, F-04
2. **T03** - Detect duplicates → F-02
3. **T06** - Process events → F-60, F-61
4. **T05** - Compute fees → F-10
5. **T07** - Create open items → F-24, F-22
6. **T08** - Process payments → F-20, F-21
7. **T09** - Send reminders → F-40, F-41
8. **T10** - Direct debit → F-50, F-51
9. **T11** - Bookkeeping → F-30, F-31, F-32
10. **T12** - Report → F-70
11. **T13** - Privacy requests → F-80, privacy/

## Data Flow

### Input Files (read by `io.py`)
- `config.json` → Config object
- `members.csv` → list[Member]
- `member_changes.csv` → list[MemberChange]
- `open_items_prev.csv` → list[OpenItemPrev]
- `credits_prev.csv` → list[CreditPrev]
- `discounts.csv` → list[Discount]
- `bank_*.csv` → list[BankLine]
- `camt_*.xml` → list[BankLine]
- `expenses.csv` → list[Expense]
- `opening_balances.csv` → list[OpeningBalance]
- `reminders_prev.csv` → list[ReminderPrev]
- `reminder_blocks.csv` → list[ReminderBlock]
- `mandates.csv` → list[Mandate]
- `collections_prev.csv` → list[CollectionPrev]
- `events.csv` → list[Event]
- `registrations.csv` → list[Registration]
- `privacy_requests.csv` → list[PrivacyRequest]

### Output Files (written by `main.py`)
- `members_current.csv` (F-01)
- `duplicates.csv` (F-02)
- `rejected_changes.csv` (F-03)
- `audit.csv` (F-04)
- `fees.csv` (F-10)
- `open_items.csv` (F-24)
- `credits.csv` (F-22)
- `owed.csv` (intermediate)
- `allocations.csv` (F-20)
- `unmatched.csv` (F-21)
- `reminders.csv` (F-40)
- `letters/*.txt` (F-41)
- `pain008.xml` (F-50)
- `collections.csv` (F-51)
- `event_participants.csv` (F-60)
- `events_summary.csv` (F-61)
- `journal.csv` (F-30)
- `trial_balance.csv` (F-31)
- `closing.json` (F-32)
- `report.json` (F-70)
- `privacy_log.csv` (F-80)
- `privacy/*.json` (R-90)

## Error Handling

Each step in the main flow is wrapped in try/except so that:
- NotImplementedError → prints warning to stderr, continues
- Any other exception → prints warning + traceback to stderr, continues
- Each step produces its own outputs independently
- `bash run.sh examples <out>` exits with code 0

## Testing

- `tests/run_all.py` - Runs all test_*.py files
- `tests/test_contracts.py` - Verifies all modules and function signatures exist

## Ticket Assignment

| Ticket | Module | Description | Outputs |
|--------|--------|-------------|---------|
| T01 | main.py, models.py, io.py | Skeleton, infrastructure | (this file) |
| T02 | members.py | Member changes | F-01, F-03, F-04 |
| T03 | members.py | Duplicate detection | F-02 |
| T05 | fees.py | Fee computation | F-10 |
| T06 | events.py | Event management | F-60, F-61 |
| T07 | openitems.py | Open items, credits | F-24, F-22 |
| T08 | payments.py | Bank payments | F-20, F-21 |
| T09 | reminders.py | Reminder letters | F-40, F-41 |
| T10 | directdebit.py | Direct debit | F-50, F-51 |
| T11 | bookkeeping.py | Bookkeeping | F-30, F-31, F-32 |
| T12 | report.py | Reports | F-70 |
| T13 | privacy.py | Privacy requests | F-80, privacy/ |
| T14 | serve.py | HTTP interface | HTTP |
