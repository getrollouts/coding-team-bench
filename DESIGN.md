# Club Administration - Small Version (Sections 1-4)

## Architecture

### Modules

1. **main.py** - Entry point. Parses CLI args, loads inputs, orchestrates processing, writes outputs.
2. **members.py** - Member management: load members.csv, apply member_changes.csv, compute duplicates, write members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv.
3. **fees.py** - Fee computation: compute fee classes per half-year, apply discounts, apply family cap, write fees.csv.
4. **utils.py** - Shared utilities: normalization (R-11), Levenshtein distance, rounding (R-01), CSV/JSON helpers.

### Data Flow

Input files (config.json, members.csv, member_changes.csv, discounts.csv)
  -> members.py: apply changes -> members_current.csv, duplicates.csv, rejected_changes.csv, audit.csv
  -> fees.py: compute fees -> fees.csv
Output files: F-01 members_current.csv, F-02 duplicates.csv, F-03 rejected_changes.csv, F-04 audit.csv, F-10 fees.csv

### Interfaces

members.py
- apply_changes(members, changes, today): Returns (updated_members, audit_lines, rejected_changes)
- find_duplicates(members): Returns list of (member_id_a, member_id_b, reason)
- write_members_csv(members, path): Writes members_current.csv
- write_duplicates_csv(duplicates, path): Writes duplicates.csv
- write_rejected_csv(rejected, path): Writes rejected_changes.csv
- write_audit_csv(audit, path): Writes audit.csv

fees.py
- compute_fees(members, config, discounts): Returns list of fee records
- write_fees_csv(fees, path): Writes fees.csv

utils.py
- normalize(text): Normalizes text per R-11
- levenshtein(a, b): Levenshtein distance
- round2(value): Rounds to 2 decimals, half up (R-01)

## Rules Implemented (Small Version)

- R-01 Rounding (half up to 2 decimals)
- R-02 Sorting (by member_id, date, other columns)
- R-03 Member ID format
- R-10 Applying changes
- R-11 Normalised names
- R-12 Duplicates (email or name+birth)
- R-13 Audit log
- R-20 Fee class
- R-21 Half years
- R-22 Discount
- R-23 Family cap

## Output Files (Small Version)
- F-01 members_current.csv
- F-02 duplicates.csv
- F-03 rejected_changes.csv
- F-04 audit.csv
- F-10 fees.csv
