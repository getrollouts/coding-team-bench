#!/usr/bin/env python3
"""Create the SPEC.md file."""

content = """# SPEC.md - Sports Club Membership Fee Manager

## Overview
A program that processes member data and bank payments to determine what each member owes.

## Input Files
1. members.csv: Member information with columns: member_id, name, birth_date, address, email, joined, family_id, status
2. bank.csv: Bank payment records with columns: date, amount, sender, reference
3. Output directory: All output files go here.

## Fee Rules
- Regular adults (18+): 120 per year
- Children/teenagers (under 18): 60 per year
- Students: 80 per year
- Pensioners: 80 per year
- Honorary members: 0 (free)
- Family cap: A family never pays more than 260 total
- Half-year rule: Members who join after June 30 pay half the fee for that year

## Payment Matching
- Match payments by member_id in reference field
- Match payments by normalized name in sender or reference
- Match family payments by family name (e.g., Familie Huber)
- Handle misspelled names, partial payments, overpayments
- Track unmatched payments separately

## Output Files
1. owed.csv: member_id, amount - only members who still owe money
2. Reminder letters: text files for members who haven't fully paid
3. Yearly summary: income per category, outstanding, unmatched payments

## Program Interface
- bash run.sh <members.csv> <bank.csv> <output_dir>
"""

with open('SPEC.md', 'w') as f:
    f.write(content)
print('SPEC.md written successfully')
