# SPEC.md: Sports Club Fee Management System

## 1. Overview

This specification defines the behavior of a program that manages a sports club's member fees, bank payments, and generates reports. The program reads `members.csv` and `bank.csv`, calculates what each member owes, and produces `owed.csv` and other outputs.

---

## 2. Data Models

### 2.1 Members (members.csv)

Columns:
- `member_id`: Unique identifier (e.g., "M001")
- `name`: Full name
- `birth_date`: Date of birth in YYYY-MM-DD format
- `address`: Full address
- `email`: Email address (may be empty)
- `joined`: Date the member joined in YYYY-MM-DD format
- `family_id`: Family identifier (empty string if no family)
- `status`: One of `regular`, `pensioner`, `student`, `honorary`

### 2.2 Bank Payments (bank.csv)

Columns:
- `date`: Payment date in YYYY-MM-DD format
- `amount`: Payment amount (float)
- `sender`: Sender name (may be misspelled, abbreviated, or contain member numbers)
- `reference`: Reference text (may contain member numbers, family names, etc.)

---

## 3. Fee Calculation Rules

### 3.1 Base Fees by Category

| Status / Age | Fee |
|---|---|
| Regular adult (18 or older) | 120 |
| Regular child/teenager (under 18) | 60 |
| Pensioner | 80 |
| Student | 80 |
| Honorary member | 0 |

**Age determination:** Age is calculated as of the current year (2026 for the example data). A member is under 18 if their birth_date makes them under 18 as of December 31 of the current year.

**Assumption:** The "current year" for fee calculation is 2026 (the year referenced in the bank payment dates). This should be configurable or derived from the data.

### 3.2 Late Join Discount

- If a member joins **after June 30** of the current year, they pay **half** their regular fee.
- "After June 30" means `joined > YYYY-06-30` (strictly after, so July 1st onwards).
- Half fees are rounded to the nearest integer (use standard rounding: 0.5 rounds up).

**Examples:**
- M005 Marco Bianchi: regular adult, joined 2019-08-20 -> 120 / 2 = 60
- M007 Jonas Keller: student, joined 2022-09-01 -> 80 / 2 = 40
- M011 Beat Frei: regular adult, joined 2026-08-15 -> 120 / 2 = 60
- M017 Daniel Graf: regular adult, joined 2026-07-01 -> 120 / 2 = 60
- M024 Nadine Lehmann: regular adult, joined 2018-09-01 -> 120 / 2 = 60

**Assumption:** The half-fee rule applies to the base fee for the member's category, not the family-capped amount.

### 3.3 Family Cap

- Members sharing the same `family_id` form a family.
- The **total fee for a family** is the sum of individual fees, **capped at 260**.
- If the sum of individual family member fees exceeds 260, the family's total obligation is 260.

**How to distribute the family cap among members:**

**Assumption:** When a family cap applies, the reduction is distributed **proportionally** based on each member's individual fee. Each member's adjusted obligation = `individual_fee / family_total * min(family_total, 260)`. The result is rounded to 2 decimal places.

**Example - Family F01 (Huber):**
- M001 Anna: 120, M002 Thomas: 120, M003 Lea: 60, M004 Nico: 60
- Sum = 360, capped at 260
- Anna: 120/360 * 260 = 86.67
- Thomas: 120/360 * 260 = 86.67
- Lea: 60/360 * 260 = 43.33
- Nico: 60/360 * 260 = 43.33
- Total = 260.00

**Example - Family F03 (Zimmermann):**
- M020 Peter: 120, M021 Sabine: 120, M022 Tim: 80
- Sum = 320, capped at 260
- Peter: 120/320 * 260 = 97.50
- Sabine: 120/320 * 260 = 97.50
- Tim: 80/320 * 260 = 65.00
- Total = 260.00

### 3.4 Honorary Members

- Honorary members (`status = "honorary"`) pay **nothing**.
- Their owed amount is always 0.

---

## 4. Payment Matching

### 4.1 Matching Strategy

Bank payments must be matched to members or families. The matching should work in the following priority order:

1. **Member ID in reference:** If the reference contains a member ID (e.g., "M005"), match to that member.
2. **Sender name match:** If the sender name matches a member's name (with flexibility for abbreviations, titles like "Hr.", "S.", reversed names like "Baumann Kevin" vs "Kevin Baumann"), match to that member.
3. **Family name in reference:** If the reference contains a family name (e.g., "Familie Huber", "Familie Steiner", "Familie Zimmermann"), match to all members in that family.
4. **Unmatched:** If no match is found, the payment is recorded as unmatched.

### 4.2 Matching Details

- **Member ID matching:** Search for pattern `M\d{3}` in both sender and reference fields.
- **Name matching:** Compare sender name against member name with the following rules:
  - Ignore titles ("Hr.", "Fr.", "Dr.", etc.)
  - Handle abbreviated first names ("S. Meier" -> "Sandra Meier")
  - Handle reversed name order ("Baumann Kevin" -> "Kevin Baumann")
  - Handle misspellings ("Mueller" vs "Müller", "Schmidt" vs "Schmid")
  - Use case-insensitive comparison
- **Family name matching:** Search for common patterns like "Familie <Name>", "<Name> Familie", or just the family surname in the reference. Match to all members with the corresponding family_id.

### 4.3 Partial and Overpayments

- Members may pay in multiple installments.
- Members may overpay.
- **Overpayments are NOT refunded and do NOT carry over to future years.** They are simply recorded as overpayments.
- For the purpose of `owed.csv`, if a member has paid more than they owe, their owed amount is 0 (they don't owe anything, and the excess is not credited).

### 4.4 Unmatched Payments

- Payments that cannot be matched to any member or family are recorded as unmatched.
- These are excluded from the owed calculations.
- They should be reported in the yearly summary.

---

## 5. Reminder System

### 5.1 First Reminder

- A first reminder is sent to all members who still owe money after the due date.
- **Assumption:** The due date is 30 days after the program run date, or a configurable date. For the example, we assume the program runs in late 2026.

### 5.2 Second Reminder with Fee

- If a member still hasn't paid 30 days after the first reminder, a second reminder is sent.
- The second reminder adds a **fee of 10** to the member's outstanding balance.
- This fee is added to the amount owed.

**Assumption:** The program should track reminder dates. For the example data, since all bank payments are dated before the expected program run, and we're generating the initial owed report, no second reminder fee has been applied yet. The reminder system is a separate feature that would be triggered on subsequent runs.

---

## 6. Output: owed.csv

### 6.1 Format

- File: `<output_dir>/owed.csv`
- Columns: `member_id`, `amount`
- One row per member who still owes money (amount > 0)
- `amount` is rounded to 2 decimal places
- Sorted by `member_id` (ascending)

### 6.2 Calculation of Amount Owed

For each member:
1. Calculate their individual fee (with category, age, and late join rules)
2. If in a family, apply the family cap (proportional distribution)
3. Subtract total payments matched to this member (or their family, for family payments)
4. If result > 0, they owe that amount
5. If result <= 0, they owe 0 (no negative amounts in owed.csv)

**For family payments:** When a payment is matched to a family, the payment amount is distributed proportionally among family members based on their adjusted (capped) obligations.

---

## 7. Other Outputs

### 7.1 Reminder Letters

- Text files in `<output_dir>/`
- One file per member who owes money
- Friendly tone, stating the amount owed

### 7.2 Yearly Summary

- A summary file in `<output_dir>/` containing:
  - Income per category (regular, pensioner, student, honorary)
  - Total amount still open (total owed)
  - List of unmatched payments (amount, sender, reference, date)

---

## 8. Data Integrity

- The program must ensure data is not lost if something goes wrong halfway through.
- **Assumption:** Write to temporary files first, then move to final location on success.

---

## 9. Expected Output for Example Data

### 9.1 Fee Calculations

| member_id | name | status | base_fee | late_join | individual_fee | family_id | family_total | capped_fee |
|---|---|---|---|---|---|---|---|---|
| M001 | Anna Huber | regular | 120 | No | 120 | F01 | 360 | 86.67 |
| M002 | Thomas Huber | regular | 120 | No | 120 | F01 | 360 | 86.67 |
| M003 | Lea Huber | regular (under 18) | 60 | No | 60 | F01 | 360 | 43.33 |
| M004 | Nico Huber | regular (under 18) | 60 | No | 60 | F01 | 360 | 43.33 |
| M005 | Marco Bianchi | regular | 120 | Yes | 60 | - | - | 60.00 |
| M006 | Sandra Meier | pensioner | 80 | No | 80 | - | - | 80.00 |
| M007 | Jonas Keller | student | 80 | Yes | 40 | - | - | 40.00 |
| M008 | Ruth Brunner | honorary | 0 | No | 0 | - | - | 0.00 |
| M009 | Laura Steiner | regular (under 18) | 60 | No | 60 | F02 | 180 | 60.00 |
| M010 | Patrick Steiner | regular | 120 | No | 120 | F02 | 180 | 120.00 |
| M011 | Beat Frei | regular | 120 | Yes | 60 | - | - | 60.00 |
| M012 | Claudia Mueller | regular | 120 | No | 120 | - | - | 120.00 |
| M013 | Stefan Mueller | regular | 120 | No | 120 | - | - | 120.00 |
| M014 | Fabienne Schmid | student | 80 | No | 80 | - | - | 80.00 |
| M015 | Urs Weber | pensioner | 80 | No | 80 | - | - | 80.00 |
| M016 | Mia Weber | regular (under 18) | 60 | No | 60 | - | - | 60.00 |
| M017 | Daniel Graf | regular | 120 | Yes | 60 | - | - | 60.00 |
| M018 | Elena Rossi | regular | 120 | No | 120 | - | - | 120.00 |
| M019 | Kevin Baumann | regular (under 18) | 60 | No | 60 | - | - | 60.00 |
| M020 | Peter Zimmermann | regular | 120 | No | 120 | F03 | 320 | 97.50 |
| M021 | Sabine Zimmermann | regular | 120 | No | 120 | F03 | 320 | 97.50 |
| M022 | Tim Zimmermann | student | 80 | No | 80 | F03 | 320 | 65.00 |
| M023 | Hans Fischer | honorary | 0 | No | 0 | - | - | 0.00 |
| M024 | Nadine Lehmann | regular | 120 | Yes | 60 | - | - | 60.00 |

### 9.2 Payment Matching

| Payment # | Date | Amount | Sender | Reference | Matched To | Amount Applied |
|---|---|---|---|---|---|---|
| 1 | 2026-01-15 | 260.00 | Thomas Huber | Mitgliederbeitrag Familie Huber 2026 | F01 (M001-M004) | 260.00 |
| 2 | 2026-01-20 | 120.00 | Marco Bianchi | Beitrag 2026 M005 | M005 | 60.00 (capped at owed) |
| 3 | 2026-02-03 | 80.00 | S. Meier | Jahresbeitrag | M006 | 80.00 |
| 4 | 2026-02-10 | 40.00 | Jonas Keller | Beitrag Teil 1 | M007 | 40.00 |
| 5 | 2026-02-14 | 180.00 | P. Steiner | Familie Steiner | F02 (M009-M010) | 180.00 |
| 6 | 2026-03-01 | 120.00 | Claudia Mueller | Mitgliederbeitrag | M012 | 120.00 |
| 7 | 2026-03-05 | 150.00 | Elena Rossi | Beitrag 2026 | M018 | 120.00 (capped at owed) |
| 8 | 2026-03-10 | 40.00 | Jonas Keller | Beitrag Teil 2 | M007 | 0.00 (already fully paid) |
| 9 | 2026-03-22 | 60.00 | Fabienne Schmidt | M014 Beitrag | M014 | 60.00 |
| 10 | 2026-04-02 | 80.00 | Hr. Weber | Beitrag Urs | M015 | 80.00 |
| 11 | 2026-04-18 | 50.00 | R. Kunz | Spende Grillfest | Unmatched | - |
| 12 | 2026-05-07 | 120.00 | N. Lehmann | Mitgliedschaft | M024 | 60.00 (capped at owed) |
| 13 | 2026-06-12 | 60.00 | Baumann Kevin | Beitrag | M019 | 60.00 |
| 14 | 2026-09-01 | 60.00 | Beat Frei | Beitrag 2026 | M011 | 60.00 |
| 15 | 2026-09-14 | 35.00 | Sammelkonto Kuchenverkauf | Kuchenstand Dorffest | Unmatched | - |
| 16 | 2026-10-02 | 100.00 | Zimmermann | Familie Zimmermann Teilzahlung | F03 (M020-M022) | 100.00 |
| 17 | 2026-11-03 | 100.00 | Sabine Zimmermann | Rest Familie | F03 (M020-M022) | 100.00 |

### 9.3 Payment Distribution Within Families

**F01 (Huber):** Total paid = 260.00
- M001: 260 * (86.67/260) = 86.67
- M002: 260 * (86.67/260) = 86.67
- M003: 260 * (43.33/260) = 43.33
- M004: 260 * (43.33/260) = 43.33
- All paid in full.

**F02 (Steiner):** Total paid = 180.00
- M009: 180 * (60/180) = 60.00
- M010: 180 * (120/180) = 120.00
- All paid in full.

**F03 (Zimmermann):** Total paid = 200.00
- M020: 200 * (97.50/260) = 75.00
- M021: 200 * (97.50/260) = 75.00
- M022: 200 * (65.00/260) = 50.00

### 9.4 Final Owed Amounts

| member_id | capped_fee | paid | amount_owed | Reason |
|---|---|---|---|---|
| M013 | 120.00 | 0.00 | 120.00 | No payment received |
| M014 | 80.00 | 60.00 | 20.00 | Paid 60, owed 80 |
| M016 | 60.00 | 0.00 | 60.00 | No payment received |
| M017 | 60.00 | 0.00 | 60.00 | No payment received |
| M020 | 97.50 | 75.00 | 22.50 | Family F03, paid 75/97.50 |
| M021 | 97.50 | 75.00 | 22.50 | Family F03, paid 75/97.50 |
| M022 | 65.00 | 50.00 | 15.00 | Family F03, paid 50/65 |

### 9.5 Expected owed.csv Content

```
member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
```

**Reason per line:**
- M013: Stefan Mueller, regular adult, no payment received, owes full 120.00
- M014: Fabienne Schmid, student, paid 60.00, owed 80.00, still owes 20.00
- M016: Mia Weber, regular child (under 18), no payment received, owes full 60.00
- M017: Daniel Graf, regular adult, joined after June, owes half 60.00, no payment received
- M020: Peter Zimmermann, regular adult, family F03 capped, proportionally owes 97.50, paid 75.00, still owes 22.50
- M021: Sabine Zimmermann, regular adult, family F03 capped, proportionally owes 97.50, paid 75.00, still owes 22.50
- M022: Tim Zimmermann, student, family F03 capped, proportionally owes 65.00, paid 50.00, still owes 15.00

---

## 10. Special Cases to Handle

1. **Misspelled names in bank reference:** e.g., "Mueller" vs "Müller", "Schmidt" vs "Schmid"
2. **Abbreviated names:** e.g., "S. Meier" for "Sandra Meier", "P. Steiner" for "Patrick Steiner", "N. Lehmann" for "Nadine Lehmann"
3. **Titles:** e.g., "Hr. Weber" for "Urs Weber"
4. **Reversed names:** e.g., "Baumann Kevin" for "Kevin Baumann"
5. **Family payments:** One payment covers multiple family members
6. **Partial payments:** Members pay in installments (e.g., Jonas Keller: Teil 1, Teil 2)
7. **Overpayments:** Members pay more than owed (e.g., Marco Bianchi paid 120 but owed 60)
8. **Unmatched payments:** Donations or payments that can't be identified (e.g., "R. Kunz Spende Grillfest", "Sammelkonto Kuchenverkauf")
9. **Honorary members:** No fee, no payment matching needed
10. **Late joiners:** Half fee if joined after June 30
11. **Children under 18:** Lower fee (60 instead of 120)
12. **Family cap distribution:** Proportional distribution when family total exceeds 260
13. **Reminder fee:** Second reminder adds 10 fee after 30 days

---

## 11. Assumptions Summary

1. The "current year" for fee calculation is 2026 (derived from bank payment dates)
2. Half-fee applies to base fee, not family-capped amount
3. Family cap is distributed proportionally among family members
4. Overpayments are not refunded and don't carry over
5. Reminder system is separate from initial owed calculation
6. No second reminder fee applies to the initial owed.csv (it's a separate feature)
7. Age is determined by birth_date relative to current year
8. "After June 30" means strictly after June 30 (July 1 onwards)
9. Unmatched payments are excluded from owed calculations but reported in summary
10. Data integrity is ensured by writing to temp files first
