# SPECIFICATION: Sports Club Fee Management System

## Overview
A program to manage a sports club's membership fees, track payments, and generate reminder letters.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status

### bank.csv
Columns: date, amount, sender, reference

## Fee Rules

### Fee Categories
- Regular adults: 120
- Children/teenagers under 18: 60
- Students: 80
- Pensioners: 80
- Honorary members: 0

### Age Calculation
- Age is calculated as of 2026 (the fee year)
- If age < 18, pay 60 (unless status overrides)

### Half-Fee Rule
- Members who join after June 30 pay half the standard fee

### Family Cap
- A family never pays more than 260 total

### Payment Matching
- Match by member_id in reference
- Match by sender name to member name
- Match by family name in reference

### Output: owed.csv
- Columns: member_id, amount
- One row per member who still owes money

### Reminder Letters
- Text files for members who owe money
- Second reminder adds 10 CHF fee after 30 days

## Assumptions
- Reference year: 2026
- Status overrides age: student/pensioner = 80, honorary = 0
- Regular adults pay 120, regular under 18 pay 60
- Half-fee applies to non-honorary members joining after June 30
- Family cap of 260 applies after individual fees calculated
