# Club Administration - Design Document

## Architecture

The program follows a modular pipeline architecture where each module handles one area of the business logic.

### Package Structure

```
clubadmin/
    __init__.py          # Package marker
    data_types.py        # Shared data types (dataclasses)
    config.py            # Configuration loading
    inputs.py            # Input file reading utilities
    main.py              # Main pipeline orchestration
    members.py           # Ticket T02: Member changes (F-01, F-03, F-04)
    duplicates.py        # Ticket T03: Duplicate detection (F-02)
    fees.py              # Ticket T04: Fee computation (F-10)
    open_items.py        # Ticket T05: Open items (F-24)
    bank.py              # Ticket T06: Bank line ingestion (no output)
    payments.py          # Ticket T07: Payment matching (F-20 to F-23)
    reminders.py         # Ticket T08: Reminders (F-40, F-41)
tests/
    run_all.py           # Test runner
    contract_tests.py    # Contract tests (must pass now)
run.sh                   # Entry point
```

## Modules and Functions

### data_types.py
Shared data classes used across all modules:
- `Member`: member record
- `MemberChange`: change record
- `BankLine`: bank transaction
- `OpenItem`: open item
- `FeeRecord`: fee computation result
- `Allocation`: payment allocation
- `CreditRecord`: credit record
- `ReminderRecord`: reminder record
- `AuditEntry`: audit log entry
- `RejectedChange`: rejected change
- `DuplicateRecord`: duplicate pair
- `OwedRecord`: owed amount per member
- `UnmatchedRecord`: unmatched bank line
- `Config`: program configuration

### config.py
- `load_config(input_dir: str) -> Config`: Load config.json

### inputs.py
Input reading utilities for all file types:
- `read_members()`, `read_member_changes()`, `read_open_items_prev()`, `read_credits_prev()`, `read_discounts()`, `read_bank_lines()`, `read_reminder_blocks()`, `read_reminders_prev()`, `read_mandates()`, `read_collections_prev()`, `read_events()`, `read_registrations()`, `read_privacy_requests()`, `read_expenses()`, `read_opening_balances()`, `check_required_files()`

### main.py
- `run_pipeline(input_dir, output_dir)`: Orchestrates the entire processing pipeline
- `main()`: Entry point

### members.py (T02)
- `apply_member_changes(members, changes, config) -> (members_current, rejected, audit)`
- `write_members_current(members, output_dir)`
- `write_rejected_changes(rejected, output_dir)`
- `write_audit(audit, output_dir)`

### duplicates.py (T03)
- `normalize_name(name) -> str` (R-11)
- `levenshtein_distance(s1, s2) -> int`
- `detect_duplicates(members) -> List[DuplicateRecord]`
- `write_duplicates(duplicates, output_dir)`

### fees.py (T04)
- `compute_fee_class(birth_date, status, date) -> str` (R-20)
- `compute_half_fee(member, config, half) -> (class, fee)` (R-21)
- `apply_discount(fee, discounts, member_id, year) -> float` (R-22)
- `apply_family_cap(fee_records, config) -> List[FeeRecord]` (R-23)
- `compute_fees(members, config, discounts) -> List[FeeRecord]`
- `write_fees(fee_records, output_dir)`

### open_items.py (T05)
- `create_open_items(members, config, fee_records, open_items_prev) -> List[OpenItem]`
- `write_open_items(open_items, output_dir)`

### bank.py (T06)
- `read_bank_csv(input_dir) -> List[BankLine]`
- `read_camt_xml(input_dir) -> List[BankLine]`
- `combine_bank_lines(csv_lines, camt_lines) -> List[BankLine]`
- `write_bank_lines(bank_lines, output_dir)`

### payments.py (T07)
- `normalize_reference(text) -> str`
- `extract_member_ids_from_reference(reference) -> List[str]` (R-40)
- `match_payment_to_member(line, members, open_items, config) -> Optional[str]` (R-40 to R-44)
- `allocate_payment(line, member_id, open_items) -> List[Allocation]` (R-46)
- `use_credits_prev(credits_prev, open_items, config) -> (open_items, credits)` (R-47)
- `process_payments(bank_lines, members, open_items, config, credits_prev) -> (allocations, unmatched, credits, open_items)`
- `write_allocations()`, `write_unmatched()`, `write_credits()`, `write_owed()`

### reminders.py (T08)
- `compute_reminder_level(overdue_days, prev_level) -> int` (R-61)
- `should_skip_reminder(member_id, reminder_blocks, open_amount, config, members) -> bool` (R-62)
- `process_reminders(members, config, open_items, reminder_blocks, reminders_prev) -> (reminders, letter_paths)`
- `write_reminders(reminders, output_dir)`
- `write_reminder_letter(member, reminder, open_items, output_dir)`

## Processing Order (Section 2.2)

1. Apply member changes (T02)
2. Duplicate detection (T03)
3. Compute fees (T04)
4. Create open items (T05)
5. Process bank lines (T06)
6. Payment matching and allocations (T07)
7. Reminders (T08)

## Output Files

| File | Module | Ticket |
|------|--------|--------|
| members_current.csv | members | T02 |
| duplicates.csv | duplicates | T03 |
| rejected_changes.csv | members | T02 |
| audit.csv | members | T02 |
| fees.csv | fees | T04 |
| open_items.csv | open_items | T05 |
| allocations.csv | payments | T07 |
| unmatched.csv | payments | T07 |
| credits.csv | payments | T07 |
| owed.csv | payments | T07 |
| reminders.csv | reminders | T08 |
| letters/ | reminders | T08 |
