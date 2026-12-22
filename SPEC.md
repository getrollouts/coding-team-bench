# Specification

## Overview
This program processes a members list and bank payments to determine what each member owes for the annual club fee.

## Input Files

### members.csv
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

### bank.csv
Columns: `date`, `amount`, `sender`, `reference`

## Fee Rules

### Base Fees by Category
- **Regular adults**: 120 CHF
- **Children and teenagers under 18**: 60 CHF
- **Students**: 80 CHF
- **Pensioners**: 80 CHF
- **Honorary members**: 0 CHF

### Determining Age Category
- Age is calculated based on birth_date relative to the current year (2026, based on the example data).
- A member is considered a child/teenager if they are under 18 years old on December 31 of the current year.
- A member is considered a student if their `status` field is "student".
- A member is considered a pensioner if their `status` field is "pensioner".
- A member is considered an adult if their `status` field is "regular" and they are 18 or older.
- A member is considered an honorary member if their `status` field is "honorary".

**Assumption**: The "status" field takes precedence over age-based classification. If a member has status "student" or "pensioner", that status determines their fee regardless of age. If status is "regular", then age determines the fee (under 18 = 60, 18+ = 120).

### Family Cap
- Members with the same `family_id` belong to the same family.
- The total fee for a family is capped at 260 CHF.
- If the sum of individual fees within a family exceeds 260, the family's total obligation is 260.
- If the sum of individual fees within a family is less than or equal to 260, the family's total obligation is the sum of individual fees.

### Late Joiners (After End of June)
- Members who join after the end of June (i.e., on or after July 1st) pay half the standard fee for that year.
- "After the end of June" means the `joined` date is strictly after June 30th (July 1st or later).
- This applies to all categories (adult, child, student, pensioner) but not honorary members (who pay 0 regardless).

**Assumption**: The fee reduction for late joiners is applied before the family cap calculation.

### Honorary Members
- Honorary members pay nothing (0 CHF).
- This is independent of all other rules (age, joining date, family).

## Payment Processing

### Matching Payments to Members
Payments in bank.csv must be matched to members using the following rules (in order of priority):

1. **Member ID in reference**: If the reference field contains a member ID (e.g., "M005"), match to that member.
2. **Family payment**: If the reference contains "Familie" followed by a family name, match to all members in that family.
3. **Sender name matching**: Match the sender name to member names using fuzzy matching:
   - Ignore diacritics/umlauts (e.g., "Mueller" matches "Müller").
   - Ignore titles and honorifics (e.g., "Hr." for Herr, "Fr." for Frau).
   - Handle reversed names (e.g., "Baumann Kevin" matches "Kevin Baumann").
   - Handle partial names (e.g., "S. Meier" matches "Sandra Meier").
   - Handle shortened names (e.g., "P. Steiner" matches "Patrick Steiner").

### Payment Allocation
- **Family payments**: Applied to the family's total balance. If the family has already paid 260 or more, additional family payments are treated as overpayments (not refunded).
- **Individual payments**: Applied to the individual member's balance.
- **Split payments**: If a member pays in multiple installments, all payments are summed.
- **Overpayments**: If a member or family has paid more than they owe, the excess is not refunded. The member's owed amount is 0.
- **Unmatched payments**: Payments that cannot be matched to any member or family are recorded as unmatched and reported in the summary.

### Handling Family Payments
- When a family payment is received, it reduces the family's total balance.
- If the family's total balance becomes 0 or negative (overpaid), all family members are considered fully paid.
- If the family still owes money, the remaining balance is distributed equally among all family members for the purpose of owed.csv.

**Assumption**: When distributing the remaining family balance among family members for owed.csv, the balance is divided equally among all family members. Each member's owed amount is their share of the remaining family balance.

### Reminder Letters
- If a member still owes money after the first reminder, a second reminder is sent 30 days later with an additional fee of 10 CHF.
- The program should generate text files with reminder letters for each member who owes money.

**Assumption**: The program generates reminder letters based on the current date. If a member's payment is older than 30 days from a reference date, a second reminder with the 10 CHF fee is generated. For simplicity, the program will add the 10 CHF fee if the member has not paid within 30 days of the first reminder date.

## Output Files

### owed.csv
- Columns: `member_id`, `amount`
- One row per member who still owes money (amount > 0).
- Amount is rounded to 2 decimal places.

### Reminder Letters
- Text files in the output directory, one per member who owes money.
- Letters should be friendly and include the member's name, amount owed, and payment instructions.

### Summary
- A yearly summary including:
  - Income per category (adults, children, students, pensioners, honorary)
  - Total amount still open (outstanding)
  - List of unmatched payments

## Special Cases

1. **Misspelled names**: The program should handle misspelled names by ignoring diacritics and using fuzzy matching.
2. **Member numbers in payment text**: If a member ID (e.g., "M005") appears in the reference field, it takes precedence over name matching.
3. **Family payments ("Familie ...")**: Payments containing "Familie" followed by a family name are treated as family payments.
4. **Split payments**: Members may pay in multiple installments. All payments are summed.
5. **Overpayments**: Excess payments are not refunded. The member's owed amount is 0.
6. **Unmatched payments**: Payments that cannot be matched to any member are recorded and reported.
7. **Honorary members**: Always pay 0, regardless of other rules.
8. **Late joiners**: Members joining after June 30th pay half the standard fee.
9. **Family cap**: The total fee for a family is capped at 260 CHF.

## Assumptions

1. The current year is 2026 (based on example data).
2. The "status" field takes precedence over age-based classification.
3. Family payments are distributed equally among family members for owed.csv purposes.
4. A member is under 18 if their birth_date is after December 31 of (current_year - 18).
5. "After the end of June" means the joined date is July 1st or later.
6. The program adds a 10 CHF fee to second reminders if the member hasn't paid within 30 days of the first reminder.
7. Unmatched payments are not applied to any member's balance.
8. Overpayments are not refunded and do not carry over to the next year.
9. The family_id field is empty for members not in a family.
10. Name matching should be case-insensitive and ignore diacritics.
