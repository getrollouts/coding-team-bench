# Specification for Sports Club Fee Management System

## Overview
This program processes member data and bank payments to determine what each member owes for the yearly membership fee.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status

### bank.csv
Columns: date, amount, sender, reference

## Fee Rules

### Base Fees by Category
- Adults (regular status): 120
- Children/Teenagers under 18 (regular status): 60
- Students: 80
- Pensioners: 80
- Honorary members: 0

### Age Determination
- A member is a child if under 18 on January 1st of the fee year

### Late Joining Discount
- Members who join after June 30th pay half the regular fee for that year

### Family Cap
- A family never pays more than 260 in total
- Applied after calculating individual fees
- If total exceeds 260, reduce proportionally

### Honorary Members
- Pay 0 CHF, not subject to family cap

## Payment Matching

### Matching Priority
1. Member number in reference (M001, M002, etc.)
2. Family payment ("Familie ..." matches all members in family)
3. Sender name matching (case-insensitive, handle misspellings)
4. Unassignable if no match found

### Name Matching
- Case-insensitive
- Handle prefixes: Hr., Fr., S., N.
- Handle reversed names
- Normalize umlauts (u -> ue, o -> oe, a -> ae)

## Output Files

### owed.csv
- Columns: member_id, amount
- Only members who still owe money (amount > 0)
- Sorted by member_id

### Reminder Letters
- In <output_dir>/letters/
- First reminder: friendly notice
- Second reminder (30 days after first): adds 10 CHF fee

### Summary
- In <output_dir>/summary.txt
- Income per category, outstanding total, unassignable payments

## Special Cases
1. Misspelled names
2. Member number in payment text
3. Family payments
4. Split payments
5. Overpayments
6. Unassignable payments
7. Late joiners (half fee)
8. Family cap (max 260)
9. Honorary members (free)

## Assumptions
1. Fee year is 2026
2. After June means after June 30th
3. Family cap applies to non-honorary members only
4. When family cap applies, reduce proportionally
5. Only members with amount > 0 in owed.csv
6. Umlauts normalized for matching

## Program Entry Point
bash run.sh <members.csv> <bank.csv> <output_dir>

## Dependencies
- Python 3.13
- Standard library
- pandas
- duckdb

## Output Format
- owed.csv: member_id,amount (one line per member with amount > 0)
- Letters: text files in <output_dir>/letters/
- Summary: text file in <output_dir>/summary.txt

## Payment Application
- Payments reduce what members owe
- Split payments accumulate
- Overpayments are noted but not refunded
- Family payments reduce family debt
