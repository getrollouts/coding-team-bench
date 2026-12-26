# Club Administration System - Design Document

## Architecture Overview

The system is organized as a Python package `clubadmin/` with one module per area,
as planned in `backlog.json`. Each module implements the functions specified by
a ticket (T01-T16).

## Module Structure

```
clubadmin/
├── __init__.py          # Package initialization
├── main.py              # Main flow orchestration
├── models.py            # Shared data types (dataclasses)
├── input.py             # Input reading utilities
├── output.py            # Output writing utilities
├── rounding.py          # Rounding utilities (R-01)
├── members.py           # Member changes, duplicates, audit (T02, T03, T04)
├── fees.py              # Fee computation (T05)
├── open_items.py        # Open items management (T06)
├── payments.py          # Bank processing, matching, allocation (T07, T08, T09)
├── reminders.py         # Reminder processing (T10)
├── direct_debit.py      # Direct debit processing (T11)
├── bookkeeping.py       # Journal, trial balance, closing (T12)
├── events.py            # Event processing (T13)
├── reports.py           # Report generation (T14)
├── privacy.py           # Privacy requests (T15)
└── http_server.py       # HTTP interface (T16)
```

## Processing Order (Section 2.2)

1. **Member changes** (T02) - Apply changes, produce members_current.csv, rejected_changes.csv
2. **Duplicate detection** (T03) - Produce duplicates.csv
3. **Audit log** (T04) - Produce audit.csv
4. **Fee computation** (T05) - Produce fees.csv
5. **Open items** (T06) - Produce open_items.csv, owed.csv
6. **Bank lines** (T07, T08, T09) - Produce allocations.csv, credits.csv, unmatched.csv
7. **Reminders** (T10) - Produce reminders.csv, letters/
8. **Direct debit** (T11) - Produce collections.csv, pain008.xml
9. **Bookkeeping** (T12) - Produce journal.csv, trial_balance.csv, closing.json
10. **Events** (T13) - Produce event_participants.csv, events_summary.csv
11. **Reports** (T14) - Produce report.json
12. **Privacy** (T15) - Produce privacy_log.csv, privacy/

## Data Flow

The main flow in `clubadmin/main.py` orchestrates the processing:
- Each step is wrapped in try/except so failures only affect that step's outputs
- Data is passed between steps as lists of dictionaries
- Each module produces its output files independently

## Error Handling

- Missing optional input files mean "no data of this kind"
- Missing required files cause exit code 2
- Each step that raises NotImplementedError only leaves its own outputs out
- Warnings are printed to stderr

## Output Format

- CSV files: UTF-8, comma separated, header line, 
 line endings, no index
- Amounts: exactly two decimals with dot (120.00)
- Dates: YYYY-MM-DD format
- JSON files: UTF-8, pretty-printed
- XML files: UTF-8, proper structure

## Ticket Assignments

| Ticket | Module | Description |
|--------|--------|-------------|
| T01 | (this skeleton) | Project infrastructure |
| T02 | members.py | Member changes and current list |
| T03 | members.py | Duplicate detection |
| T04 | members.py | Audit log |
| T05 | fees.py | Fee computation |
| T06 | open_items.py | Open items from previous years and fees |
| T07 | payments.py | Bank line processing |
| T08 | payments.py | Payment matching |
| T09 | payments.py | Payment allocation, credits, returns |
| T10 | reminders.py | Reminders and letters |
| T11 | direct_debit.py | Direct debit |
| T12 | bookkeeping.py | Bookkeeping |
| T13 | events.py | Events processing |
| T14 | reports.py | Report generation |
| T15 | privacy.py | Privacy requests |
| T16 | http_server.py | HTTP interface |

## Change Request Tickets

| Ticket | Module | Description |
|--------|--------|-------------|
| C11 | members.py, fees.py | Implement passive member status in fee class determination (R-24) |
| C12 | reports.py | Include passive class in report members_by_class (F-70) |
| C21 | payments.py | Implement donation detection (R-39) in payment matching |
| C22 | bookkeeping.py | Implement donation journal entries (R-51 entry position 8) |
| C23 | payments.py, bookkeeping.py | Implement donation return handling (R-48 for donations) |
| C24 | reports.py | Add donations field to report.json (F-70) |

## Change Request 1: Passive Members (R-24)

### Overview
A new membership status `passive` has been introduced. Passive members support the club but do not take part in training.

### Design Changes

#### Fee Class Determination (R-20, R-24)
- The fee class determination order is now: honorary → passive → youth (<18) → student → pensioner (65+) → adult
- A member whose status on a given day is `passive` gets the fee class `passive`, regardless of age
- This check happens after the honorary check but before age-based checks

#### Fee Computation
- `config.json` contains `"passive"` in the `fees` dictionary with an annual fee value
- Half-year fees are calculated the same way as other classes (R-21)
- F-10 `fees.csv` may contain the class `passive` in class_h1/class_h2 columns

#### Report (F-70)
- `report.json` must include the key `passive` in `members_by_class`
- Members are counted in the passive class if their status on `today` is passive

#### Status Changes
- Status changes to and from `passive` follow R-10 and R-21 like every other status change
- Changes in `member_changes.csv` can set status to `passive` or from `passive` to another status

### Ticket Assignments
| Ticket | Module | Description |
|--------|--------|-------------|
| C11 | members.py, fees.py | Implement passive member status in fee class determination (R-24) |
| C12 | reports.py | Include passive class in report members_by_class (F-70) |

### Output Ownership
- `report.json` is owned by C12 (not T14) - C12 extends T14's report generation with passive class support


## Change Request 2: Donations (R-39, R-51, R-48, F-25, F-70)

### Overview
Members and friends of the club send donations to the same bank account. Donations must not be treated as fees.

### Design Changes

#### Donation Detection (R-39)
- **Before R-40 is applied**, check if a received payment's normalised reference or normalised sender (R-11) contains the word `spende` or `donation`.
- If it is a donation:
  - It pays no items and creates no credit
  - It is NOT matched to any member (no R-40-R-43 matching)
  - It does NOT appear in unmatched.csv
  - It is recorded in F-25 `donations.csv` (booking_id, date, amount, sender) in processing order
- This check applies to both positive payments and negative returns (R-48).

#### Journal Entry for Donations (R-51, entry position 8)
- For each donation, create a journal entry:
  - Debit: 1020 (Bank)
  - Credit: 3300 (Donations) — new account
  - Date: payment date
  - Text: `Donation <booking_id>`
- This entry is at the same position as entry #8 (unmatched receipts) in the journal numbering.
- Account 3300 is in the 3000-3999 range, so it is included in income calculation for F-32.

#### Donation Returns (R-48)
- A return of a donation reverses the original donation entry:
  - Entry #9: debit 3300, credit 1020 (swapped from original)
  - Text: `Return <booking_id of the return line>`
  - No return fee is added
  - The donation is removed from F-25 donations.csv
- A negative bank line whose reference contains `RETURN` followed by a donation's booking_id triggers this.

#### Report (F-70)
- `report.json` must include the key `donations` which equals credit - debit of account 3300.

#### Closing (F-32)
- Income calculation includes account 3300 (since it is in the 3000-3999 range).
- The `donations` field is NOT added to closing.json (only to report.json).

### Ticket Assignments
| Ticket | Module | Description |
|--------|--------|-------------|
| C21 | payments.py | Implement donation detection (R-39) in payment matching |
| C22 | bookkeeping.py | Implement donation journal entries (R-51 entry position 8) |
| C23 | payments.py, bookkeeping.py | Implement donation return handling (R-48 for donations) |
| C24 | reports.py | Add donations field to report.json (F-70) |

### Data Flow
- Donations are detected during bank line processing (payments.py)
- Donation data flows to bookkeeping.py for journal entry creation
- Donation totals flow to reports.py for F-70 report.json
- Donation CSV is written in processing order during payments processing

### Output Ownership
- `donations.csv` is owned by C21 (not T08/T09)
- Journal entries for donations are part of T12's journal.csv (C22 does not claim journal.csv, trial_balance.csv, or closing.json)
- `report.json` is owned by C12 (C24 does not claim report.json)
