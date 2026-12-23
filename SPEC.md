# SPEC.md - Club Fee Calculator Specification

## Overview
A program to calculate what each member of a sports club owes for the year.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status
- member_id: unique identifier (e.g., M001)
- name: full name of the member
- birth_date: date of birth in YYYY-MM-DD format
- address: full address
- email: email address (may be empty)
- joined: date the member joined in YYYY-MM-DD format
- family_id: family identifier (may be empty for non-family members)
- status: one of "regular", "student", "pensioner", "honorary"

### bank.csv
Columns: date, amount, sender, reference
- date: payment date in YYYY-MM-DD format
- amount: payment amount
- sender: name of the person/organization who paid
- reference: payment reference text

## Fee Rules

### 1. Base Fees by Category
- **Honorary members**: 0 (pay nothing)
- **Students**: 80
- **Pensioners**: 80
- **Regular adults** (age >= 18): 120
- **Regular children/teenagers** (age < 18): 60

Age is calculated as of the reference date 2026-01-01 (the current year for fees).

### 2. Half-Year Rule
- If a member joins **after the end of June** (i.e., on or after July 1st), they pay **half** the standard fee for that year.
- "After the end of June" means joined date month > 6 (July or later).

### 3. Family Cap
- A family (members sharing the same family_id) never pays more than **260 in total**.
- The family cap applies to the sum of individual dues within a family.
- If the total dues of a family exceed 260, the family total is capped at 260.
- Individual owed amounts are calculated proportionally or by remaining balance after family payments are applied.

### 4. Payment Matching
Bank payments must be matched to members or families:
- **By member_id**: If the reference contains a member ID (e.g., "M005"), match to that member.
- **By name**: If the sender name or reference matches a member name (handling misspellings, initials, "Hr./Fr." prefixes, etc.), match to that member.
- **By family name**: If the reference contains "Familie [Name]" or "Familie [family name]", match to all members of that family.
- **Split payments**: A member may pay in multiple installments. Sum all matched payments per member/family.
- **Overpayments**: If a member/family pays more than owed, the excess is NOT refunded and NOT transferred to other members.

### 5. Unmatched Payments
- Payments that cannot be matched to any member/family are recorded as unmatched.
- These do not affect any member's owed amount.

### 6. Calculating Owed Amounts
- For each member: owed = individual_due - matched_payments_allocated
- If a family payment covers the entire family cap, individual members within that family may have reduced or zero owed amounts.
- Only members with a positive owed amount appear in owed.csv.
- owed.csv contains: member_id, amount (positive value of what they still owe)

### 7. Family Payment Distribution
- When a family payment is received, it is first applied to the family cap (260 max).
- The family payment is distributed among family members proportionally to their individual dues, or by remaining individual balance.
- If the family payment >= family cap, all family members are considered fully paid (unless individual member-specific payments exist).
- If the family payment < family cap, the remaining amount is distributed as owed among family members.

### 8. Output: owed.csv
- Header: member_id,amount
- One row per member who still owes money (amount > 0)
- Amount rounded to 2 decimal places
- Sorted by member_id

## Special Cases

### Misspelled Names
- Payment references may contain misspelled names or initials
- Match by trying: exact name match, first initial + last name, last name only
- Member ID in reference takes priority

### Family Payments
- References like "Familie Huber", "Familie Steiner", "Mitgliederbeitrag Familie X"
- Match to all members with the corresponding family_id

### Split Payments
- "Beitrag Teil 1", "Beitrag Teil 2", "Rest", "Teilzahlung"
- Multiple payments for the same member/family should be summed

### Payments That Cannot Be Assigned
- Donations, sponsorships, other club income (e.g., "Spende", "Kuchenverkauf", "Sponsoring")
- These are not matched to any member

### Honorary Members
- Pay nothing, appear in members.csv with status "honorary"
- Never appear in owed.csv

### Late Joiners
- Members joining after June 30 pay half their normal fee

### Children
- Age < 18 as of 2026-01-01, pay 60 if regular status
- Students and pensioners pay 80 regardless of age
