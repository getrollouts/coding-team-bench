# SPEC: Sports Club Membership Fee Calculator

## Overview
A program to calculate membership fees for a small sports club and track payments.

## Input Files
### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status
- member_id: unique identifier (M001, M002, etc.)
- name: full name
- birth_date: date of birth (YYYY-MM-DD)
- address: postal address
- email: email address
- joined: date joined (YYYY-MM-DD)
- family_id: family identifier (can be empty for non-family members)
- status: regular, student, pensioner, honorary

### bank.csv
Columns: date, amount, sender, reference
- date: payment date (YYYY-MM-DD)
- amount: payment amount
- sender: sender name
- reference: payment reference text

## Fee Calculation Rules
1. Regular members (adults, 18+): 120
2. Children/teenagers under 18: 60
3. Students: 80
4. Pensioners: 80
5. Honorary members: 0 (pay nothing)
6. Family cap: A family never pays more than 260 in total
7. Late joiners: Anyone who joins after June 30th pays half for that year
8. Age calculation: Based on birth_date relative to current year

## Payment Matching Rules
1. Match payments by:
   - Member number in reference (e.g., M005)
   - Sender name matching member name (with possible misspellings)
   - Family name in reference (e.g., Familie Huber)
2. Handle:
   - Misspelled names
   - Split payments (same person paying in parts)
   - Overpayments (paying more than owed)
   - One parent paying for whole family
   - Unmatched payments (no member found)

## Output Files
### owed.csv
Columns: member_id, amount
- One line per member who still owes money
- amount = what they owe after all payments are applied

### Reminder Letters
- Text files in output_dir
- First reminder: friendly reminder of outstanding amount
- Second reminder (30 days after first): adds 10 fee
- Letters should be sent to members' email addresses

### Yearly Summary
- Income per category
- What is still open (outstanding amounts)
- List of unmatched payments

## Special Cases
1. Family payments: if one family member pays, it counts for the whole family
2. Split payments: multiple payments from same person/family are summed
3. Overpayments: can offset other family members' dues
4. Unmatched payments: listed in summary, not assigned to any member
5. Data safety: program should not lose data if interrupted

## Assumptions
1. Current year for fee calculation is 2026 (based on example data dates)
2. Age is calculated as of January 1st of the current year
3. After June means joined after June 30th
4. Family cap applies at family level, not individual level
