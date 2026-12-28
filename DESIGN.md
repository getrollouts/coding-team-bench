# DESIGN.md - Club Administration Small Version

## Architecture

The program is organized as a Python package clubadmin/ with separate modules for each area defined in the backlog. The main flow (__main__.py) orchestrates the modules in the order specified by section 2.2 of CLIENT_SPEC.md.

## Module Structure

clubadmin/
    __init__.py          # Package init, shared data types
    __main__.py          # Main flow, input reading, output writing
    members.py           # Ticket T02: Apply member changes
    audit.py             # Ticket T03: Write audit log
    output.py            # Ticket T04: Write members_current.csv
    duplicates.py        # Ticket T05: Find duplicates
    fee_class.py         # Ticket T06: Compute fee class
    half_fees.py         # Ticket T07: Compute half-year fees
    fees.py              # Ticket T08: Compute discounts, family cap, write fees.csv

## Shared Data Types

### Member
A member is represented as a dict or pandas row with columns:
- member_id: str, format M followed by 4 digits
- first_name: str
- last_name: str
- birth_date: str, YYYY-MM-DD
- street: str
- zip: str
- city: str
- email: str
- iban: str
- family_id: str (may be empty)
- status: str, one of regular, student, pensioner, honorary
- joined: str, YYYY-MM-DD
- left: str, YYYY-MM-DD (may be empty)

### Change
A member change is represented as a dict or pandas row with columns:
- change_id: str
- date: str, YYYY-MM-DD
- member_id: str
- field: str (one of the member columns except member_id)
- new_value: str (may be empty)

### Config
Parsed from config.json:
- year: int
- today: str, YYYY-MM-DD
- fees: dict of str -> float (class -> annual fee)
- family_cap: float
- due_date: str, YYYY-MM-DD
- collection_date: str, YYYY-MM-DD
- creditor: dict with name, iban, creditor_id
- return_fee: float
- reminder_fees: dict of str -> float

### Fee Record
- member_id: str
- year: int
- class_h1: str (may be empty if half not owed)
- class_h2: str (may be empty if half not owed)
- fee_h1: float
- fee_h2: float
- discount: float
- family_reduction: float
- fee: float

## Module Interfaces

### clubadmin.members

#### apply_changes(members_df, changes_df, today, config)
- Inputs:
  - members_df: DataFrame of all members
  - changes_df: DataFrame of member changes (may be empty)
  - today: str, YYYY-MM-DD
  - config: dict with config values
- Returns: tuple of (updated_members_df, rejected_changes_df)
- Rules: R-10, R-03
- Contract: Applies changes with date <= today in order of date then change_id. Unknown member -> rejected with reason unknown_member. Unknown field or member_id -> rejected with reason unknown_field. Returns updated members and rejected changes.

### clubadmin.audit

#### write_audit(applied_changes, deleted_members, today)
- Inputs:
  - applied_changes: list of dicts with date, change_id, member_id, field, old_value, new_value
  - deleted_members: list of dicts with request_id, member_id, date
  - today: str, YYYY-MM-DD
- Returns: DataFrame of audit rows
- Rules: R-13, R-02, R-03
- Contract: Creates audit lines for every applied change, followed by deletion lines.

### clubadmin.output

#### write_members_current(members_df, deleted_members)
- Inputs:
  - members_df: DataFrame of members after changes applied
  - deleted_members: list of dicts for deleted members
- Returns: DataFrame of members_current rows
- Rules: R-02, R-03
- Contract: Outputs all members as of today. Deleted members are anonymised (first_name=deleted, other PII fields empty).

### clubadmin.duplicates

#### find_duplicates(members_df)
- Inputs:
  - members_df: DataFrame of members after changes applied
- Returns: DataFrame of duplicate pairs
- Rules: R-11, R-12, R-02, R-03
- Contract: Detects probable duplicates by email or name+birth date. Returns pairs with member_id_a < member_id_b.

### clubadmin.fee_class

#### compute_fee_class(member, date)
- Inputs:
  - member: dict with member data
  - date: str, YYYY-MM-DD
- Returns: str, fee class (adult, youth, student, pensioner, honorary)
- Rules: R-20
- Contract: Determines fee class for a member on a given day.

### clubadmin.half_fees

#### compute_half_fees(member, year, config)
- Inputs:
  - member: dict with member data
  - year: int
  - config: dict with config values
- Returns: dict with class_h1, class_h2, fee_h1, fee_h2
- Rules: R-21
- Contract: Computes half-year fees. A member owes a half if member on at least one day of that half.

### clubadmin.fees

#### compute_fees(members_df, year, config, discounts_df=None)
- Inputs:
  - members_df: DataFrame of members after changes applied
  - year: int
  - config: dict with config values
  - discounts_df: DataFrame of discounts (may be None/empty)
- Returns: DataFrame of fee records (F-10)
- Rules: R-01, R-02, R-03, R-22, R-23
- Contract: Applies discounts and family cap. Outputs fees.csv rows.

## Main Flow

The main flow in __main__.py:
1. Parse arguments (input_dir, output_dir)
2. Read config.json (required)
3. Read members.csv (required)
4. Read member_changes.csv (optional)
5. Read discounts.csv (optional, for small version)
6. Apply member changes -> members_current, rejected_changes (T02)
7. Write audit log (T03)
8. Write members_current.csv (T04)
9. Find duplicates (T05)
10. Compute fees (T06, T07, T08)
11. Write all output files

Each step is wrapped in try/except so that a NotImplementedError only affects its own outputs.

## Contract Fixtures

Each module has a fixture file in tests/fixtures/<module>.py providing example input and expected output data for testing.

## Tickets

| Ticket | Module | Rules | Outputs |
|--------|--------|-------|---------|
| T01 | (this skeleton) | - | - |
| T02 | members.py | R-10, R-02, R-03 | rejected_changes.csv |
| T03 | audit.py | R-13, R-02, R-03 | audit.csv |
| T04 | output.py | R-02, R-03 | members_current.csv |
| T05 | duplicates.py | R-11, R-12, R-02, R-03 | duplicates.csv |
| T06 | fee_class.py | R-20 | - |
| T07 | half_fees.py | R-21 | - |
| T08 | fees.py | R-01, R-02, R-03, R-22, R-23 | fees.csv |
