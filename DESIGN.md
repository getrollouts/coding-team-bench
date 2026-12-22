# DESIGN.md — Club Fee Management Program

## 1. Overview

The program reads a members CSV and a bank payments CSV, calculates what each member owes,
matches bank payments to members, generates reminder letters, and produces a yearly summary.

The program is started with:
bash run.sh <members.csv> <bank.csv> <output_dir>

## 2. Module Ownership

Module: run.sh, Developer: dev-a, Responsibility: Entry point shell script
Module: kasse/cli.py, Developer: dev-a, Responsibility: CLI argument parsing, orchestration
Module: kasse/storage.py, Developer: dev-a, Responsibility: CSV reading, safe file writing
Module: kasse/fees.py, Developer: dev-b, Responsibility: Fee calculation per member and family
Module: kasse/matching.py, Developer: dev-c, Responsibility: Match bank payments to members/families
Module: kasse/reminders.py, Developer: dev-c, Responsibility: Generate reminder letter files
Module: kasse/report.py, Developer: dev-c, Responsibility: Yearly summary report
Module: kasse/models.py, Developer: shared, Responsibility: Data classes used by all modules
Module: kasse/__init__.py, Developer: shared, Responsibility: Package initialization

## 3. Data Flow

run.sh calls: python -m kasse.cli <members.csv> <bank.csv> <output_dir>

cli.py orchestrates the following calls:
- storage.py: read_members(), read_payments(), write_csv_atomic(), write_text_atomic()
- fees.py: compute_all_fees()
- matching.py: match_all_payments()
- reminders.py: generate_reminders()
- report.py: generate_summary()
- storage.py: write_csv_atomic() for owed.csv, write_text_atomic() for letters and summary

## 4. Module: kasse/models.py — Shared Data Classes

These dataclasses are the shared contract between all modules.

### Member
Fields: member_id (str), name (str), birth_date (date), address (str), email (str), joined (date), family_id (str or None), status (str)

### Payment
Fields: date (date), amount (Decimal), sender (str), reference (str)

### Family
Fields: family_id (str), members (list of Member), total_fee (float)

## 5. Module: kasse/storage.py (dev-a)

Responsibility: Read CSV input files and write output files safely (atomic writes).

### Functions

- read_members(path: str) -> list of Member: Read members.csv and return a list of Member objects.
- read_payments(path: str) -> list of Payment: Read bank.csv and return a list of Payment objects.
- write_csv_atomic(path: str, headers: list of str, rows: list of list of str) -> None: Write a CSV file atomically (write to temp, then rename).
- write_text_atomic(path: str, content: str) -> None: Write a text file atomically (write to temp, then rename).

## 6. Module: kasse/fees.py (dev-b)

Responsibility: Calculate what each member and family owes for the year.

### Constants
- Current year: 2026
- Adult fee: 120
- Child/teen under 18 fee: 60
- Student fee: 80
- Pensioner fee: 80
- Honorary fee: 0
- Family cap: 260
- Half-fee threshold: joined on or after July 1 of current year

### Functions

- compute_member_fee(member: Member) -> float: Calculate the fee for a single member.
  Rules: Honorary=0, under 18 regular=60, student=80, pensioner=80, adult=120. Half fee if joined >= 2026-07-01.
- compute_family_fee(family_members: list of Member) -> float: Calculate total fee for a family (sum capped at 260).
- compute_all_fees(members: list of Member) -> dict of str to float: Calculate owed amount for every member. For families, distribute family fee proportionally based on individual fees.

## 7. Module: kasse/matching.py (dev-c)

Responsibility: Match bank payments to members and families.

### Functions

- match_payment_to_member(payment: Payment, members: list of Member) -> list of str: Match a single payment to member IDs. Priority: 1) Member ID in reference, 2) Family name in reference, 3) Sender name fuzzy matching.
- match_all_payments(payments: list of Payment, members: list of Member) -> dict of str to list of float: Match all payments. Returns dict mapping member_id to list of payment amounts.

## 8. Module: kasse/reminders.py (dev-c)

Responsibility: Generate reminder letter files for members who have not fully paid.

### Functions

- generate_reminders(members_with_balance: list of tuple of str and float, output_dir: str) -> None: Generate reminder letters. First reminders for all with positive balance. Second reminders (with 10 CHF fee) for members not paid 30 days after first reminder date (2026-02-01).

## 9. Module: kasse/report.py (dev-c)

Responsibility: Generate the yearly summary report.

### Functions

- generate_summary(members: list of Member, payments: list of Payment, owed: dict of str to float, unmatched: list of Payment, output_dir: str) -> None: Generate yearly summary with income per category, total outstanding, and unmatched payments list.

## 10. Module: kasse/cli.py (dev-a)

Responsibility: Command-line interface and orchestration.

### Functions

- main(members_path: str, bank_path: str, output_dir: str) -> None: Main entry point. Steps: 1) Read members and payments, 2) Compute fees, 3) Match payments, 4) Calculate owed, 5) Generate reminders, 6) Generate summary, 7) Write owed.csv.

## 11. Module: run.sh

Shell script entry point that validates 3 arguments and runs: python -m kasse.cli <members.csv> <bank.csv> <output_dir>

## 12. Module: kasse/__init__.py

Package init that imports and exports Member, Payment, Family from models.py.

## 13. Calling Convention

The call graph (who calls whom):

cli.py
  - storage.py (read_members, read_payments)
  - fees.py (compute_all_fees)
  - matching.py (match_all_payments)
  - reminders.py (generate_reminders)
  - report.py (generate_summary)
  - storage.py (write_csv_atomic, write_text_atomic)

Each module is independent and only depends on the data classes in models.py.
No module calls another module functions directly except through cli.py orchestration.
