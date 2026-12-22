# SPEC.md - Club Fee Management System Specification

## 1. Membership Categories and Fees

### 1.1 Fee Categories
- **Adults (regular, age >= 18)**: 120 CHF
- **Children/Teenagers (regular, age < 18)**: 60 CHF
- **Students**: 80 CHF
- **Pensioners**: 80 CHF
- **Honorary Members**: 0 CHF (no fee)

### 1.2 Age Determination
- Age is calculated as: `reference_year - birth_year`
- The reference year is determined from the bank payment dates (the year appearing in payment references, e.g., "2026")
- A member is considered under 18 if their age in the reference year is less than 18
- Note: The age calculation uses simple year subtraction. A member born in December of the reference year is still counted as having that age.

### 1.3 Status Determination
- Status is taken directly from the `status` column in members.csv
- Valid statuses: `regular`, `student`, `pensioner`, `honorary`
- If status is empty or not recognized, the member is treated as `regular`

## 2. Family Rules

### 2.1 Family Identification
- Members belong to a family if the `family_id` column is non-empty
- All members sharing the same `family_id` value belong to the same family

### 2.2 Family Cap
- A family never pays more than 260 CHF in total per year
- If the sum of individual fees for all family members exceeds 260, the family cap is 260
- If the sum of individual fees is 260 or less, the family total equals that sum

### 2.3 Family Payment Allocation
- When a family payment is received, it is allocated to family members proportionally based on their individual fees
- The total family payment is capped at 260 (the family cap)
- Individual payments made by family members are added on top of the proportional family allocation
- A family member's total owed = individual_fee - (individual_payments + proportional_family_payment)
- If a member's total allocated payment exceeds their fee, they owe 0 (no refund)

## 3. Late Joining Rule

### 3.1 Half Fee for Late Joiners
- Members who join **after the end of June** (i.e., joined in July or later, month > 6) pay half the standard fee
- "After the end of June" means the join date's month is 7 or greater
- The half fee applies to the base fee for their category:
  - Adult: 120 / 2 = 60
  - Child: 60 / 2 = 30
  - Student: 80 / 2 = 40
  - Pensioner: 80 / 2 = 40
  - Honorary: 0 (no change)

### 3.2 Joining on or before June 30
- Members who join on or before June 30 pay the full fee

## 4. Payment Matching

### 4.1 Matching Priority
Payments are matched to members/families in the following order:

1. **Member ID in reference**: If the reference contains a pattern `M###` (e.g., "M005"), the payment is assigned to that member
2. **Family payment by reference**: If the reference contains "Familie" (case-insensitive), the payment is treated as a family payment and matched to the family by finding the family name in the reference
3. **Family payment by sender**: If the reference contains "Familie" but no specific family name is found in the reference, the sender is matched to a member, and if that member belongs to a family, the payment is assigned to that family
4. **Individual payment by name**: If the reference doesn't indicate a family payment, the sender name is matched to a member

### 4.2 Name Matching Rules
- Names are normalized before comparison: converted to lowercase, umlauts replaced (ae, oe, ue, ss), common titles removed (Hr., Fr., etc.)
- Matching is done by checking if normalized sender name matches normalized member name
- The program handles:
  - Misspelled names (e.g., "Mueller" vs "Mueller" with umlaut, "Schmidt" vs "Schmid")
  - Abbreviated names (e.g., "S. Meier" matches "Sandra Meier")
  - Titles (e.g., "Hr. Weber" matches "Urs Weber")
  - Reversed names (e.g., "Baumann Kevin" matches "Kevin Baumann")
  - Partial name matches (first or last name matching)

### 4.3 Family Payment Indicators
- References containing "Familie" (case-insensitive) indicate a family payment
- Examples: "Familie Huber", "Familie Steiner", "Familie Zimmermann Teilzahlung", "Rest Familie"
- "Rest Familie" (remaining family payment) is recognized as a family payment and matched to the family of the sender

## 5. Unmatched Payments

### 5.1 Identification
- Payments that cannot be matched to any member or family are considered unmatched
- Examples: donations ("Spende Grillfest"), club income ("Kuchenstand Dorffest"), unknown senders
- Unmatched payments are NOT assigned to any member and do not affect owed amounts

## 6. Overpayments

### 6.1 Handling
- If a member pays more than their fee, the excess is NOT refunded
- The member's owed amount is simply 0 (they have paid in full)
- Overpayments are absorbed and do not offset other members' debts

## 7. Output: owed.csv

### 7.1 Format
- File: `<output_dir>/owed.csv`
- Header: `member_id,amount`
- One row per member who still owes money (amount > 0)
- Columns: `member_id` (string), `amount` (number, rounded to 2 decimal places)
- Members with owed = 0 are NOT included in the output
- Honorary members (fee = 0) are never included

### 7.2 Sorting
- Rows should be sorted by member_id

## 8. Additional Outputs (as described in BRIEF.md)

### 8.1 Reminder Letters
- Friendly reminder letters are generated as text files for members who still owe money
- If a member hasn't paid 30 days after the first reminder, a second reminder adds a fee of 10 CHF
- The BRIEF.md mentions this feature but the detailed implementation is not specified

### 8.2 Yearly Summary
- A summary for the general assembly showing:
  - Income per category
  - What is still open (outstanding amounts)
  - List of payments that couldn't be matched to anyone

## 9. Assumptions

1. **Reference Year**: The reference year for fee calculation is determined from the bank payment dates. In the example, payments are dated 2026, so the reference year is 2026.

2. **Family Payment Distribution**: When a family payment is received, it is distributed proportionally among family members based on their individual fees (relative to the effective family total, which is capped at 260).

3. **Individual Payments from Family Members**: Individual payments made by family members are tracked separately and added to their proportional share of the family payment.

4. **Date Handling**: The program processes payments in chronological order. For reminder letters, the first reminder date and 30-day threshold need to be defined (assumption: first reminder is sent at program execution time or a configurable date).

5. **Fee Rounding**: All fee calculations should maintain precision and round only at the final output stage to 2 decimal places.

6. **Honorary Members**: Honorary members have a fee of 0 and are never included in owed.csv, even if they have no payments.

7. **Student/Pensioner Status**: These statuses override the age-based categorization. A student or pensioner pays 80 regardless of age.

8. **Family Cap Application**: The family cap of 260 applies to the total family obligation. If individual fees sum to more than 260, the effective total is 260. If they sum to less, the effective total is the sum.
