# Specification: Club Fee Calculation Program

## Overview

This program calculates what each member of a sports club owes for the current year (2026), based on:
- A member list (members.csv)
- Bank payment records (bank.csv)

It produces an `owed.csv` file listing members who still owe money.

## Member Categories and Fees

### Fee Structure

| Category | Fee | Description |
|----------|-----|-------------|
| Regular adult | 120 CHF | Members aged 18+, not student, not pensioner, not honorary |
| Child/Teenager (under 18) | 60 CHF | Members under 18 years old on January 1 of the current year |
| Student | 80 CHF | Members with status "student" |
| Pensioner | 80 CHF | Members with status "pensioner" |
| Honorary member | 0 CHF | Members with status "honorary" |

### Age Calculation

- Age is calculated as of January 1 of the current year (2026).
- A member is under 18 if their 18th birthday has not yet occurred as of January 1, 2026.
- For example, a member born on 2008-12-31 is 17 on January 1, 2026, so they pay 60.
- A member born on 2009-01-01 is 16 on January 1, 2026, so they pay 60.
- A member born on 2007-12-31 is 18 on January 1, 2026, so they pay 120 (adult).

### Half-Fee Rule for Late Joiners

- If a member joins **after the end of June** (i.e., on July 1 or later) in the **current year** (2026), they pay half the standard fee for that year.
- This applies only to members whose `joined` date is in 2026 and has month >= 7.
- Members who joined in previous years pay the full fee regardless of their join date.
- Half fees: adult = 60, child = 30, student = 40, pensioner = 40.

**Assumption:** The half-fee rule applies only to the current year (2026). Members who joined in previous years pay the full annual fee.

### Family Cap

- Members with a non-empty `family_id` belong to a family.
- The total fee for a family is capped at **260 CHF**.
- If the sum of individual fees for all family members exceeds 260, the family pays only 260.
- If the sum is 260 or less, the family pays the sum.
- Members without a `family_id` (or with empty `family_id`) pay individually with no cap.

### Family Payment Distribution

- When a family payment is made (total payment for the family), it is distributed proportionally among family members based on their individual fee amounts.
- If the family payment covers the full family cap (or exceeds it), all family members are considered fully paid.
- If the family payment is partial, each family member's owed amount is reduced proportionally.
- Individual payments to specific family members are applied after family payments.
- **Important:** Individual payments to family members are separate from family payments. A family payment reduces the owed amount for ALL family members proportionally. Individual payments only affect the specific member.

## Bank Payment Processing

### Payment Matching Priority

Payments from the bank file are matched to members in the following order:

1. **Family payments**: If the reference contains "Familie [Name]" or "Fam. [Name]" (case-insensitive), the payment is attributed to the family whose last name matches. The family is identified by the last name of the first member in the family.

2. **Member ID in reference**: If the reference contains a member ID (e.g., "M005"), the payment is attributed to that member.

3. **Sender name matching**: If the sender name matches a member's name (with fuzzy matching for typos), the payment is attributed to that member. The matching handles:
   - Exact name matches
   - First name + last name order (e.g., "Anna Huber")
   - Last name + first name order (e.g., "Huber Anna")
   - Initials (e.g., "A. Huber", "H. Anna")
   - Misspelled names (fuzzy matching with >= 85% similarity for last names)
   - Umlaut normalization (a for ae, o for oe, u for ue, ss for ss)

4. **Unassignable payments**: Payments that cannot be matched to any member or family are ignored (not attributed to anyone).

### Payment Matching Details

- **Family name matching**: The family name is extracted from the reference text after "Familie" or "Fam." and matched against the last name of the first member in each family (with umlaut normalization).
- **Member ID matching**: The pattern M followed by digits is searched in the reference text. The member ID must exist in the member list.
- **Name matching**: Names are normalized (lowercase, umlauts removed, periods removed) before matching. Both "FirstName LastName" and "LastName FirstName" orderings are tried. When the first name is an initial (1-2 characters), an exact last name match is required. For longer first names, substring matching is used.
- **Fuzzy matching**: For last names with typos (e.g., "Siegrst" vs "Siegrist"), a similarity threshold of 85% is used. Similarity is calculated as the ratio of matching characters.

## Output

### owed.csv

- Header: `member_id,amount`
- One row per member who still owes money (amount > 0)
- Amount is rounded to 2 decimal places
- Members with 0 or negative owed (overpaid) are not included
- Rows are ordered by member_id

## Special Cases

### Overpayments

- If a member pays more than they owe, their owed amount is capped at 0 (not negative).
- Overpayments are not refunded or carried over to the next year.

### Unassignable Payments

- Payments that cannot be matched to any member or family are ignored.
- Examples: donations, sponsorships, event sales (e.g., "Kuchenstand", "Sponsoring", "Spende").

### Split Payments

- Members can pay in multiple installments (e.g., "Beitrag Teil 1", "Beitrag Teil 2").
- All payments to a member are summed.

### Family Split Payments

- Families can pay in multiple installments (e.g., "Familie Rueegg Teil 1", "Familie Rueegg Rest").
- All family payments for a family are summed before applying the family cap.

## Assumptions

1. The current year is 2026. All fee calculations are for this year.
2. The half-fee rule only applies to members who join after June 30, 2026.
3. Family payments are applied before individual payments. If a family pays the cap, all family members are considered paid regardless of individual payments.
4. Individual payments to family members are still tracked and applied even if the family has already paid the cap.
5. The program processes bank payments in order, but the order does not affect the final result (all payments are summed).
6. Honorary members pay nothing and are excluded from family fee calculations (their fee is 0).
7. The family cap of 260 applies to the sum of individual fees (not the sum of actual owed amounts after individual payments).
