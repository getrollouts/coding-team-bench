content = """# SPEC.md - Sports Club Fee Management System

## Overview
A program to manage sports club membership fees, track payments, and generate reminder letters.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status

### bank.csv
Columns: date, amount, sender, reference

## Fee Rules

### Base Fees
- Regular members (adults): 120
- Children/Teens under 18: 60
- Students: 80
- Pensioners: 80
- Honorary members: 0

### Age Calculation
- Age is calculated as of the fee year start (2026-01-01)
- Under 18: pay 60
- 18+: regular fee applies unless student/pensioner

### Family Rule
- All members in the same family (same family_id) have their fees capped at 260 total
- If total family fees exceed 260, reduce proportionally

### Late Join Rule
- Members who joined after June 30th of the fee year pay half the regular fee

### Honorary Members
- Pay nothing (0)

## Payment Matching
- Match by member ID in reference
- Match by name (handle initials, misspellings)
- Match by family name (e.g., Familie Huber)
- Unmatched payments tracked separately

## Output Files

### owed.csv
- Columns: member_id, amount
- One row per member who still owes money (amount > 0)

### Reminder Letters
- Text files in output_dir for members who owe money
- Second reminder (30 days after first): adds 10 fee

### Summary
- Income per category
- What is still open
- List of unmatched payments
"""
with open('SPEC.md', 'w') as f:
    f.write(content)
print('SPEC.md created successfully')
