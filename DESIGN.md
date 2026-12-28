# Club Administration - Design Document

## Architecture

The program is structured into modules with defined interfaces.

### Modules

1. **config.py** - Configuration loading and validation
2. **members.py** - Member management and changes
3. **fees.py** - Fee computation
4. **main.py** - Entry point, orchestration
5. **run.sh** - Shell entry point

### Rules Implemented

- R-01: Rounding - half up to 2 decimals
- R-02: Sorting - by member_id, date, other columns
- R-03: Ids - M followed by 4 digits
- R-10: Applying changes
- R-11: Normalised names
- R-12: Duplicates
- R-13: Audit
- R-20: Fee class
- R-21: Half years
- R-22: Discount
- R-23: Family cap

### Output Files

- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
- F-10: fees.csv
