# SPEC.md - Club Fee Calculation Specification

## 1. Member Categories and Fees

### 1.1 Fee Structure
- Adults (regular members aged 18+): 120 CHF
- Children and teenagers under 18 (regular members): 60 CHF
- Students (status = student): 80 CHF
- Pensioners (status = pensioner): 80 CHF
- Honorary members (status = honorary): 0 CHF (no fee)

### 1.2 Age Calculation
- Age is calculated as of 2026 (the current year of the bank data).
- A member is considered under 18 if 2026 - birth_year < 18.
- If under 18, the member pays 60 CHF regardless of status.
- If 18 or older with status regular, pays 120 CHF.
- If 18 or older with status student or pensioner, pays 80 CHF.

### 1.3 Status Values
- regular: Standard membership, subject to age-based fee.
- student: Fixed 80 CHF fee (unless under 18, then 60 CHF).
- pensioner: Fixed 80 CHF fee.
- honorary: 0 CHF fee.

## 2. Half-Year Rule for Late Joiners

### 2.1 Rule
- Members who join after the end of June (i.e., joined on or after July 1st) pay half their annual fee for that year.
- This applies regardless of category (adult, child, student, pensioner).
- Honorary members still pay 0.

## 3. Family Rules

### 3.1 Family Identification
- Members with the same non-empty family_id belong to the same family.
- Members without a family_id (empty field) are individual members.

### 3.2 Family Cap
- A family never owes more than 260 CHF in total.
- The family cap applies to the total amount the family owes after all payments are accounted for.
- If the sum of individual fees for a family exceeds 260, the family total obligation is capped at 260.

### 3.3 Family Payment Distribution
- When a family receives a family payment (reference contains Familie), the payment is applied to the family total debt.
- When individual members of a family make payments (by member_id or name), those payments are applied to that specific member.
- Each family member owes their individual fee, reduced by any payments made on their behalf.
- The total owed by all family members cannot exceed 260.
- If the family total owed exceeds 260, reduce proportionally among family members.

## 4. Payment Matching

### 4.1 Matching by Member ID
- If the reference field contains a member ID (e.g., M005, M014), the payment is assigned to that member.
- The member ID is extracted from the reference text.

### 4.2 Matching by Name
- If the reference does not contain a member ID, try to match by sender name.
- Normalize names: remove titles (Hr., Fr., etc.), compare case-insensitively.
- The sender name is compared against member names (first name, last name, or both).
- Initials are supported: S. Meier matches a member whose first name starts with S and last name is Meier.
- Misspelled names are handled leniently (e.g., Hr. Weber matches Urs Weber).

### 4.3 Family Payments
- If the reference contains Familie followed by a family name, the payment is assigned to all members of that family.
- The family name is matched against member last names.
- Family payments reduce the family total debt.

### 4.4 Unmatched Payments
- Payments that cannot be matched to any member or family are unmatched.
- These are NOT applied to any member debt.
- Examples: donations (Spende, Sponsoring), event income (Kuchenstand, Getrankeverkauf).

### 4.5 Split Payments
- Members may pay in multiple installments.
- All payments matching a member are summed.

## 5. Output

### 5.1 owed.csv
- File: owed.csv in the output directory.
- Header: member_id,amount
- Contains one row per member who still owes money (amount > 0).
- Sorted by member_id.
- Amount is a number with two decimal places.

## 6. Special Cases

### 6.1 Honorary Members
- Honorary members pay 0 CHF and do not appear in owed.csv.

### 6.2 Children Under 18
- Regardless of status, children under 18 pay 60 CHF.

### 6.3 Overpayments
- If a member pays more than their fee, the owed amount is 0 (not negative).

### 6.4 Second Reminder Fee
- If a member still has not paid 30 days after the first reminder, a second reminder adds a fee of 10 CHF.
