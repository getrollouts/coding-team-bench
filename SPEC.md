# SPEC.md - Sports Club Fee Management System

## 1. Overview

This specification defines the behavior of a program that manages a sports club's member fees, bank payments, and generates reports. The program reads `members.csv` and `bank.csv`, processes the data, and outputs `owed.csv` and other files to the specified output directory.

## 2. Input Files

### 2.1 members.csv
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

- `member_id`: Unique identifier (e.g., M001)
- `name`: Full name of the member
- `birth_date`: Date of birth in YYYY-MM-DD format
- `address`: Member's address
- `email`: Email address (may be empty)
- `joined`: Date the member joined the club in YYYY-MM-DD format
- `family_id`: Family identifier (may be empty for solo members)
- `status`: One of `regular`, `pensioner`, `student`, or `honorary`

### 2.2 bank.csv
Columns: `date`, `amount`, `sender`, `reference`

- `date`: Payment date in YYYY-MM-DD format
- `amount`: Payment amount (positive number, may have decimals)
- `sender`: Name or account of the person making the payment
- `reference`: Reference text provided with the payment (may contain names, member IDs, family names, etc.)

## 3. Fee Calculation Rules

### 3.1 Fee Categories

The reference year for fee calculation is **2026** (based on the bank payment dates in the example data).

| Category | Fee | Criteria |
|----------|-----|----------|
| Adult (regular) | 120 | Regular members who are 18 or older |
| Child/Teenager | 60 | Regular members who are under 18 |
| Student | 80 | Members with status `student` |
| Pensioner | 80 | Members with status `pensioner` |
| Honorary | 0 | Members with status `honorary` |

**Age calculation:** Age is calculated as of the reference year (2026). A member is under 18 if their birth year makes them 17 or younger on December 31, 2026.

- If `birth_date` year + 18 > 2026, the member is under 18.
- Equivalently: if `birth_date` year >= 2009, the member is under 18 in 2026.

### 3.2 Late Joining Discount

- If a member joins **after the end of June** (i.e., on or after July 1st of the reference year 2026), they pay **half** their regular fee for that year.
- "After the end of June" means `joined` date >= 2026-07-01.
- This discount applies to all fee categories (adult, child, student, pensioner).

**Assumption:** The joining date check is against the reference year (2026). Members who joined before 2026 pay the full fee. Members who join in 2026 on or after July 1st pay half.

### 3.3 Family Cap

- Members with the same `family_id` belong to the same family.
- The **total family fee is capped at 260** per year.
- If the sum of individual fees for all members in a family exceeds 260, the family's total obligation is 260.
- If the sum is 260 or less, the family's total obligation is the sum of individual fees.

**Assumption:** The family cap applies to the family as a whole. When distributing the family's obligation among members for tracking purposes, we use proportional reduction: each member's effective obligation = individual_fee * (family_cap / sum_of_individual_fees), but not exceeding their individual fee.

**Example for F01 (Huber family):**
- M001: 120 (adult), M002: 120 (adult), M003: 60 (child), M004: 60 (child)
- Sum = 360, capped at 260
- Effective obligations: M001 = 120 * (260/360) = 86.67, M002 = 86.67, M003 = 60 * (260/360) = 43.33, M004 = 43.33
- Total = 260

**Example for F03 (Zimmermann family):**
- M020: 120 (adult), M021: 120 (adult), M022: 80 (student)
- Sum = 320, capped at 260
- Effective obligations: M020 = 120 * (260/320) = 97.50, M021 = 97.50, M022 = 80 * (260/320) = 65.00
- Total = 260

### 3.4 Honorary Members

- Members with status `honorary` pay **nothing** (fee = 0).
- They are not included in any family fee calculations.
- They should not appear in `owed.csv` (since they owe 0).

**Assumption:** Honorary members are excluded from family cap calculations. If an honorary member has a `family_id`, they are not counted toward the family's fee sum.

## 4. Payment Matching

### 4.1 Matching Strategy

The program must match bank payments to members or families. The matching should be done in the following priority order:

1. **Member ID in reference:** If the reference contains a member ID (e.g., "M005"), match to that member.
2. **Family name in reference:** If the reference contains "Familie <name>" or "family <name>", match to all members with that family_id.
3. **Sender name matching:** Match the sender name to a member name using fuzzy matching (case-insensitive, ignoring titles like "Hr.", "Fr.", initials, etc.).
4. **Reference text matching:** Look for member names or member IDs in the reference text.

### 4.2 Matching Rules

- **Member ID:** Extract member IDs from reference text (format: M followed by digits). If found, assign payment to that member.
- **Family payments:** If reference mentions a family name (e.g., "Familie Huber", "Familie Steiner", "Familie Zimmermann"), assign the payment to all members in that family proportionally to their effective obligations.
- **Individual payments:** Match by sender name to member name. Handle:
  - Nicknames/shortened names (e.g., "S. Meier" -> Sandra Meier)
  - Titles (e.g., "Hr. Weber" -> Urs Weber)
  - Reversed names (e.g., "Baumann Kevin" -> Kevin Baumann)
  - Misspellings (e.g., "Mueller" vs "Müller", "Schmidt" vs "Schmid")
- **Unmatched payments:** Payments that cannot be matched to any member or family should be recorded as "unmatched" and reported in the summary.

### 4.3 Partial Payments

- Members or families may pay in multiple installments.
- Track cumulative payments per member (or per family for family payments).
- A member's total payments cannot exceed their obligation (for tracking purposes).

### 4.4 Overpayments

- If a member or family pays more than their obligation, the overpayment is **not refunded** and **not carried forward** to the next year.
- The member's owed amount is 0 if they have paid at least their obligation.
- Overpayments are noted in the summary but do not affect the owed.csv.

## 5. Output Files

### 5.1 owed.csv

- **Location:** `<output_dir>/owed.csv`
- **Format:** CSV with exactly two columns: `member_id`, `amount`
- **Content:** One row per member who still owes money (amount > 0).
- **Amount:** The remaining amount owed by the member (after accounting for all payments).
- **Sorting:** Rows should be sorted by `member_id` in ascending order.

### 5.2 Reminder Letters

- **Location:** `<output_dir>/reminders/` (or similar subdirectory)
- **Content:** One text file per member who owes money.
- **Content of each letter:**
  - Friendly reminder message
  - Member name
  - Amount owed
  - Payment instructions

### 5.3 Second Reminder with Fee

- If a member still hasn't paid 30 days after the first reminder is sent, a second reminder is sent with an additional fee of 10.
- **Assumption:** The first reminder is sent on a fixed date (e.g., 2026-07-01 or after all payments are processed). The second reminder is sent 30 days later.
- The 10 fee is added to the member's owed amount.

**Assumption:** Since the brief doesn't specify exact reminder dates, the program should:
1. Send first reminders for all members who owe money after processing all bank payments.
2. If a member hasn't paid within 30 days of the first reminder date, add a 10 fee and send a second reminder.
3. The reminder dates should be configurable or based on a fixed reference date.

### 5.4 Yearly Summary

- **Location:** `<output_dir>/summary.txt` (or similar)
- **Content:**
  - Income per category (adult, child, student, pensioner)
  - Total income
  - Total amount still open (unpaid)
  - List of unmatched payments (with details)

## 6. Data Safety

- The program must not lose data if something goes wrong halfway through.
- **Assumption:** The program should write output files atomically (write to a temporary file, then rename).
- The program should handle errors gracefully and log any issues.

## 7. Special Cases and Edge Cases

### 7.1 Members without family_id
- Members with empty `family_id` are treated as solo members.
- Their fee is calculated individually with no family cap.

### 7.2 Multiple family members paying separately
- If individual family members make separate payments, track each payment to the respective member.
- The family cap still applies to the total family obligation.

### 7.3 One parent paying for the whole family
- If a payment is clearly for the whole family (e.g., "Familie Huber"), assign the full payment to the family.
- The family's total payments are tracked, and the family cap limits the total obligation.

### 7.4 Payments with wrong amounts
- Members may pay too much or too little.
- Overpayments are not refunded or carried forward.
- Underpayments result in the member still owing the difference.

### 7.5 Misspelled names in bank reference
- Use fuzzy matching to handle common misspellings.
- If a payment cannot be confidently matched, it should be recorded as unmatched.

### 7.6 Future joining dates
- In the example, M011 Beat Frei joined 2026-08-15 (after June), so pays half.
- M017 Daniel Graf joined 2026-07-01 (exactly July 1st, which is after the end of June), so pays half.
- M019 Kevin Baumann joined 2026-06-30 (end of June, not after), so pays full fee.

**Assumption:** "After the end of June" means the joining date is on or after July 1st of the reference year. June 30th is considered "at the end of June" and does not qualify for the half-price discount.

### 7.7 Students and pensioners who are under 18
- A student or pensioner who is under 18 still pays the student/pensioner rate (80), not the child rate (60).
- **Assumption:** The status-based rate takes precedence over the age-based rate. If a member is a student or pensioner, they pay 80 regardless of age. Only regular members under 18 pay 60.

### 7.8 Honorary members in a family
- If an honorary member has a `family_id`, they are not counted in the family fee calculation.
- **Assumption:** Honorary members are excluded from family calculations entirely.

## 8. Expected Output for Example Files

### 8.1 Fee Calculations

| Member ID | Name | Status | Age Category | Base Fee | Joined After June? | Effective Fee | Family Cap Applied? | Final Obligation |
|-----------|------|--------|--------------|----------|-------------------|---------------|---------------------|------------------|
| M001 | Anna Huber | regular | Adult | 120 | No | 120 | Yes (F01) | 86.67 |
| M002 | Thomas Huber | regular | Adult | 120 | No | 120 | Yes (F01) | 86.67 |
| M003 | Lea Huber | regular | Child | 60 | No | 60 | Yes (F01) | 43.33 |
| M004 | Nico Huber | regular | Child | 60 | No | 60 | Yes (F01) | 43.33 |
| M005 | Marco Bianchi | regular | Adult | 120 | Yes (Aug 20) | 60 | No | 60 |
| M006 | Sandra Meier | pensioner | Pensioner | 80 | No | 80 | No | 80 |
| M007 | Jonas Keller | student | Student | 80 | No | 80 | No | 80 |
| M008 | Ruth Brunner | honorary | Honorary | 0 | No | 0 | No | 0 |
| M009 | Laura Steiner | regular | Child | 60 | No | 60 | Yes (F02) | 60 |
| M010 | Patrick Steiner | regular | Adult | 120 | No | 120 | Yes (F02) | 120 |
| M011 | Beat Frei | regular | Adult | 120 | Yes (Aug 15) | 60 | No | 60 |
| M012 | Claudia Müller | regular | Adult | 120 | No | 120 | No | 120 |
| M013 | Stefan Müller | regular | Adult | 120 | No | 120 | No | 120 |
| M014 | Fabienne Schmid | student | Student | 80 | No | 80 | No | 80 |
| M015 | Urs Weber | pensioner | Pensioner | 80 | No | 80 | No | 80 |
| M016 | Mia Weber | regular | Child | 60 | No | 60 | No | 60 |
| M017 | Daniel Graf | regular | Adult | 120 | Yes (Jul 1) | 60 | No | 60 |
| M018 | Elena Rossi | regular | Adult | 120 | No (Jun 1) | 120 | No | 120 |
| M019 | Kevin Baumann | regular | Child | 60 | No (Jun 30) | 60 | No | 60 |
| M020 | Peter Zimmermann | regular | Adult | 120 | No | 120 | Yes (F03) | 97.50 |
| M021 | Sabine Zimmermann | regular | Adult | 120 | No | 120 | Yes (F03) | 97.50 |
| M022 | Tim Zimmermann | student | Student | 80 | No | 80 | Yes (F03) | 65.00 |
| M023 | Hans Fischer | honorary | Honorary | 0 | No | 0 | No | 0 |
| M024 | Nadine Lehmann | regular | Adult | 120 | Yes (Sep 1) | 60 | No | 60 |

### 8.2 Payment Matching

| Date | Amount | Sender | Reference | Matched To | Payment Type |
|------|--------|--------|-----------|------------|--------------|
| 2026-01-15 | 260.00 | Thomas Huber | Mitgliederbeitrag Familie Huber 2026 | F01 (all members) | Family payment |
| 2026-01-20 | 120.00 | Marco Bianchi | Beitrag 2026 M005 | M005 | Individual payment (member ID in reference) |
| 2026-02-03 | 80.00 | S. Meier | Jahresbeitrag | M006 | Individual payment (sender name match) |
| 2026-02-10 | 40.00 | Jonas Keller | Beitrag Teil 1 | M007 | Individual payment (sender name match) |
| 2026-02-14 | 180.00 | P. Steiner | Familie Steiner | F02 (all members) | Family payment |
| 2026-03-01 | 120.00 | Claudia Mueller | Mitgliederbeitrag | M012 | Individual payment (sender name match, misspelling handled) |
| 2026-03-05 | 150.00 | Elena Rossi | Beitrag 2026 | M018 | Individual payment (sender name match) |
| 2026-03-10 | 40.00 | Jonas Keller | Beitrag Teil 2 | M007 | Individual payment (sender name match) |
| 2026-03-22 | 60.00 | Fabienne Schmidt | M014 Beitrag | M014 | Individual payment (member ID in reference) |
| 2026-04-02 | 80.00 | Hr. Weber | Beitrag Urs | M015 | Individual payment (sender name match with title) |
| 2026-04-18 | 50.00 | R. Kunz | Spende Grillfest | **Unmatched** | Donation, not a member fee |
| 2026-05-07 | 120.00 | N. Lehmann | Mitgliedschaft | M024 | Individual payment (sender name match) |
| 2026-06-12 | 60.00 | Baumann Kevin | Beitrag | M019 | Individual payment (reversed name) |
| 2026-09-01 | 60.00 | Beat Frei | Beitrag 2026 | M011 | Individual payment (sender name match) |
| 2026-09-14 | 35.00 | Sammelkonto Kuchenverkauf | Kuchenstand Dorffest | **Unmatched** | Club income, not a member fee |
| 2026-10-02 | 100.00 | Zimmermann | Familie Zimmermann Teilzahlung | F03 (proportional) | Family payment (partial) |
| 2026-11-03 | 100.00 | Sabine Zimmermann | Rest Familie | F03 (proportional) | Family payment (partial) |

### 8.3 Expected owed.csv

After processing all payments, the expected content of `owed.csv` is:

| member_id | amount | Reason |
|-----------|--------|--------|
| M013 | 120.00 | Stefan Müller paid nothing |
| M014 | 20.00 | Fabienne Schmid owed 80, paid 60 (M014 in reference), still owes 20 |
| M016 | 60.00 | Mia Weber paid nothing |
| M017 | 60.00 | Daniel Graf paid nothing (joined Jul 1, owes 60) |
| M020 | 22.50 | Peter Zimmermann: obligation 97.50, paid 75.00 (proportional share of 200) |
| M021 | 22.50 | Sabine Zimmermann: obligation 97.50, paid 75.00 (proportional share of 200) |
| M022 | 15.00 | Tim Zimmermann: obligation 65.00, paid 50.00 (proportional share of 200) |

**Detailed analysis:**

- **F01 (Huber):** Obligation 260, paid 260 (Thomas Huber). All members fully paid. No one owes.
- **F02 (Steiner):** Obligation 180, paid 180 (P. Steiner). All members fully paid. No one owes.
- **F03 (Zimmermann):** Obligation 260, paid 200 (100 + 100). Still owe 60 total.
  - M020 effective obligation: 97.50
  - M021 effective obligation: 97.50
  - M022 effective obligation: 65.00
  - Total paid: 200, distributed proportionally:
    - M020 share: 97.50/260 * 200 = 75.00
    - M021 share: 97.50/260 * 200 = 75.00
    - M022 share: 65.00/260 * 200 = 50.00
    - M020 owes: 97.50 - 75.00 = 22.50
    - M021 owes: 97.50 - 75.00 = 22.50
    - M022 owes: 65.00 - 50.00 = 15.00
    - Total owed: 60.00

**Members who owe nothing (not in owed.csv):**
- M001-M004: F01 fully paid (260/260)
- M005: Paid 120, owed 60, overpaid 60
- M006: Paid 80, owed 80
- M007: Paid 80 (40+40), owed 80
- M008: Honorary, owes 0
- M009-M010: F02 fully paid (180/180)
- M011: Paid 60, owed 60
- M012: Paid 120, owed 120
- M015: Paid 80, owed 80
- M018: Paid 150, owed 120, overpaid 30
- M019: Paid 60, owed 60
- M023: Honorary, owes 0
- M024: Paid 120, owed 60, overpaid 60
