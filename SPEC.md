# SPEC.md - Club Fee Calculation Specification

## Overview
This specification defines the rules for calculating member fees, family caps, payments matching, and owed amounts for a sports club.

## 1. Member Categories and Fees

### 1.1 Fee Determination
Each member's annual fee is determined by their status and age (as of January 1 of the current year, 2026):

| Status | Age | Fee |
|--------|-----|-----|
| honorary | any | 0 |
| student | any | 80 |
| pensioner | any | 80 |
| regular | under 18 | 60 (child) |
| regular | 18 or older | 120 (adult) |

**Rule:** Status takes precedence over age. Only members with status "regular" and no special status are classified by age.
- If status == "honorary": fee = 0
- If status == "student": fee = 80
- If status == "pensioner": fee = 80
- If status == "regular" and age < 18: fee = 60
- If status == "regular" and age >= 18: fee = 120

Age is calculated as: age = reference_year (2026) - birth_year, adjusted for whether the birthday has occurred by January 1, 2026.

### 1.2 Half-Fee for Late Joiners
**Rule:** Anyone who joins after June 30th of 2026 pays half their calculated fee for 2026.
- If joined.month > 6 AND joined.year == 2026: fee = fee / 2
- This applies to ALL members, including family members.

**Assumption:** The half-fee rule applies to both standalone members and family members. If a family member joins after June 2026, their individual fee is halved before the family cap is applied.

### 1.3 Family Cap
**Rule:** A family never pays more than 260 in total.
- For families (members with a non-empty family_id), the sum of individual fees (after half-fee adjustment) is capped at 260.
- If the total family fee exceeds 260, the family owes exactly 260.
- If the total family fee is 260 or less, the family owes the total.

### 1.4 Distribution of Family Owed Amount
When a family owes money (either due to cap or partial payment), the owed amount is distributed among family members proportionally to their individual fees.

**Algorithm:**
1. Calculate each family member's individual fee (with half-fee if applicable)
2. Sum all individual fees for the family
3. Cap at 260 if total > 260
4. Each member's share = (individual_fee / total_fee) * capped_total
5. Each member's owed = share - payments_applied_to_member

**Assumption:** When a family payment is received (e.g., "Familie Huber"), it is distributed among family members proportionally to their shares.

## 2. Payment Matching

### 2.1 Matching by Member ID
If the reference field contains a member ID (e.g., "M005", "Beitrag 2026 M005"), the payment is matched to that member.
- Search for patterns like "M" followed by 3 digits in the reference field.
- The first match is used.

### 2.2 Matching by Sender Name
If no member ID is found, try to match the sender name to a member name.
- Normalize names: remove titles (Hr., Fr., etc.), remove spaces, convert to lowercase, remove special characters (umlauts: ä->a, ö->o, ü->u, ß->ss).
- Compare normalized sender name with normalized member names.
- If exactly one match is found, the payment is assigned to that member.
- If multiple matches are found, the payment is unassignable.
- If no match is found, the payment is unassignable.

### 2.3 Family Payments
If the reference contains "Familie" or "Fam." followed by a family name, the payment is assigned to the family.
- Extract the family name from the reference (e.g., "Familie Huber" -> "Huber").
- Find the family_id where any member's name contains the family name.
- The payment is added to the family's total payment.

### 2.4 Split Payments
Payments with "Teil 1", "Teil 2", "Rest", etc. are all assigned to the same member/family as determined by the reference.
- Multiple payments for the same member/family are summed.

### 2.5 Unassignable Payments
Payments that cannot be matched to any member or family are considered unassignable (donations, sponsorships, etc.).
- These payments are NOT applied to any member's owed amount.
- Examples: "Spende", "Sponsoring", "Sammelkonto", "Kuchenstand", "Getränkeverkauf".

## 3. Calculation of Owed Amount

### 3.1 Standalone Members (no family_id)
- owed = individual_fee - total_payments
- If owed <= 0, the member does not appear in owed.csv.
- Overpayments are not refunded.

### 3.2 Family Members
- Calculate each member's proportional share of the family cap.
- owed_member = share - payments_assigned_to_member
- If a family payment is received, it is distributed proportionally.
- If a member payment is received, it is deducted from that member's share.
- Members with owed <= 0 do not appear in owed.csv.

### 3.3 Honorary Members
- Fee = 0, so owed = 0.
- Honorary members never appear in owed.csv.

## 4. Output

### 4.1 owed.csv
- Header: member_id,amount
- One row per member who owes money (amount > 0).
- amount is rounded to 2 decimal places.
- Sorted by member_id.

### 4.2 Reminder Letters
- For members who still owe after the first reminder, a second reminder adds a fee of 10.
- This specification does not define the timing of reminders; the program should generate reminder letters as text files.

### 4.3 Yearly Summary
- Income per category (adult, child, student, pensioner, honorary).
- Total still open (total owed).
- List of unassignable payments.

## 5. Edge Cases

### 5.1 Misspelled Names
- The program should handle misspelled names by normalizing them (removing special characters, titles, etc.) before matching.

### 5.2 Member Numbers in Payment Text
- Member IDs in the reference field (e.g., "M005") take precedence over name matching.

### 5.3 Family Payments ("Familie ...")
- These payments are assigned to the family as a whole.
- The family cap of 260 applies.

### 5.4 Split Payments
- Multiple payments for the same member/family are summed.

### 5.5 Overpayments
- If a member or family pays more than owed, the excess is not refunded.
- The member does not appear in owed.csv.

### 5.6 Payments That Cannot Be Assigned
- These are excluded from all calculations.
- They appear in the yearly summary as unassignable payments.

## 6. Assumptions

1. The half-fee rule applies to all members (including family members) who join in 2026 after June 30th.
2. The family cap is applied after individual fees (including half-fee) are calculated.
3. Family payments are distributed proportionally among family members based on their individual fees.
4. Member payments are deducted from the individual member's share.
5. The reference year for fee calculation is 2026.
6. Age is calculated as of January 1, 2026.
7. "After the end of June" means month > 6 (i.e., July or later) of the year 2026.
