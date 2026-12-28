# DESIGN.md - Club Administration System

## Architecture

The program is a single-entry-point batch processor (`run.sh` -> `main.py`) that reads input files from `<input_dir>` and writes output files to `<output_dir>`.

### Modules

1. **`config.py`** - Configuration loader
   - `load_config(input_dir) -> dict`

2. **`members.py`** - Member management
   - `load_members(input_dir) -> pd.DataFrame`
   - `load_changes(input_dir) -> pd.DataFrame`
   - `apply_changes(members, changes, today) -> (members_current, audit_lines, rejected_changes)`
   - `find_duplicates(members) -> pd.DataFrame`
   - `normalize_name(text) -> str`

3. **`fees.py`** - Fee computation
   - `load_discounts(input_dir) -> pd.DataFrame`
   - `compute_fees(members, config, discounts) -> pd.DataFrame`
   - `get_fee_class(member, date) -> str`

4. **`openitems.py`** - Open items management
   - `create_open_items(fees, open_items_prev, config) -> pd.DataFrame`

5. **`payments.py`** - Bank payment processing
   - `load_bank_files(input_dir) -> pd.DataFrame`
   - `match_payment(reference, members) -> list of member_ids`
   - `allocate_payments(bank_lines, open_items, members, config) -> (allocations, unmatched, credits)`

6. **`credits.py`** - Credit management
   - `load_credits(input_dir) -> pd.DataFrame`
   - `apply_credits(credits, open_items) -> (open_items, allocations)`

7. **`reminders.py`** - Reminder processing
   - `process_reminders(open_items, members, config, reminders_prev, reminder_blocks) -> (reminders, letters, open_items)`

8. **`outputs.py`** - File writers
   - `write_csv(filename, df, output_dir)`
   - `write_json(filename, data, output_dir)`

## Data Types

- **Member**: dict with keys member_id, first_name, last_name, birth_date, street, zip, city, email, iban, family_id, status, joined, left
- **Change**: dict with keys change_id, date, member_id, field, new_value
- **Fee**: dict with keys member_id, year, class_h1, class_h2, fee_h1, fee_h2, discount, family_reduction, fee
- **OpenItem**: dict with keys member_id, year, kind, date, amount_original, amount_open
- **Allocation**: dict with keys booking_id, date, member_id, rule, item_year, item_kind, amount

## Processing Order (R-02)

1. Apply member changes (R-10)
2. Compute fees (R-20 to R-23)
3. Create open items (R-30)
4. Use previous credits (R-47)
5. Process bank lines (R-40 to R-48)
6. Use credits again (R-47)
7. Reminders (R-60 to R-63)

## Output Files (for scope S)

- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
- F-10: fees.csv
