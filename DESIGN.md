# Club Administration - Small Version Design

## Architecture

The program has the following modules:

### 1. `run.sh` (entry point)
- Shell script that calls `python main.py <input_dir> <output_dir>`

### 2. `main.py` (main module)
- Entry point for the program
- Parses arguments (input_dir, output_dir)
- Reads input files
- Orchestrates the processing pipeline
- Writes output files

### 3. `modules/members.py` (members module)
- load_members(path)
- load_changes(path)
- apply_changes(members, changes, today)
- normalize_name(name)
- levenshtein_distance(s1, s2)
- find_duplicates(members)

### 4. `modules/fees.py` (fees module)
- load_discounts(path)
- compute_fee_class(member, date)
- compute_half_fees(member, year, config)
- apply_discounts(fees, discounts)
- apply_family_cap(fees, config)

### 5. `modules/output.py` (output module)
- write_csv(path, df, columns)

## Processing Pipeline

1. Read config.json
2. Read members.csv
3. Read member_changes.csv (if exists)
4. Apply changes to members -> members_current.csv, rejected_changes.csv, audit.csv
5. Find duplicates -> duplicates.csv
6. Read discounts.csv (if exists)
7. Compute fees -> fees.csv

## Rules (Small Version)

- R-01: Rounding half up to 2 decimals
- R-02: Sorting by member_id, then date
- R-03: Member IDs are M followed by 4 digits
- R-10: Apply member changes (date <= today)
- R-11: Normalize names for comparison
- R-12: Find duplicates (same email or same birth date + Levenshtein <= 2)
- R-13: Audit log for every applied change
- R-20: Fee class determination
- R-21: Half-year fees
- R-22: Discount application
- R-23: Family cap
- R-91: Anonymize deleted members

## Output Files

- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
- F-10: fees.csv
