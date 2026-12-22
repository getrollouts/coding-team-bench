# SPEC: Club Membership Fee Management System

## Overview
A program to manage a sports club's membership fees and payments.

## Input Files

### members.csv
- member_id: Unique identifier (e.g., M001)
- name: Full name of the member
- birth_date: Date of birth (YYYY-MM-DD)
- address: Full address
- email: Email address (may be empty)
- joined: Date the member joined (YYYY-MM-DD)
- family_id: Family identifier (may be empty)
- status: One of: regular, pensioner, student, honorary

### bank.csv
- date: Payment date (YYYY-MM-DD)
- amount: Payment amount (decimal)
- sender: Name of the person who sent the payment
- reference: Reference text (may contain various identifiers)

## Output Files
All outputs go to the specified output directory.

### owed.csv
- Columns: member_id, amount
- Contains one row per member who still owes money (amount > 0)
- Amount is rounded to 2 decimal places

### Reminder letters
- One letter per member who owes money
- First reminder: friendly reminder
- Second reminder (if 30+ days after first): adds a 10 fee
- Letters written as .txt files in the output directory

### Yearly summary
- Summary of income per category
- What is still open (outstanding)
- List of unmatched payments

## Fee Rules

### 1. Fee Categories
- Regular members (adults): 120 per year
- Children/teenagers under 18: 60 per year
- Students: 80 per year
- Pensioners: 80 per year
- Honorary members: 0 (free)

### 2. Age Calculation
- A member is a child/teenager under 18 if their age as of the current year (2026 based on examples) is under 18
- Age is calculated from birth_date

### 3. Family Cap
- A family never pays more than 260 in total
- Families are identified by family_id
- The family cap applies to the total amount owed by all members in the family

### 4. Late Joining Discount
- Members who join after June 30 (end of June) pay half the standard fee for that year
- After June means joined date > 2026-06-30
- This applies to the member's individual fee before family cap

### 5. Payment Matching
- Payments must be matched to members using:
  - Member ID mentioned in reference (e.g., M005, M014)
  - Sender name matching member name (with variations: misspellings, initials, order changes)
  - Family references (e.g., Familie Huber, Familie Steiner)
- Split payments: Multiple payments can be matched to the same member
- Overpayments: If a member pays more than they owe, the excess is tracked as credit
- Unmatched payments: Payments that cannot be matched to any member are listed in the summary

### 6. Payment Matching Priority
1. First, try to match by member ID in reference
2. Then try to match by sender name (normalized: case-insensitive, ignore titles)
3. For family references, match to all family members

### 7. Family Payment Handling
- When a family member pays for the whole family, the payment is applied to the family's total
- The family cap of 260 means the family's total fees are capped at 260
- Split family payments are summed and applied to the family

### 8. Second Reminder Fee
- If a member has not paid within 30 days of the first reminder, a second reminder is sent
- The second reminder adds a fee of 10

## Assumptions
- The current year is 2026 (based on example data dates)
- First reminder is sent after the bank file is processed
- The program processes all payments and calculates what each member owes
- Amounts are in Swiss Francs (CHF)
- Family cap is applied after calculating individual fees
- If a family owes more than 260, the total is capped at 260
- Honorary members always pay 0 regardless of other factors
- Unmatched payments are recorded but not assigned to any member
