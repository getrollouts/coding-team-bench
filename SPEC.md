# Specification: Club Fee Calculator

## Overview
A program that calculates how much each club member owes for the annual fee.

## Input Files

members.csv: member_id, name, birth_date, address, email, joined, family_id, status
bank.csv: date, amount, sender, reference

## Membership Categories and Fees

- Adults (regular, 18+): 120
- Children/teens under 18 (regular): 60
- Students: 80
- Pensioners: 80
- Honorary members: 0

## Half-Year Rule

If a member joins after June 30 (July 1 or later), they pay half the fee.
Joining on or before June 30: full fee.

## Family Cap

All members of the same family (same family_id) have a combined maximum fee of 260.
Family total owed = min(sum of individual fees, 260)

## Payment Matching

1. Match by member ID in reference (e.g., M005)
2. Match by family name in reference (Familie X)
3. Match by sender name to member names
4. Unmatched payments are unassignable

## Output

owed.csv: member_id, amount
Only members with amount > 0 are listed.

## Family Debt Distribution

When a family pays partial amount, each member owes proportionally.
If family paid >= family total owed, all members owe 0.
