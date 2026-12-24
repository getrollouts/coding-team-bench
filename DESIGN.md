# Club Administration - Design Document

## Overview

This is the club administration system for a sports club. The program processes member data, computes fees, handles payments, and generates various reports.

## Architecture

### Project Structure

```
├── run.sh                          # Entry point (bash wrapper)
├── clubadmin/                      # Main package
│   ├── __init__.py                 # Package init
│   ├── __main__.py                 # CLI entry point
│   ├── data_types.py               # Shared data types (dataclasses)
│   ├── input_reader.py             # Input file reading
│   ├── members.py                  # Member processing (T02-T04)
│   └── fees.py                     # Fee computation (T05-T06)
├── tests/
│   ├── __init__.py
│   ├── run_all.py                  # Test runner
│   └── contract_tests.py           # Contract validation tests
├── examples/                       # Example input data
├── acceptance/                     # Acceptance test data
├── TASK.md                         # Task specification
├── CLIENT_SPEC.md                  # Binding specification
├── BRIEF.md                        # Client letter
├── backlog.json                    # Development backlog
└── DESIGN.md                       # This file
```

### Modules

#### `clubadmin/data_types.py`
Shared data types used across modules:
- `Member` - Club member record
- `MemberChange` - Change to a member record
- `FeeRecord` - Fee computation result
- `DuplicateRecord` - Duplicate pair
- `RejectedChange` - Rejected change record
- `AuditEntry` - Audit log entry
- `Config` - Program configuration
- `DiscountRecord` - Discount record
- `normalize_text()` - Text normalization per R-11
- `levenshtein_distance()` - Levenshtein distance calculation

#### `clubadmin/input_reader.py`
Input file reading infrastructure:
- `read_config()` - Read config.json
- `read_members()` - Read members.csv
- `read_member_changes()` - Read member_changes.csv
- `read_discounts()` - Read discounts.csv
- `read_optional_csv()` - Read any optional CSV
- `write_csv()` - Write CSV output

#### `clubadmin/members.py`
Member processing (implements T02, T03, T04):
- `apply_changes()` - Apply member changes, produce rejected/audit (T02, R-10, R-13)
- `produce_members_current()` - Produce members_current.csv (T03, R-10, R-11, R-91)
- `detect_duplicates()` - Detect duplicate members (T04, R-11, R-12)

#### `clubadmin/fees.py`
Fee computation (implements T05, T06):
- `compute_fee_class()` - Determine fee class per R-20
- `compute_fees()` - Compute all fees (T05, T06, R-01, R-20, R-21, R-22, R-23)
- `round_amount()` - Round per R-01

#### `clubadmin/__main__.py`
Main flow that orchestrates the processing:
1. Read config
2. Read members
3. Read member changes
4. Read discounts
5. Apply member changes → rejected_changes.csv, audit.csv
6. Produce members_current.csv
7. Detect duplicates → duplicates.csv
8. Compute fees → fees.csv

Each step is wrapped in try/except so failures in one step don't prevent other outputs from being written.

## Tickets

| Ticket | Title | Module | Rules | Outputs |
|--------|-------|--------|-------|---------|
| T01 | Project skeleton | infrastructure | R-01, R-02, R-03 | run.sh, package structure |
| T02 | Apply member changes | members.py | R-10, R-13 | F-03, F-04 |
| T03 | Produce members_current.csv | members.py | R-10, R-11, R-91 | F-01 |
| T04 | Detect duplicates | members.py | R-11, R-12 | F-02 |
| T05 | Compute fee classes | fees.py | R-01, R-20, R-21 | (intermediate) |
| T06 | Apply discounts, family cap | fees.py | R-01, R-22, R-23 | F-10 |

## Data Flow

```
members.csv ──┐
member_changes.csv ──┐
config.json ───┐     │
discounts.csv ─┘     │
                     ▼
            apply_changes() ──→ rejected_changes.csv (F-03)
                              ──→ audit.csv (F-04)
                              ──→ members_current.csv (F-01)
                     ▼
            detect_duplicates() ──→ duplicates.csv (F-02)
                     ▼
            compute_fees() ──→ fees.csv (F-10)
```

## Output Files (Small Version)

| File | Description | Rules |
|------|-------------|-------|
| members_current.csv | Members with applied changes | R-10, R-11, R-91 |
| duplicates.csv | Duplicate member pairs | R-11, R-12 |
| rejected_changes.csv | Rejected changes | R-10 |
| audit.csv | Audit log of changes | R-13 |
| fees.csv | Computed fees | R-01, R-20, R-21, R-22, R-23 |

## Error Handling

- Missing required files (config.json, members.csv): exit code 2
- Missing optional files: treated as "no data"
- NotImplementedError: step is skipped, empty output file written, warning to stderr
- Any other exception: warning to stderr, empty output file written
- `bash run.sh examples <out>` always exits with code 0

## Rounding (R-01)

All computed amounts are rounded to 2 decimal places using half-up rounding
(0.005 → 0.01) at the moment they are computed, using Python's `decimal` module.

## Sorting (R-02)

Unless specified otherwise, rows are sorted by member_id ascending, then by
date ascending, then by other columns as written in the header.

## IDs (R-03)

Member ids have the form M followed by four digits. Numeric ids are compared
as numbers, text ids as text.

## Text Normalization (R-11)

For comparisons: lowercase, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
every character except a-z replaced by space, spaces collapsed.
