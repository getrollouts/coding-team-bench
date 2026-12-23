# DESIGN.md – Program Architecture

## Overview

The program reads member data from a CSV, calculates fees, matches bank payments, and outputs owed amounts.

## Entry Point

```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

`run.sh` is a shell script that calls the Python CLI.

## Module Call Order

1. **kasse/cli.py** – parses CLI args, calls storage to read CSVs, calls fees to calculate owed, calls matching to apply payments, calls report/reminders to generate outputs, calls storage to write owed.csv.
2. **kasse/storage.py** – reads members.csv and bank.csv, writes owed.csv and output files.
3. **kasse/fees.py** – calculates individual and family fees.
4. **kasse/matching.py** – matches bank payments to members/families.
5. **kasse/reminders.py** – generates reminder letters.
6. **kasse/report.py** – generates yearly summary report.

## Shared Data Classes (kasse/models.py)

### Member
```python
class Member:
    member_id: str
    name: str
    birth_date: str  # YYYY-MM-DD
    address: str
    email: str
    joined: str  # YYYY-MM-DD
    family_id: str  # may be empty
    status: str  # "regular", "student", "pensioner", "honorary"
```

### BankPayment
```python
class BankPayment:
    date: str  # YYYY-MM-DD
    amount: float
    sender: str
    reference: str
```

### MemberFee
```python
class MemberFee:
    member_id: str
    individual_fee: float  # calculated base fee (before family cap)
    actual_fee: float  # fee after family cap is applied (0 if family fully covered)
    paid: float  # total amount paid by this member
    owed: float  # actual_fee - paid, clamped to 0
```

### FamilyInfo
```python
class FamilyInfo:
    family_id: str
    member_ids: list[str]  # all member IDs in this family
    total_fee: float  # sum of individual fees, capped at 260
    total_paid: float  # total family payments (family payments only)
    individual_paid: dict[str, float]  # member_id -> individual payments
    family_paid: float  # family-level payments
    remaining: float  # family total_fee - total_paid, clamped to 0
```

## Module Details

### kasse/storage.py
- `load_members(path: str) -> list[Member]` – reads members CSV, returns list of Member objects
- `load_bank_payments(path: str) -> list[BankPayment]` – reads bank CSV, returns list of BankPayment objects
- `write_owed(path: str, owed_data: list[tuple[str, float]]) -> None` – writes owed.csv with header `member_id,amount`, sorted by member_id

### kasse/fees.py
- `calculate_fees(members: list[Member], fee_year: int = 2026) -> dict[str, MemberFee]` – returns dict mapping member_id to MemberFee with individual_fee and actual_fee calculated
  - Honorary: fee = 0
  - Pensioner/student: fee = 80
  - Under 18 (age < 18 as of fee_year-01-01): fee = 60
  - Adult: fee = 120
  - If joined after June 30 of fee_year: fee = fee / 2 (rounded to 2 decimal places)
  - Family cap: if family total_fee > 260, cap at 260

### kasse/matching.py
- `match_payments(members: list[Member], payments: list[BankPayment], fees: dict[str, MemberFee]) -> dict[str, MemberFee]` – updates MemberFee.paid and MemberFee.owed
  1. Process individual payments first (by member_id in reference or name matching)
  2. Process family payments (reference contains "Familie" or "Fam.")
  3. Apply family cap: if family fully paid, all members at 0 owed
  4. If family not fully paid, distribute remaining proportionally
  - Returns updated dict[str, MemberFee]

### kasse/reminders.py
- `generate_reminders(owed_data: dict[str, float], members: list[Member], output_dir: str) -> list[str]` – generates reminder letter files for members with owed > 0
  - Returns list of generated file paths

### kasse/report.py
- `generate_report(members: list[Member], payments: list[BankPayment], fees: dict[str, MemberFee], unmatched_payments: list[BankPayment], output_dir: str) -> None` – generates yearly summary
  - Income per category
  - Still open amounts
  - List of unmatched payments

### kasse/cli.py
- `main(members_path: str, bank_path: str, output_dir: str) -> None` – main entry point
  1. Load data via storage
  2. Calculate fees via fees module
  3. Match payments via matching module
  4. Generate reminders via reminders module
  5. Generate report via report module
  6. Write owed.csv via storage

## run.sh
```bash
#!/usr/bin/env bash
set -e
python -m kasse.cli "$1" "$2" "$3"
```

## tests/test_interfaces.py
- Imports all modules
- Calls each public function with tiny example data
- Asserts correct return types
