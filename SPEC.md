# SPEC: Club Fee Management Program

## Overview
A program to manage club membership fees, track payments, and generate reports.

## Input Files
1. members.csv: Member information
2. bank.csv: Bank payment records

## Output Files
- owed.csv: Columns member_id and amount
- Reminder letters as text files
- Yearly summary

## Fee Rules
1. Regular adults (status=regular, age >= 18): 120 per year
2. Children/teenagers under 18 (status=regular, age < 18): 60 per year
3. Students (status=student): 80 per year
4. Pensioners (status=pensioner): 80 per year
5. Honorary members (status=honorary): 0 per year
6. Family cap: A family never pays more than 260 in total
7. Late joining: Members who join after June 30th pay half for that year
8. Age is calculated as of January 1st of the current year

## Payment Matching
- Match using member ID in reference
- Match using name with tolerance for misspellings
- Match using family name
- Handle split payments and overpayments
- Unmatched payments are flagged

## Command Line Interface
bash run.sh <members.csv> <bank.csv> <output_dir>

## Assumptions
- Current year is 2026 (based on example data)
- Family cap applies after individual fees are calculated
- Atomic writes to prevent data loss