# Specification: Club Fee Management System

## Overview

This program manages membership fees for a small sports club. It reads member data and bank payments, calculates what each member owes, and produces output files including `owed.csv`.

## Input Files

### members.csv
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

- `member_id`: Unique identifier (e.g., M001)
- `name`: Full name
- `birth_date`: Date of birth (YYYY-MM-DD)
- `address`: Street address
- `email`: Email address (may be empty)
- `joined`: Date the member joined (YYYY-MM-DD)
- `family_id`: Family identifier (may be empty for single members)
- `status`: One of `regular`, `student`, `pensioner`, `honorary`

### bank.csv
Columns: `date`, `amount`, `sender`, `reference`

- `date`: Payment date (YYYY-MM-DD)
- `amount`: Payment amount (float)
- `sender`: Sender name (may be misspelled, abbreviated, etc.)
- `reference`: Payment reference text (may contain member ID, family name, etc.)

## Reference Year

The program operates on a fixed reference year. Based on the bank payment dates in the example (all 2026), the reference year is **2026**. This should be configurable or derived from the data. **ASSUMPTION**: The reference year is 2026, and all fee calculations are for this year.

## Fee Calculation Rules

### 1. Member Category Fees

Each member's annual fee is determined by their status and age:

| Category | Fee | Criteria |
|----------|-----|----------|
| Adult | 120 | Regular status, age >= 18, not student, not pensioner, not honorary |
| Child/Teenager | 60 | Age < 18 on January 1 of the reference year |
| Student | 80 | Status = "student" |
| Pensioner | 80 | Status = "pensioner" |
| Honorary | 0 | Status = "honorary" |

**Note**: Age is calculated as of January 1 of the reference year. If a member turns 18 on January 1, they are considered 18 (not under 18).

**ASSUMPTION**: The status field takes precedence. A member with status "student" or "pensioner" gets the corresponding fee regardless of age. A "regular" member's fee depends on age (under 18 = 60, 18+ = 120). An "honorary" member always pays 0.

### 2. Half-Year Rule

If a member joins **after the end of June** (i.e., on or after July 1st) of the reference year, they pay **half** the standard fee for that year.

- "After the end of June" means `joined >= July 1 of the reference year`.
- Example: joining on June 30 -> full fee. Joining on July 1 -> half fee.

**Half fees:**
- Adult: 60 (half of 120)
- Child/Teenager: 30 (half of 60)
- Student: 40 (half of 80)
- Pensioner: 40 (half of 80)
- Honorary: 0 (half of 0 = 0)

### 3. Family Cap

Members in the same family (same `family_id`) have a **combined fee cap of 260**.

- Calculate the sum of individual fees for all members in the family.
- If the sum exceeds 260, the family's total obligation is capped at 260.
- If the sum is 260 or less, the family pays the sum.

**Family fee distribution:**
- When a family's total individual fees exceed 260, the cap is applied proportionally.
- Each member's effective fee = individual_fee * (260 / sum_of_individual_fees)
- **ASSUMPTION**: The proportional distribution is used to determine each member's share of the family obligation.

### 4. Honorary Members

Honorary members (status = "honorary") pay **nothing** (fee = 0). They are excluded from owed.csv since they owe nothing.

## Bank Payment Matching

### Goal

Match each bank payment to one or more members/families based on the `sender` and `reference` fields.

### Matching Strategy

The program should attempt to match payments in the following order of priority:

1. **Member ID in reference**: If the reference contains a member ID (e.g., "M005"), match to that member.
2. **Family name in reference**: If the reference contains a family name (e.g., "Familie Huber"), match to all members in that family.
3. **Sender name matching**: Match the sender name to a member's name (with fuzzy matching for misspellings, abbreviations, titles like "Hr.", "S.", etc.).

### Partial and Multiple Payments

- Members may pay in multiple installments. Track cumulative payments per member/family.
- Members may overpay. **ASSUMPTION**: Overpayments are NOT refunded or carried forward to the next year. They are simply recorded as overpayments.
- Unmatched payments (cannot be associated with any member/family) are recorded separately and reported in the summary.

### Payment Attribution for Families

When a payment is attributed to a family:
- The payment amount is distributed proportionally among family members based on their individual fees (before capping).
- Each member's paid amount = family_payment * (individual_fee / sum_of_individual_fees)

## Output: owed.csv

### Format

- File: `<output_dir>/owed.csv`
- Columns: `member_id`, `amount`
- One row per member who still owes money (amount > 0).
- `amount` is the remaining balance after all payments are applied.
- **ASSUMPTION**: `amount` should be rounded to 2 decimal places.

### Calculation

For each member:
```
amount_owed = effective_fee - total_paid_by_member
```

- If `amount_owed <= 0`, the member does not appear in owed.csv.
- Honorary members (fee = 0) never appear in owed.csv.

## Special Cases

### 1. Members joining exactly on June 30
- **Rule**: June 30 is NOT after the end of June. Full fee applies.

### 2. Members joining exactly on July 1
- **Rule**: July 1 IS after the end of June. Half fee applies.

### 3. Age calculation on January 1
- A member born on January 1, 2008 is 18 years old on January 1, 2026. They are NOT under 18.
- A member born on January 2, 2008 is 17 years old on January 1, 2026. They ARE under 18.

### 4. Unmatched bank payments
- Payments that cannot be matched to any member/family are recorded but do not affect owed.csv.
- They are reported in the summary as "unmatched payments".

### 5. Overpayments
- If a member pays more than they owe, the overpayment is not refunded and not carried forward.
- The member's owed amount is 0 (they do not appear in owed.csv).

### 6. Empty family_id
- Members with no family_id are treated as single-member "families". The family cap does not apply.

### 7. Multiple payments to the same member/family
- All payments are accumulated. The total paid is compared against the total owed.

### 8. Data integrity
- If the program fails mid-execution, no partial output should be written. Use atomic writes (write to temp file, then rename).

## Expected Output for Example Files

Based on manual calculation for the example files (examples/members.csv and examples/bank.csv), the expected `owed.csv` content is:

### Detailed Calculations Per Member

**M001 Anna Huber** (regular, adult, born 1984, joined 2015-02-01, family F01)
- Individual fee: 120 (adult, full year)
- Family F01 total individual fees: 120 + 120 + 60 + 60 = 360, capped at 260
- Effective fee: 120 * (260/360) = 86.67
- Family paid: 260 (Thomas Huber, 2026-01-15)
- Proportional share of payment: 260 * (120/360) = 86.67
- Owed: 86.67 - 86.67 = 0

**M002 Thomas Huber** (regular, adult, born 1982, joined 2015-02-01, family F01)
- Same as M001: Owed = 0

**M003 Lea Huber** (regular, under 18, born 2012, joined 2018-03-15, family F01)
- Individual fee: 60 (under 18, full year)
- Effective fee: 60 * (260/360) = 43.33
- Proportional share of family payment: 260 * (60/360) = 43.33
- Owed: 43.33 - 43.33 = 0

**M004 Nico Huber** (regular, under 18, born 2015, joined 2021-04-01, family F01)
- Individual fee: 60 (under 18, full year)
- Effective fee: 60 * (260/360) = 43.33
- Proportional share of family payment: 260 * (60/360) = 43.33
- Owed: 43.33 - 43.33 = 0

**M005 Marco Bianchi** (regular, adult, born 1990, joined 2019-08-20, no family)
- Individual fee: 60 (adult, half year - joined after June 30)
- Paid: 120 (2026-01-20, reference contains M005)
- Owed: 60 - 120 = -60 -> 0 (overpaid)

**M006 Sandra Meier** (pensioner, born 1957, joined 2003-01-01, no family)
- Individual fee: 80 (pensioner, full year)
- Paid: 80 (2026-02-03, S. Meier)
- Owed: 80 - 80 = 0

**M007 Jonas Keller** (student, born 2003, joined 2022-09-01, no family)
- Individual fee: 40 (student, half year - joined after June 30)
- Paid: 40 (2026-02-10, Teil 1) + 40 (2026-03-10, Teil 2) = 80
- Owed: 40 - 80 = -40 -> 0 (overpaid)

**M008 Ruth Brunner** (honorary, born 1948, joined 1975-05-01, no family)
- Individual fee: 0 (honorary)
- Owed: 0

**M009 Laura Steiner** (regular, under 18, born 2009, joined 2024-03-01, family F02)
- Individual fee: 60 (under 18, full year)
- Family F02 total: 60 + 120 = 180 (no cap needed)
- Effective fee: 60
- Family paid: 180 (2026-02-14, P. Steiner)
- Proportional share: 180 * (60/180) = 60
- Owed: 60 - 60 = 0

**M010 Patrick Steiner** (regular, adult, born 1976, joined 2024-03-01, family F02)
- Individual fee: 120 (adult, full year)
- Effective fee: 120
- Proportional share of family payment: 180 * (120/180) = 120
- Owed: 120 - 120 = 0

**M011 Beat Frei** (regular, adult, born 1979, joined 2026-08-15, no family)
- Individual fee: 60 (adult, half year - joined after June 30)
- Paid: 60 (2026-09-01)
- Owed: 60 - 60 = 0

**M012 Claudia Müller** (regular, adult, born 1988, joined 2017-01-10, no family)
- Individual fee: 120 (adult, full year)
- Paid: 120 (2026-03-01, Claudia Mueller)
- Owed: 120 - 120 = 0

**M013 Stefan Müller** (regular, adult, born 1993, joined 2020-05-05, no family)
- Individual fee: 120 (adult, full year)
- Paid: 0 (no matching payment found)
- Owed: 120 - 0 = 120

**M014 Fabienne Schmid** (student, born 2001, joined 2023-02-01, no family)
- Individual fee: 80 (student, full year)
- Paid: 60 (2026-03-22, Fabienne Schmidt, M014)
- Owed: 80 - 60 = 20

**M015 Urs Weber** (pensioner, born 1955, joined 1990-03-01, no family)
- Individual fee: 80 (pensioner, full year)
- Paid: 80 (2026-04-02, Hr. Weber)
- Owed: 80 - 80 = 0

**M016 Mia Weber** (regular, under 18, born 2008-12-31, joined 2022-01-15, no family)
- Individual fee: 60 (under 18 on Jan 1, 2026 - turns 18 on Dec 31, 2026, so age 17)
- Paid: 0 (no matching payment found)
- Owed: 60 - 0 = 60

**M017 Daniel Graf** (regular, adult, born 1985, joined 2026-07-01, no family)
- Individual fee: 60 (adult, half year - joined on July 1, which is after end of June)
- Paid: 0 (no matching payment found)
- Owed: 60 - 0 = 60

**M018 Elena Rossi** (regular, adult, born 1995, joined 2021-06-01, no family)
- Individual fee: 120 (adult, full year - joined June 1, before end of June)
- Paid: 150 (2026-03-05)
- Owed: 120 - 150 = -30 -> 0 (overpaid)

**M019 Kevin Baumann** (regular, under 18, born 2010, joined 2026-06-30, no family)
- Individual fee: 60 (under 18 on Jan 1, 2026 - age 16; joined June 30, which is NOT after end of June, so full year)
- Paid: 60 (2026-06-12, Baumann Kevin)
- Owed: 60 - 60 = 0

**M020 Peter Zimmermann** (regular, adult, born 1972, joined 2011-04-01, family F03)
- Individual fee: 120 (adult, full year)
- Family F03 total individual fees: 120 + 120 + 80 = 320, capped at 260
- Effective fee: 120 * (260/320) = 97.5
- Family paid: 100 + 100 = 200
- Proportional share of payments: 200 * (120/320) = 75
- Owed: 97.5 - 75 = 22.5

**M021 Sabine Zimmermann** (regular, adult, born 1974, joined 2011-04-01, family F03)
- Same as M020: Owed = 22.5

**M022 Tim Zimmermann** (student, born 2006, joined 2014-04-01, family F03)
- Individual fee: 80 (student, full year)
- Effective fee: 80 * (260/320) = 65
- Proportional share of payments: 200 * (80/320) = 50
- Owed: 65 - 50 = 15

**M023 Hans Fischer** (honorary, born 1944, joined 1968-01-01, no family)
- Individual fee: 0 (honorary)
- Owed: 0

**M024 Nadine Lehmann** (regular, adult, born 1991, joined 2018-09-01, no family)
- Individual fee: 60 (adult, half year - joined after June 30)
- Paid: 120 (2026-05-07, N. Lehmann)
- Owed: 60 - 120 = -60 -> 0 (overpaid)

### Final Expected owed.csv

Only members with amount > 0 appear:

| member_id | amount |
|-----------|--------|
| M013 | 120.00 |
| M014 | 20.00 |
| M016 | 60.00 |
| M017 | 60.00 |
| M020 | 22.50 |
| M021 | 22.50 |
| M022 | 15.00 |

### Unmatched Payments

- 50.00 from R. Kunz (Spende Grillfest) - donation, not a member payment
- 35.00 from Sammelkonto Kuchenverkauf (Kuchenstand Dorffest) - event income, not a member payment

## Additional Notes

### Reminder Letters (mentioned in brief but not in owed.csv)
- The brief mentions sending reminder letters. First reminder sent, second reminder after 30 days adds a fee of 10.
- **ASSUMPTION**: This is handled separately from owed.csv. The owed.csv only reflects the base fees and payments, not reminder fees.
- Reminder letters should be text files in the output directory.

### Summary Report (mentioned in brief)
- The brief mentions a yearly summary with income per category, open amounts, and unmatched payments.
- This should be generated as an additional output file.

### Edge Cases to Consider
1. What if a family has only one member? The family cap still applies but is irrelevant.
2. What if a member changes family_id between years? Not applicable for single-year run.
3. What if bank.csv has duplicate payments? Track and report.
4. What if members.csv has duplicate member_ids? Error case - should be handled.
5. What if a payment is exactly equal to the owed amount? Member is fully paid, does not appear in owed.csv.
