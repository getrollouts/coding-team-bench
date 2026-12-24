# Club Administration - Design Document

## Overview

This is the club administration system for a sports club, implementing the **medium version**
(sections 1-6 and 8 of CLIENT_SPEC.md: members, audit, fees, open items, payments from CSV
and CAMT, returns, reminders and letters).

## Architecture

### Entry Point

- `run.sh`: Shell script entry point
  - `bash run.sh <input_dir> <output_dir>`: Batch run
  - `bash run.sh serve <input_dir> <port>`: HTTP server mode

### Package Structure

```
clubadmin/
├── __init__.py          # Package init
├── __main__.py          # python -m clubadmin support
├── data_types.py        # Shared data types (dataclasses)
├── input_reading.py     # Reading all input files
├── pipeline.py          # Main flow, orchestrates modules
├── members.py           # Member changes, anonymization, name normalization, duplicate detection
├── audit.py             # Audit log writing
├── duplicates.py        # Duplicate detection
├── fees.py              # Fee computation
├── open_items.py        # Open items management
├── bank.py              # Bank line reading (CSV and CAMT)
├── matching.py          # Payment matching (R-40 to R-45)
├── allocation.py        # Payment allocation, credits
├── returns.py           # Returns handling (R-48)
└── reminders.py         # Reminders and letter generation
```

### Data Types (data_types.py)

| Type | Description | Used By |
|------|-------------|--------|
| `Config` | Parsed config.json | All modules |
| `Member` | Club member | members, fees, matching |
| `Change` | Member change record | members |
| `Fee` | Computed fee | fees, open_items |
| `OpenItem` | Outstanding item | open_items, matching, allocation |
| `Allocation` | Payment allocation | allocation, returns |
| `Credit` | Member credit | allocation, returns |
| `Reminder` | Reminder record | reminders |
| `JournalEntry` | Bookkeeping entry | (T10) |
| `BankLine` | Bank line (CSV or CAMT) | bank, matching, allocation |
| `MatchResult` | Payment match result | matching, allocation |
| `EventParticipant` | Event participant | (T10) |
| `EventSummary` | Event summary | (T10) |
| `PrivacyRequest` | Privacy request | (T10) |
| `Mandate` | SEPA mandate | (T10) |
| `Expense` | Expense receipt | (T10) |
| `Event` | Event record | (T10) |
| `Registration` | Event registration | (T10) |

### Processing Order (Section 2.2 of CLIENT_SPEC.md)

1. **Apply member changes** (T02) → F-01, F-03, F-04
2. **Members current + duplicates** (T03) → F-01, F-02
3. **Compute fees** (T04) → F-10
4. **Create open items** (T05) → (internal)
5. **Read bank lines** (T06) → (internal)
6. **Match payments** (T07) → (internal)
7. **Allocate, credits, returns** (T08) → F-20, F-21, F-22, F-23, F-24
8. **Reminders** (T09) → F-40, F-41

### Module Responsibilities

#### T01: Project skeleton (ARCHITECT)
- Created by this ticket
- `run.sh`, package layout, `data_types.py`, `input_reading.py`, `pipeline.py`
- Contract tests: `tests/test_contracts.py`
- Test runner: `tests/run_all.py`

#### T02: Member changes and audit log
- `clubadmin/members.py`: `apply_member_changes()`, `anonymize_member()`
- `clubadmin/audit.py`: `write_audit()`
- Implements: R-10, R-13, R-91
- Outputs: F-03 (rejected_changes.csv), F-04 (audit.csv)

#### T03: Members current and duplicate detection
- `clubadmin/members.py`: `normalize_name()`
- `clubadmin/duplicates.py`: `find_duplicates()`
- Implements: R-11, R-12
- Outputs: F-01 (members_current.csv), F-02 (duplicates.csv)

#### T04: Fee computation
- `clubadmin/fees.py`: `compute_fees()`
- Implements: R-20, R-21, R-22, R-23
- Outputs: F-10 (fees.csv)

#### T05: Open items management
- `clubadmin/open_items.py`: `create_open_items()`
- Implements: R-30
- Outputs: (internal, feeds into later steps)

#### T06: Bank line reading
- `clubadmin/bank.py`: `read_bank_csv()`, `read_camt_xml()`, `merge_bank_lines()`
- Outputs: (internal)

#### T07: Payment matching
- `clubadmin/matching.py`: `match_payments()`
- Implements: R-40, R-41, R-42, R-43, R-44, R-45
- Outputs: (internal)

#### T08: Payment allocation, credits, returns
- `clubadmin/allocation.py`: `allocate_payments()`
- `clubadmin/returns.py`: `process_returns()`
- Implements: R-46, R-47, R-48
- Outputs: F-20, F-21, F-22, F-23, F-24

#### T09: Reminders
- `clubadmin/reminders.py`: `compute_reminders()`, `write_reminder_letters()`
- Implements: R-60, R-61, R-62, R-63
- Outputs: F-40, F-41

## Error Handling

Each step in the pipeline is wrapped in its own try/except. If a step raises `NotImplementedError`
or any other exception:
- A warning is printed to stderr
- The step's outputs are not written
- All other steps continue normally
- `bash run.sh examples <out>` exits with code 0

## Testing

### Contract Tests (test_contracts.py)
- Runs on every module, checks that all planned public functions exist
- Must pass with the skeleton (functions raise NotImplementedError)

### Integration Tests (run_all.py)
- Runs all tests/test_*.py files
- Reports PASS/FAIL per test
- Final line: `RESULT passed=<n> failed=<m>`
- Exit code 1 if anything failed

### Acceptance Tests (acceptance/run_acceptance.py)
- Runs `bash run.sh acceptance/<set>/input <tmp>` and compares outputs
- Not to be modified
