# Club Administration - Design Document

## Architecture Overview

The club administration system is organized as a Python package `club_admin/` with one module per area of responsibility, following the backlog.json ticket plan.

## Module Structure

```
club_admin/
├── __init__.py       # Package init, re-exports main types
├── types.py          # Shared data types (dataclasses)
├── config.py         # Configuration loading
├── io.py             # I/O utilities (CSV, JSON, XML reading/writing)
├── main.py           # Main pipeline orchestrator
├── members.py        # T02: Member changes, current members, duplicates
├── fees.py           # T03: Fee computation
├── open_items.py     # T04: Open items management
├── bank.py           # T05: Bank line parsing (CSV + CAMT)
├── matching.py       # T06: Payment matching rules
├── payments.py       # T07: Payment allocation, credits, returns
├── bookkeeping.py    # T08: Journal, trial balance, closing
├── reminders.py      # T09: Reminders and letter generation
├── direct_debit.py   # T10: Direct debit processing
├── events.py         # T11: Event processing
├── report.py         # T12: Annual report
├── privacy.py        # T13: Privacy requests
└── server.py         # T14: HTTP server
```

## Data Flow

1. **main.py** loads config and all input files into a `data` dict
2. Modules are called in order (matching CLIENT_SPEC.md section 2.2):
   - members → fees → open_items → bank → matching → payments → bookkeeping → reminders → direct_debit → events → report → privacy
3. Each module reads from the `data` dict and writes outputs to files
4. Each step is wrapped in try/except for isolation

## Tickets and Modules

| Ticket | Module | Description | Outputs |
|--------|--------|-------------|---------|
| T01 | (this file) | Project skeleton | run.sh, package, tests |
| T02 | members.py | Member changes, duplicates, audit | F-01, F-02, F-03, F-04 |
| T03 | fees.py | Fee computation | F-10 |
| T04 | open_items.py | Open items | F-24 |
| T05 | bank.py | Bank line parsing | (intermediate data) |
| T06 | matching.py | Payment matching | (intermediate data) |
| T07 | payments.py | Payment allocation | F-20, F-21, F-22, F-23 |
| T08 | bookkeeping.py | Bookkeeping | F-30, F-31, F-32 |
| T09 | reminders.py | Reminders | F-40, F-41 |
| T10 | direct_debit.py | Direct debit | F-50, F-51 |
| T11 | events.py | Events | F-60, F-61 |
| T12 | report.py | Annual report | F-70 |
| T13 | privacy.py | Privacy requests | F-80, privacy/ |
| T14 | server.py | HTTP interface | HTTP endpoints |

## Data Types (types.py)

All data types are defined as dataclasses in `club_admin/types.py`:
- **Member**: Club member record
- **MemberChange**: Change to apply to a member
- **FeeRecord**: Computed fee for a member half-year
- **OpenItem**: An item a member owes
- **BankLine**: A parsed bank transaction
- **Allocation**: Payment allocation to an open item
- **JournalEntry**: A bookkeeping entry
- **ReminderRecord**: A reminder to send
- **CollectionRecord**: A direct debit collection
- **EventParticipant**: Registration status for an event
- **PrivacyLogEntry**: Result of a privacy request

## Shared Utilities

- **R-02 Sorting**: All outputs sorted by member_id ascending, then date ascending, then other columns
- **R-03 Ids**: Member IDs compared as strings; numeric IDs compared as numbers
- **R-01 Rounding**: Half-up rounding to 2 decimals at computation time
- **R-11 Normalisation**: For name comparisons (lowercase, umlauts expanded, etc.)

## Running

```bash
bash run.sh <input_dir> <output_dir>    # Batch run
bash run.sh serve <input_dir> <port>    # HTTP server
python tests/run_all.py                 # Run all tests
```


## Change Request 1: Passive Members (C11-C15)

Change request 1 introduces a new membership status `passive`. The following tickets address this change:

| Ticket | Module | Description | Outputs |
|--------|--------|-------------|--------|
| C11 | fees.py | R-20: Extend fee class to handle passive members (after honorary check, passive status -> class passive) | (none, modifies F-10) |
| C12 | fees.py | R-23: Family cap handling for passive members (passive members count with 0 towards family cap) | (none, modifies F-10) |
| C13 | fees.py | F-10: Include passive class in fees output (passive members get passive fee from config) | (none, modifies F-10) |
| C14 | report.py | F-70: Include passive in members_by_class in report.json | (none, modifies existing report from T12) |
| C15 | events.py | R-71: Handle passive members in event pricing (passive members pay fee_member) | (none, modifies F-60) |

### Design changes

- **Fee class computation (R-20, R-24)**: Extended to check for `passive` status after `honorary`, returning class `passive` regardless of age. R-24 defines the passive member status.
- **Family cap (R-23)**: Passive members are skipped in family cap distribution, counting with 0 (same as honorary).
- **Fees output (F-10)**: May contain the class `passive` with the corresponding fee from config.json.
- **Report (F-70)**: `members_by_class` now includes the key `passive` with a count. C14 handles this update to the existing report generation from T12.
- **Event pricing (R-71)**: Passive members are treated as regular paying members (pay `fee_member`).
- **Status changes (R-10, R-21)**: Status changes to and from `passive` follow the same rules as other status changes.