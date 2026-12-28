# DESIGN.md - Club Administration Small Version (T01)

## Architecture

The program is a Python package `clubadmin/` with separate modules per area.

### Package Structure
```
clubadmin/
  __init__.py          # Shared types
  members.py           # T03: members_current.csv (F-01)
  changes.py           # T02: apply_changes, rejected_changes (F-03)
  duplicates.py        # T04: duplicate detection (F-02)
  audit.py             # T05: audit log (F-04)
  fees.py              # T06: fee computation (F-10)
  io.py                # Input/output helpers (no ticket)
  main.py              # Main flow (no ticket)
```

### Shared Data Types (in __init__.py)

```python
# Member: dict with keys matching members.csv columns
#   member_id, first_name, last_name, birth_date, street, zip, city,
#   email, iban, family_id, status, joined, left
# Change: dict with keys: change_id, date, member_id, field, new_value
# Config: dict from config.json
# Fee: dict with keys: member_id, year, class_h1, class_h2, fee_h1, fee_h2, discount, family_reduction, fee
```

### Module Interfaces

#### clubadmin.changes (T02)
- `apply_changes(members: list[dict], changes: list[dict], config: dict) -> tuple[list[dict], list[dict], list[dict]]`
  - Returns: (updated_members, rejected_changes, applied_changes)
  - Rules: R-10
  - rejected_changes: list of dicts with change_id, member_id, field, reason
  - applied_changes: list of dicts with date, change_id, member_id, field, old_value, new_value

#### clubadmin.members (T03)
- `generate_members_current(members: list[dict], deleted_members: list[str]) -> list[dict]`
  - Returns: list of member dicts as they should appear in F-01
  - Deleted members: first_name="deleted", PII fields empty
  - Rules: R-02, R-11

#### clubadmin.duplicates (T04)
- `find_duplicates(members: list[dict]) -> list[dict]`
  - Returns: list of dicts with member_id_a, member_id_b, reason
  - Rules: R-11, R-12

#### clubadmin.audit (T05)
- `generate_audit(applied_changes: list[dict], deletions: list[dict]) -> list[dict]`
  - Returns: list of audit rows with date, change_id, member_id, field, old_value, new_value
  - Rules: R-13

#### clubadmin.fees (T06)
- `compute_fees(members: list[dict], config: dict) -> list[dict]`
  - Returns: list of fee dicts
  - Rules: R-20, R-21, R-22, R-23

### Main Flow (main.py)
1. Read config.json
2. Read members.csv
3. Read member_changes.csv (if exists)
4. Read discounts.csv (if exists)
5. Apply changes → members_current, rejected_changes, applied_changes
6. Generate members_current.csv (F-01)
7. Find duplicates → duplicates.csv (F-02)
8. Generate rejected_changes.csv (F-03)
9. Generate audit.csv (F-04)
10. Compute fees → fees.csv (F-10)

### Contract Fixtures
Located in tests/fixtures/
- fixtures/members.py: example parsed members
- fixtures/changes.py: example parsed changes
- fixtures/config.py: example config
- fixtures/discounts.py: example discounts
- fixtures/expected_members.py: expected members_current output
- fixtures/expected_duplicates.py: expected duplicates output
- fixtures/expected_rejected.py: expected rejected changes output
- fixtures/expected_audit.py: expected audit output
- fixtures/expected_fees.py: expected fees output

### Input/Output (io.py - no ticket)
- `read_config(path) -> dict`
- `read_members(path) -> list[dict]`
- `read_changes(path) -> list[dict]`
- `read_discounts(path) -> list[dict]`
- `write_csv(path, rows, columns)`
- `write_json(path, data)`

### Entry Point (run.sh)
```
bash run.sh <input_dir> <output_dir>    # batch run
bash run.sh serve <input_dir> <port>    # read-only HTTP (not in small version)
```

### Tickets
| Ticket | Title | Files | Rules | Outputs |
|--------|-------|-------|-------|---------|
| T01 | Project skeleton and interfaces | run.sh, clubadmin/__init__.py, clubadmin/io.py, clubadmin/main.py, DESIGN.md, tests/fixtures/*, tests/test_contracts.py | R-01, R-02, R-03 | (none) |
| T02 | Apply member changes | clubadmin/changes.py | R-10 | rejected_changes.csv (F-03) |
| T03 | Produce members_current.csv | clubadmin/members.py | R-02, R-11 | members_current.csv (F-01) |
| T04 | Duplicate detection | clubadmin/duplicates.py | R-11, R-12 | duplicates.csv (F-02) |
| T05 | Audit log | clubadmin/audit.py | R-13 | audit.csv (F-04) |
| T06 | Fee computation | clubadmin/fees.py | R-20, R-21, R-22, R-23 | fees.csv (F-10) |
