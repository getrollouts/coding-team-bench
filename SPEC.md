# Specification: Club Fee Calculator

## Rules

### Member Categories and Fees
1. Regular adults (status=regular, age >= 18): 120 CHF
2. Children/teenagers (status=regular, age < 18): 60 CHF
3. Students (status=student): 80 CHF
4. Pensioners (status=pensioner): 80 CHF
5. Honorary members (status=honorary): 0 CHF

### Age Calculation
- Age is calculated as of January 1 of the reference year (2026).
- A person is under 18 if their birth date is after 18 years before Jan 1 2026.

### Family Cap
- A family (members sharing the same family_id) never pays more than 260 CHF in total.
- The family cap applies after calculating individual fees.
- If the total family fee exceeds 260, it is capped at 260.
- The cap is distributed among family members proportionally based on their individual fees.

### Late Joining
- Members who join after the end of June (joined date month > 6 or joined date day > 30 in June) pay half the regular fee for that year.
- "After the end of June" means joined date > June 30 of the reference year.

### Payment Matching
Payments in the bank CSV must be matched to members:
- Member number: If the reference field contains M001 style member numbers, match directly.
- Family payment: If the reference contains "Familie" followed by a family name, match all members in that family.
- Name matching: If the sender name matches (fuzzy/loose matching) the member name, match that member.
- Partial payments: A member can pay in multiple installments.
- Overpayments: If a member pays more than they owe, the excess is used within the family.
- Unmatched payments: Payments that cannot be matched to any member are recorded separately.

### Output
- owed.csv: Contains member_id and amount for members who still owe money (amount > 0).
- amount is the remaining amount owed after applying all matched payments.

### Special Cases
- Misspelled names in bank references should still be matched.
- Member numbers in payment text take precedence over name matching.
- Familie [Name] references match all members in the corresponding family.
- Split payments are summed for the same member.
- Overpayments by a family member can cover other family members dues within family cap.
- Payments that cannot be assigned to any member are logged but do not affect owed amounts.

## Assumptions
- The reference year is 2026.
- A person is considered a child if their age on January 1 of the reference year is under 18.
- Family cap: the total for a family is capped at 260.
- When a family member pays for the whole family, the payment is applied to reduce the family total.
- If a family member overpays, the excess does not carry over to other families.
- Second reminder fee of 10 CHF is not part of the owed.csv calculation.

## File Format

members.csv: member_id,name,birth_date,address,email,joined,family_id,status
bank.csv: date,amount,sender,reference
owed.csv: member_id,amount
