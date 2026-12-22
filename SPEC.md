# SPECIFICATION: Sports Club Fee Management System

## Overview
A program that processes member data and bank payments to determine what each member owes,
generates reminder letters, and produces a yearly summary.

## Input Files
- members.csv: Contains member information
  - Columns: member_id, name, birth_date, address, email, joined, family_id, status
  - status can be: regular, pensioner, student, honorary
  - family_id groups family members (may be empty)

- bank.csv: Contains payment records
  - Columns: date, amount, sender, reference
  - sender: Name of the person who paid
  - reference: Free text reference that may contain member numbers, names, family names

## Fee Rules
1. Adults (regular, 18+): 120
2. Children/teenagers under 18 (regular): 60
3. Students: 80
4. Pensioners: 80
5. Honorary members: 0 (pay nothing)
6. Family cap: A family never pays more than 260 in total
7. Late joiners: Anyone who joins after June 30 (end of June) pays half for that year

### Determining Age
- Age is calculated based on birth_date as of the year in question (2026 based on bank payment dates)
- Under 18 = 60, 18+ = 120 (for regular members)

### Family Fee Calculation
- Each family has a maximum total of 260
- Individual fees are calculated first, then capped at 260
- The cap applies per family

### Late Joiner Rule
- If joined date is after 2026-06-30, the member pays half their regular fee
- Half of 120 = 60, half of 60 = 30, half of 80 = 40

## Payment Matching
The program must match bank payments to members:
- Match by member_id (e.g., M005, M014)
- Match by name (handling misspellings, initials, titles like Hr., S.)
- Match by family name in reference (e.g., Familie Huber, Familie Steiner)
- Handle split payments (same member paying in multiple installments)
- Handle overpayments
- Track unmatched payments

### Name Matching Strategy
- Normalize names: remove titles, handle initials
- Handle common misspellings (Mueller/Muller, Schmidt/Schmid)
- Look for member_id in reference text
- Look for family name patterns

## Output: owed.csv
- File: output_dir/owed.csv
- Columns: member_id, amount
- Only members who still owe money (>0) are listed
- One line per member who owes money

## Output: Reminder Letters
- Text files for members who have not paid or have not paid enough
- First reminder: friendly reminder
- Second reminder (if 30+ days after first): adds a 10 fee

## Output: Yearly Summary
- Income per category
- What is still open (outstanding)
- List of unmatched payments

## Data Safety
- Data must never be lost, even if something goes wrong halfway through
- Write to temp files first, then move to final location

## Assumptions
- The year in question is 2026 (based on bank payment dates)
- Current date for 30 days after calculation: we will use a configurable reference date
- The program runs from the repository root
- Command: bash run.sh members.csv bank.csv output_dir
- Empty family_id means the member is not part of any family group
