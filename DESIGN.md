# Design Document - Club Administration System

## Architecture Overview

The club administration system is organized as a Python package `club_admin/` with the following structure:

```
run.sh                          # Entry point (bash script)
club_admin/
  __init__.py                   # Package init
  data_types.py                 # Shared data types (dataclasses)
  config.py                     # Configuration loading and normalization
  io.py                         # Input/output utilities
  members.py                    # Member management (changes, duplicates)
  fees.py                       # Fee computation
  main.py                       # Main orchestration
tests/
  __init__.py
  test_contracts.py             # Contract tests (function signatures)
  run_all.py                    # Test runner
```

## Modules and Functions

### club_admin.data_types (Shared Data Types)
- `Member` - member record (13 fields)
- `Change` - change request (5 fields)
- `FeeRecord` - fee computation result (9 fields)
- `Duplicate` - duplicate pair (3 fields)
- `RejectedChange` - rejected change (4 fields)
- `AuditEntry` - audit log entry (6 fields)
- `Config` - configuration (9 fields)
- `Discount` - discount record (3 fields)
- `OpenItem`, `Allocation`, `UnmatchedPayment`, `Credit`, `Reminder`, `Collection`, `EventParticipant`, `EventSummary`, `JournalEntry`, `TrialBalance`, `PrivacyLog`, `Report`

### club_admin.config (Configuration)
- `load_config(input_dir: str) -> Config` - loads config.json
- `normalize_name(text: str) -> str` - R-11 normalization

### club_admin.io (I/O Utilities)
- `read_csv_optional(input_dir, filename) -> List[Dict]` - optional CSV reader
- `read_csv_required(input_dir, filename) -> List[Dict]` - required CSV reader (exit 2 if missing)
- `read_members(rows) -> List[Member]` - parse members
- `read_changes(rows) -> List[Change]` - parse changes
- `read_discounts(rows) -> List[Discount]` - parse discounts
- `write_csv(output_dir, filename, headers, rows)` - CSV writer
- `write_json(output_dir, filename, data)` - JSON writer
- `write_text(output_dir, filename, content)` - text writer

### club_admin.members (Member Management)
- `apply_changes(members, changes, today) -> (members, rejected, audit)` - R-10
- `detect_duplicates(members) -> List[Duplicate]` - R-12
- `anonymise_deleted(members, deleted_ids) -> List[Member]` - R-91
- `process_members(members, changes, today) -> (current, rejected, audit, duplicates)` - full pipeline
- `levenshtein_distance(s1, s2) -> int` - helper for R-12

**Tickets:**
- T02: `apply_changes` - apply member changes
- T03: `members_current` (in main.py) - produce F-01
- T04: `detect_duplicates` - find duplicate members

### club_admin.fees (Fee Computation)
- `round_half_up(value) -> str` - R-01 rounding (utility, already implemented)
- `determine_fee_class_at_date(member, date) -> str` - R-20
- `member_owes_half(member, half, year) -> bool` - R-21
- `compute_fees(members, config_fees, year, discounts, family_cap) -> List[FeeRecord]` - R-20 to R-23

**Tickets:**
- T05: `determine_fee_class_at_date`, `member_owes_half` - fee class and half-year
- T06: `compute_fees` - discounts and family cap

### club_admin.main (Main Orchestration)
- `run_batch(input_dir, output_dir)` - batch mode with independent try/except per output
- `serve(input_dir, port)` - HTTP serve mode
- `main()` - CLI entry point

## Output Files (Small Version: sections 1-4)

| File | Ticket | Description |
|------|--------|-------------|
| members_current.csv (F-01) | T03 | Current member list |
| duplicates.csv (F-02) | T04 | Duplicate pairs |
| rejected_changes.csv (F-03) | T02 | Rejected changes |
| audit.csv (F-04) | T02 | Audit log |
| fees.csv (F-10) | T06 | Fee records |

## Processing Order (Small Version)

1. Load config.json
2. Read members.csv, member_changes.csv, discounts.csv
3. Apply member changes (members.py - T02)
4. Detect duplicates (members.py - T04)
5. Compute fees (fees.py - T05, T06)
6. Write all output files (each in independent try/except)

## Error Handling

Each output file is written in its own try/except block. If a step fails (including NotImplementedError), it prints a warning to stderr and continues with other outputs. Missing optional files are treated as empty data. Missing required files cause exit code 2.

## Stub Status

All business logic functions in `members.py` and `fees.py` contain `raise NotImplementedError` stubs. The `run.sh examples <out>` command exits with code 0, producing empty output files (headers only) for all outputs while stubs are in place.

## Rules Implemented

- R-01: Half-up rounding with Decimal (utility function)
- R-02: Sorting by member_id, then date
- R-03: ID comparison (numeric for digit-only, text otherwise)
- R-10: Change application (stub)
- R-11: Name normalization
- R-12: Duplicate detection (stub)
- R-13: Audit logging (stub)
- R-20: Fee class determination (stub)
- R-21: Half-year fee computation (stub)
- R-22: Discounts (stub)
- R-23: Family cap (stub)
