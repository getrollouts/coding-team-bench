# Club Administration - Design Document

## Architecture

The program has the following modules:

### 1. modules/config.py - Configuration
- Reads config.json
- Provides validated config

### 2. modules/members.py - Member Management
- load_members returns list of member dicts
- load_changes returns list of change dicts
- apply_changes returns members_current, audit_lines, rejected
- normalize_name returns normalized string per R-11
- find_duplicates returns list of duplicate pairs per R-12

### 3. modules/fees.py - Fee Calculation
- compute_fees returns list of fee records per R-20 to R-23

### 4. modules/output.py - File Output
- Writes CSV and JSON files with proper formatting per R-01, R-02, R-03

### 5. run.sh - Entry Point
- Parses arguments, calls the processing pipeline

## Rules Implemented
- R-01: Rounding 2 decimals half up
- R-02: Sorting
- R-03: Member ID format
- R-10: Applying changes
- R-11: Normalized names
- R-12: Duplicates detection
- R-13: Audit logging
- R-20: Fee class determination
- R-21: Half-year fees
- R-22: Discount
- R-23: Family cap

## Outputs
- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
- F-10: fees.csv
