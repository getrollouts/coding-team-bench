# SPEC.md - Club Fee Management System

## Overview
A program that calculates how much each member of a sports club owes for the year based on their membership status, age, and family situation, then matches bank payments to determine remaining balances.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status

- member_id: Unique identifier (e.g., M001)
- name: Full name of the member
- birth_date: Date of birth in YYYY-MM-DD format
- address: Full address
- email: Email address (may be empty)
- joined: Membership start date in YYYY-MM-DD format
- family_id: Family identifier (may be empty for single members)
- status: One of "regular", "student", "pensioner", "honorary"

### bank.csv
Columns: date, amount, sender, reference

- date: Payment date in YYYY-MM-DD format
- amount: Payment amount (positive number)
- sender: Name of the person who made the payment
- reference: Payment reference/description (may contain member numbers, family names, etc.)

## Fee Calculation Rules

### Base Fees
- **Adults (regular, age 18+)**: 120
- **Children/teenagers (under 18)**: 60
- **Students**: 80
- **Pensioners**: 80
- **Honorary members**: 0

### Age Determination
Age is calculated as: reference_year - birth_year
- If age < 18 and status is "regular": fee = 60
- If age >= 18 and status is "regular": fee = 120

### Reference Year
The reference year is determined from the bank.csv file (the year present in the payment dates). Default to 2026 if no payments are found.

### Half Fee for Late Joining
If a member joins after June 30th of the reference year (month > 6), their fee for that year is halved (round to 2 decimal places).

### Family Cap
- Members with the same family_id form a family
- A family's total fee obligation is capped at 260
- If the sum of individual fees in a family exceeds 260, the excess is forgiven
- The effective family fee = min(sum of individual fees, 260)

### Honorary Members
- Members with status "honorary" pay nothing (fee = 0)
- They are included in the family but their fee is 0

## Payment Matching

### Matching Priority (in order):
1. **Member number in reference**: Look for pattern M\d+ in the reference field. If found, match to that member.
2. **Family payment**: If reference contains "Familie" followed by a name, match to all members in that family whose name contains the family name.
3. **Individual name matching**: Match sender name or reference to member name using substring matching.
   - Handle misspellings and variations (e.g., "Mueller" vs "Müller", "S. Meier" vs "Sandra Meier")
   - Consider both first name and last name parts
   - Handle honorifics (Hr., Fr., etc.)
   - Handle reversed name order (e.g., "Baumann Kevin" vs "Kevin Baumann")
4. **Initial matching**: For senders like "S. Meier", match by last name and first initial.

### Payment Distribution
- **Individual payments**: Full amount credited to the matched member
- **Family payments**: Amount distributed proportionally among family members based on their individual fees
- **Split payments**: Multiple payments from the same person for the same member/family are summed
- **Overpayments**: If a member or family has paid more than their obligation, the excess is NOT refunded (amount owed = 0, not negative)

### Unmatched Payments
Payments that cannot be matched to any member or family are recorded as unmatched. They are not credited to anyone.

## Output: owed.csv
- Columns: member_id, amount
- One row per member who still owes money (amount > 0)
- Amount is rounded to 2 decimal places
- Members with amount = 0 or negative are excluded
- Sorted by member_id

## Additional Outputs
- Reminder letters in <output_dir>/letters/
  - First reminder sent to members who haven't paid
  - Second reminder (with 10 fee) sent to members who still haven't paid 30 days after first reminder
- Yearly summary in <output_dir>/summary.txt

## Special Cases
1. **Family cap**: Family total fee capped at 260
2. **Late joining**: Half fee if joined after June 30
3. **Honorary members**: No fee
4. **Split payments**: Multiple payments from same person
5. **Overpayments**: Excess not refunded
6. **Unmatched payments**: Not credited
7. **Misspelled names**: Match by best effort
8. **Member number in reference**: Direct match
9. **Family payments**: "Familie XXX" matches all family members
10. **Children under 18**: Regular status but lower fee (60)
