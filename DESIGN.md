# Club Administration - Design Document

## Overview
This is the **small version** (scope "S") of the club administration system, implementing sections 1-4 of CLIENT_SPEC.md with outputs F-01 to F-04 and F-10.

## Architecture

```
run.sh                          # Entry point (bash script)
club/
  __init__.py                   # Package marker
  main.py                       # Main flow: reads inputs, calls modules, writes outputs
  data.py                       # Shared data types (dataclasses)
  input.py                      # Input file reading (config, members, changes, discounts)
  members.py                    # Member management: apply changes, detect duplicates
  fees.py                       # Fee computation: class, half-years, discounts, family cap
  output.py                     # Output writing (CSV, JSON, text)
tests/
  run_all.py                    # Test runner
  test_contracts.py             # Contract tests (function signatures)
examples/                       # Example input files
acceptance/                     # Acceptance test data (read-only)
```

## Modules and Functions

### club/data.py - Shared Data Types
- `Member` - dataclass for club members
- `Change` - dataclass for member changes
- `Fee` - dataclass for fee calculations
- `Duplicate` - dataclass for duplicate pairs
- `RejectedChange` - dataclass for rejected changes
- `AuditEntry` - dataclass for audit log entries
- `Config` - dataclass for config.json
- `Discount` - dataclass for discount records

### club/input.py - Input Reading
- `read_config(input_dir) -> Config` - Read config.json
- `read_members(input_dir) -> List[Member]` - Read members.csv
- `read_member_changes(input_dir) -> List[Change]` - Read member_changes.csv (optional)
- `read_discounts(input_dir) -> List[Discount]` - Read discounts.csv (optional)
- `read_optional_csv(input_dir, filename) -> List[Dict]` - Generic optional CSV reader

### club/members.py - Member Management (T02, T03)
- `normalize_name(name: str) -> str` - R-11: Normalize names for comparison
- `levenshtein_distance(s1: str, s2: str) -> int` - Compute edit distance
- `apply_changes(members, changes, today) -> (members, audit, rejected)` - R-10: Apply changes
- `detect_duplicates(members) -> List[Duplicate]` - R-12: Find duplicate members
- `member_to_dict(member) -> dict` - Convert Member to dict
- `dict_to_member(d) -> Member` - Convert dict to Member

### club/fees.py - Fee Computation (T04)
- `round_half_up(value: float) -> float` - R-01: Half-up rounding
- `get_fee_class_for_date(member, date) -> str` - R-20: Determine fee class
- `compute_fees(original_members, updated_members, config, discounts, changes) -> List[Fee]` - R-20 to R-23: Compute all fees

### club/output.py - Output Writing
- `write_csv(filepath, rows, fieldnames)` - Generic CSV writer
- `write_json(filepath, data)` - JSON writer
- `write_text_file(filepath, content)` - Text file writer
- `format_amount(value) -> str` - Format amount with 2 decimals
- `write_members_current(filepath, members)` - F-01
- `write_duplicates(filepath, duplicates)` - F-02
- `write_rejected_changes(filepath, rejected)` - F-03
- `write_audit(filepath, audit_entries)` - F-04
- `write_fees(filepath, fees)` - F-10

### club/main.py - Main Flow
- `run_batch(input_dir, output_dir)` - Execute the full pipeline
- `run_serve(input_dir, port)` - HTTP server (placeholder)
- `main()` - Entry point

## Processing Order (Section 2.2)
For the small version (scope S):
1. Apply member changes (T02) -> F-03, F-04
2. Produce current members list and detect duplicates (T03) -> F-01, F-02
3. Compute fees (T04) -> F-10

## Error Handling
Each output step is wrapped in its own try/except. If a step fails:
- A warning is printed to stderr
- Empty output file(s) are created
- Processing continues with other steps
- Exit code is always 0 for batch runs

## Tickets
| Ticket | Description | Files | Outputs | Depends On |
|--------|-------------|-------|---------|------------|
| T01 | Project skeleton (this ticket) | run.sh, club/*, tests/* | - | - |
| T02 | Apply member changes | club/members.py | rejected_changes.csv, audit.csv | T01 |
| T03 | Current members + duplicates | club/members.py | members_current.csv, duplicates.csv | T02 |
| T04 | Compute fees | club/fees.py | fees.csv | T03 |
