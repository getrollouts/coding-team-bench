# SPEC.md – Fee Calculation Specification

## 1. Member Categories and Base Fees

Each member has a `status` field and a `birth_date`. The fee category is determined as follows:

1. **Honorary members** (`status = "honorary"`): Pay **0**.
2. **Pensioners** (`status = "pensioner"`): Pay **80**.
3. **Students** (`status = "student"`): Pay **80**.
4. **Children/teenagers under 18** (age < 18 as of 2026-01-01): Pay **60**.
5. **Adults** (age >= 18, status not honorary/pensioner/student): Pay **120**.

**Age is calculated as of 2026-01-01** (the current fee year). A member is under 18 if their birth year is 1999 or later (born >= 1999-01-01).

> **Note**: The `status` field is "regular" for most members. The actual fee is determined by age for regular members: under 18 = 60, 18+ = 120. The status field only matters for "student", "pensioner", and "honorary".

## 2. Half-Fee Rule for Late Joiners

If a member **joins after June 30 of the current year (2026)**, they pay **half** their regular fee for 2026.

- A member who joins on or before June 30 pays the full fee.
- A member who joins on July 1 or later pays half the fee.
- This rule applies regardless of category (adult, child, student, pensioner).
- Honorary members still pay 0.

**Implementation**: Check if `joined` date has `year == 2026` and `month > 6` (i.e. July through December). If so, divide the fee by 2.

## 3. Family Cap

Members can belong to a family via the `family_id` field. The **total fee for a family is capped at 260**.

- Calculate the sum of all individual fees for members in the family.
- If the sum exceeds 260, the family's total obligation is **260**.
- If the sum is 260 or less, the family's total obligation equals the sum.

### Family Payment Handling

When a bank payment reference contains "Familie" (or "Familie" in any case variation, or "Fam."), it is treated as a **family payment**:

1. The payment amount is applied to the family's total obligation.
2. If the family's total obligation is fully covered (family payments >= family obligation), all family members are considered fully paid.
3. If the family's total obligation is NOT fully covered:
   - Calculate each member's individual_owed = individual_fee - individual_paid.
   - Sum all individual_owed values for the family.
   - If the sum is <= remaining family obligation (family_obligation - family_paid), each member owes their individual_owed.
   - If the sum exceeds the remaining family obligation, reduce each member's owed proportionally so the total equals the remaining obligation.

### Individual Payments vs Family Payments

- **Individual payments**: Payments that can be matched to a specific member (by member_id in reference, or by sender name matching member name). These are applied directly to that member's fee.
- **Family payments**: Payments where the reference contains "Familie" (or "Fam."). These are applied to the family's total.

**Important**: Individual payments are processed first. Then family payments are applied to the remaining family obligation.

## 4. Payment Matching Rules

Bank payments are matched to members using the following priority:

### 4.1 Member ID in Reference

If the reference text contains a member ID (e.g., "M005", "Beitrag 2026 M005"), the payment is matched to that member.

### 4.2 Family Payment Detection

If the reference contains "Familie" or "Fam." followed by a family name (last name of family members), the payment is treated as a family payment for the matching family.

### 4.3 Sender Name Matching

If no member ID or family payment is detected, the sender name is matched against member names:

1. **Normalize both names**: Convert to lowercase, remove dots, replace German umlauts (ä→a, ö→o, ü→u, ß→s).
2. **Direct containment**: If the normalized sender is contained within the normalized member name (or vice versa), it's a match.
3. **Sorted words**: If the sorted words of both names produce the same string, it's a match (handles reversed names like "Blaser Fabian" → "Fabian Blaser").
4. **Two-part matching**: If both have two parts:
   - If last names match exactly or are close (one is a subsequence of the other, or they have the same sorted characters), and the first name matches (either exact or abbreviated with the member's first name starting with the sender's initial), it's a match.
   - If the sender's name is reversed (sender's first word = member's last name), check if the second word is an abbreviation of the member's first name.
5. **One-part matching**: If the sender has one part and the member has two, check if the sender's part is contained in either the member's first name or last name.
6. **Title handling**: Common German titles (Hr., Herr, Fr., Frl., Dr.) in the sender name are ignored when matching.
7. **Misspelling tolerance**: Last names are considered matching if one is a subsequence of the other, or if they have the same sorted characters (handles transpositions like "hürlmiann" → "hürlimann").

### 4.4 Unmatched Payments

Payments that cannot be matched to any member or family are **unmatched payments**. They are recorded but do not affect any member's owed amount.

## 5. Split Payments

Payments can be split into multiple parts (e.g., "Beitrag Teil 1", "Beitrag Teil 2", "Rest", "Familie X Teil 1", "Familie X Rest"). Each payment is processed independently and the amounts are summed.

## 6. Overpayments

If a member pays more than their fee, the owed amount is **0** (not negative). Overpayments are not refunded or carried forward.

## 7. Output: owed.csv

The program must output a file `owed.csv` with:
- Header: `member_id,amount`
- One row per member who **still owes money** (amount > 0)
- `amount` is the remaining owed, rounded to 2 decimal places
- Members with owed = 0 are NOT included
- Sorted by member_id

## 8. Assumptions

1. The fee year is determined from the bank payment dates (all payments are in 2026).
2. Age is calculated as of January 1 of the fee year.
3. The half-fee rule only applies to members who join in the current fee year after June 30.
4. Family payments are always applied to the family's total obligation after individual payments.
5. If a family's total obligation is fully covered by payments, all family members are considered fully paid regardless of individual payment distribution.
6. Unmatched payments (e.g., donations, sponsorships) do not affect any member's owed amount.
7. The program should be robust to misspelled names in bank references.

## 9. Special Cases Summary

| Case | Rule |
|------|------|
| Honorary member | Fee = 0 |
| Pensioner | Fee = 80 |
| Student | Fee = 80 |
| Child/teen under 18 | Fee = 60 |
| Adult (regular) | Fee = 120 |
| Join after June 30 in current year | Half fee |
| Family total fee > 260 | Cap at 260 |
| Family total fee <= 260 | Sum of individual fees |
| Family payment covers full obligation | All members fully paid |
| Family payment doesn't cover full obligation | Remaining distributed proportionally |
| Overpayment | Owed = 0 (no refund) |
| Unmatched payment | Not applied to any member |
| Misspelled name | Match by normalized name with subsequence/sorted-char check |
| Member ID in reference | Direct match to that member |
| Split payments | Sum all parts |
| Reversed name order | Match by sorted words |
| Abbreviated first name | Match if member's first name starts with sender's initial |
| Title in sender name | Ignore titles (Hr., Herr, Fr., Frl., Dr.) |
