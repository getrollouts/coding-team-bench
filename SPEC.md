# SPEC.md - Club Fee Calculator Specification

## 1. Overview

The program reads a members CSV and a bank payments CSV, calculates how much each member owes for the yearly membership fee, matches bank payments to members, and produces an owed.csv listing every member who still owes money.

## 2. Membership Categories and Fees

### 2.1 Base Fees

| Category | Fee |
|---|---|
| Adult (regular, age 18+) | 120 CHF |
| Child / Teenager (under 18) | 60 CHF |
| Student | 80 CHF |
| Pensioner | 80 CHF |
| Honorary member | 0 CHF |

### 2.2 Age Determination

- For members with status regular, student, or pensioner (i.e., not honorary), age is calculated from birth_date as of the current year (the year from bank payment dates).
- If the member's age on their birthday in the current year is under 18, they pay the child rate of 60 CHF.
- If the member's age is 18 or over, the default fee is 120 CHF, unless they are a student (80) or pensioner (80).
- The status column in members.csv explicitly indicates student, pensioner, honorary, or regular.

### 2.3 Honorary Members

- Members with status = honorary pay 0 CHF regardless of age, family, or joining date.
- They do not appear in owed.csv (they owe nothing).

## 3. Family Cap

- Members with the same non-empty family_id belong to the same family.
- The total fee for all members in a family is capped at 260 CHF.
- If the sum of individual fees for a family exceeds 260, the family's total obligation is reduced to 260.
- Individual member amounts within a family are reduced proportionally so that they sum to the cap.
  - Reduction factor = min(family_total, 260) / family_total
  - Each member's effective amount = individual_amount * reduction_factor
- Family payments (identified by "Familie <name>" in the reference field) are applied to the family as a whole and then distributed proportionally among family members based on their effective (post-cap) amounts.

## 4. Half-Year Rule (Joining After June)

- If a member's joined date is after 30 June (i.e., joined > 2026-06-30 for the 2026 year), they pay half their normal fee for that year.
- Members who join on or before 30 June pay the full fee.
- The half-year rule applies to all fee categories (adult, child, student, pensioner), but not to honorary members (who pay 0 regardless).
- Example: A student who joins in August pays 40 CHF (half of 80).

## 5. Bank Payment Matching

### 5.1 General Rules

- Each bank payment row has: date, amount, sender, reference.
- The program must match each payment to one or more members (or families).
- Unmatched payments (donations, unknown senders) are recorded but do not affect any member's owed amount.

### 5.2 Matching Strategies (applied in priority order)

1. Member ID in reference: If the reference field contains a member ID (e.g., M005, M014), the payment is matched to that member.
2. Family payment: If the reference contains "Familie" (case-insensitive), the payment is matched to the family whose members' names match the family name in the reference.
3. Sender name matching: The sender name is matched against member names using fuzzy matching:
   - Normalize names: remove umlauts (u, o, a), convert to lowercase, strip leading titles (Hr., Fr., Dr., etc.)
   - Match against full member name and email.
   - Handle abbreviated names (e.g., "S. Meier" matches "Sandra Meier").
   - Handle reversed names (e.g., "Baumann Kevin" matches "Kevin Baumann").
   - Handle partial/name-only matches (e.g., "Hr. Weber" with reference "Beitrag Urs" matches "Urs Weber").
4. Unmatched: If no match is found, the payment is recorded as unmatched.

### 5.3 Split Payments

- A member (or family) may pay in multiple installments (e.g., "Beitrag Teil 1", "Beitrag Teil 2", "Teilzahlung", "Rest Familie").
- All payments matching the same member/family are summed.
- Overpayments are allowed: if a member pays more than they owe, their owed amount is 0 (they do not get a refund).

### 5.4 Overpayments

- If total payments for a member exceed their owed amount, the owed amount is set to 0.
- Overpayments are not redistributed to other members.

### 5.5 Payments That Cannot Be Assigned

- Payments that cannot be matched to any member or family are recorded as unmatched.
- These payments do not affect any member's owed amount.
- Examples: donations ("Spende"), event income ("Kuchenstand Dorffest").

## 6. Output: owed.csv

- The file owed.csv must have exactly two columns: member_id and amount.
- It lists only members who still owe money (amount > 0).
- Members with amount = 0 (fully paid, honorary, or overpaid) are not included.
- The amount column contains the remaining amount owed, rounded to 2 decimal places.
- Rows should be sorted by member_id.

## 7. Reminder Letters (Secondary Output)

- For each member who still owes money, a reminder letter is generated as a text file in the output directory.
- If a member still hasn't paid 30 days after the first reminder, a second reminder is sent with an additional fee of 10 CHF.

## 8. Yearly Summary (Secondary Output)

- A yearly summary is generated in the output directory containing:
  - Income per category (adult, child, student, pensioner, honorary)
  - Total amount still open (total owed)
  - List of unmatched payments

## 9. Special Cases

### 9.1 Misspelled Names
- The program must handle misspelled names in bank references (e.g., "Mueller" instead of the umlaut version, "Schmidt" instead of "Schmid").
- Normalization (removing umlauts, case-insensitive matching) is used to handle these cases.

### 9.2 Member Numbers in Payment Text
- If the reference contains a member number (e.g., "M005"), it takes priority over name matching.

### 9.3 Family Payments
- Family payments are identified by the word "Familie" in the reference field.
- The family name in the reference must match the names of members in that family.
- Family payments are distributed proportionally among family members based on their effective (post-cap) amounts.

### 9.4 Edge Cases
- Members with no email address (empty email field) must still be matched by name.
- Members with empty family_id are treated as individuals.
- The program must handle members who join in the current year and apply the half-year rule if they join after June 30.

## 10. Assumptions

1. Year context: The program uses the year from the bank payment dates (or current year) as the reference year for fee calculation.
2. Age calculation: Age is calculated as of the member's birthday in the reference year. A member is "under 18" if their age on their birthday is less than 18.
3. Joining date boundary: "After June" means joined > 2026-06-30. A member joining on 2026-06-30 pays the full fee.
4. Family cap application: The family cap is applied to the total obligation, not the total paid. Individual amounts are reduced proportionally to achieve the cap.
5. Payment distribution: Family payments are distributed proportionally among family members based on their effective (post-cap) amounts.
6. Reminder timeline: The 30-day reminder rule is based on the current date relative to the first reminder date.
7. Currency: All amounts are in CHF, represented as decimal numbers.
8. CSV format: The program expects standard CSV files with headers.
