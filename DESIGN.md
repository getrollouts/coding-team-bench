# Club Administration - Small Version Design

## Architecture

The program is a batch processor that reads input files from a directory, processes them according to
CLIENT_SPEC.md sections 1-4, and writes output files to an output directory.

### Entry Point

- `run.sh`: Shell wrapper that calls `processor.py`
- `processor.py`: Main Python module with all business logic

### Modules

#### processor.py

Functions:
- `main()`: CLI entry point, parses args, calls `process()`
- `process(input_dir, output_dir)`: Orchestrates the full pipeline
- `load_config(path)`: Loads and validates config.json
- `load_members(path)`: Reads members.csv
- `load_changes(path)`: Reads member_changes.csv
- `load_discounts(path)`: Reads discounts.csv
- `parse_date(s)`: Parses YYYY-MM-DD date strings
- `normalize_name(s)`: Normalizes names (R-11)
- `levenshtein(a, b)`: Computes edit distance
- `find_duplicates(members)`: Finds duplicate members (R-12)
- `apply_changes(members, changes, today)`: Applies member changes (R-10)
- `compute_fee_class_on_date(member, d)`: Computes fee class for a member on a date (R-20)
- `compute_fees(members, config, discounts)`: Computes fees for all members (R-21-23)
- `apply_family_cap(members, config, fees)`: Applies family cap (R-23)
- `write_members_current(members, path)`: Writes F-01
- `write_duplicates(duplicates, path)`: Writes F-02
- `write_rejected_changes(rejected, path)`: Writes F-03
- `write_audit(audit, path)`: Writes F-04
- `write_fees(fees, path)`: Writes F-10
- `round2(x)`: Rounds to 2 decimal places using half-up (R-01)

### Data Types

- `Member`: dict with keys: member_id, first_name, last_name, birth_date, street, zip, city, email, iban,
  family_id, status, joined, left
- `Config`: dict with keys: year, today, fees, family_cap, due_date, collection_date, bank, return_fee,
  reminder_fees
- `Discount`: dict mapping member_id -> {year: discount_pct}
- `Fee`: dict with keys: member_id, year, class_h1, class_h2, fee_h1, fee_h2, discount, family_reduction, fee
- `Duplicate`: tuple (member_id_a, member_id_b, reason)
- `Change`: dict with keys: change_id, date, member_id, field, new_value

### Output Files (F-01 to F-04, F-10)

- F-01 `members_current.csv`: All members with changes applied
- F-02 `duplicates.csv`: Duplicate member pairs
- F-03 `rejected_changes.csv`: Rejected change records
- F-04 `audit.csv`: Audit trail of all applied changes
- F-10 `fees.csv`: Fee computation for each member

## Quality Rules

- Q1: Architecture documented here
- Q2: Tests in tests/test_*.py
- Q3: check.py before each takeover
- Q4: Review against CLIENT_SPEC.md
