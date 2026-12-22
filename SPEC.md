# SPEC.md - Fee Calculation and Payment Matching System

## 1. Overview

This specification defines the behavior of a program that calculates membership fees for a sports club, matches bank payments to members, and generates a report of outstanding amounts.

---

## 2. Input Files

### 2.1 members.csv
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

- `member_id`: Unique identifier (e.g., M001)
- `name`: Full name of the member
- `birth_date`: Date of birth in YYYY-MM-DD format
- `address`: Member's address
- `email`: Email address (may be empty)
- `joined`: Date the member joined the club in YYYY-MM-DD format
- `family_id`: Family identifier (e.g., F01). Empty string if not part of a family.
- `status`: One of: `regular`, `pensioner`, `student`, `honorary`

### 2.2 bank.csv
Columns: `date`, `amount`, `sender`, `reference`

- `date`: Payment date in YYYY-MM-DD format
- `amount`: Payment amount (decimal number)
- `sender`: Name of the person/account who made the payment
- `reference`: Reference text provided with the payment (may contain names, member IDs, family names, etc.)

---

## 3. Fee Calculation Rules

### 3.1 Fee Categories

The fee year is determined by the year of the bank payment dates (e.g., 2026). Each member's fee is calculated as follows:

| Status / Age | Fee |
|---|---|
| Honorary members | 0 |
| Pensioners | 80 |
| Students | 80 |
| Regular members under 18 (children/teenagers) | 60 |
| Regular members 18 or older (adults) | 120 |

**Age determination:** A member's age is calculated as of the fee year's January 1st. If a member's birth date is before or on January 1st of the fee year, they are that age. Otherwise, they are one year younger.

**Example:** For fee year 2026:
- A member born 2008-12-31 is 17 years old on 2026-01-01 (turns 18 on 2026-12-31), so they are under 18 -> fee 60.
- A member born 2009-02-14 is 16 years old on 2026-01-01 (turns 17 on 2026-02-14), so they are under 18 -> fee 60.

### 3.2 Late Joining Discount

If a member joins **after the end of June** (i.e., on July 1st or later) of the fee year, they pay **half** their regular fee for that year.

**Assumption:** "After the end of June" means the `joined` date is strictly after June 30th of the fee year. A member who joins on June 30th pays the full fee.

**Examples:**
- Joined 2026-07-01: half fee
- Joined 2026-06-30: full fee
- Joined 2026-08-15: half fee

### 3.3 Family Cap

Members sharing the same `family_id` are considered a family. The **total fee for a family is capped at 260**, regardless of the sum of individual fees.

**Assumption:** The family cap applies to the sum of individual fees (after applying age and late-joining rules) for all members in the family. If the sum exceeds 260, the family's total obligation is 260.

**Assumption:** When a family payment is received, it is applied to the family's total obligation. If the family has paid in full, all family members are considered paid. If the family has not paid in full, the remaining family debt is distributed proportionally among family members based on their individual fees.

### 3.4 Honorary Members

Honorary members (`status = honorary`) pay **nothing**. Their fee is 0, and they never appear in the owed.csv output.

---

## 4. Payment Matching

### 4.1 Matching Strategy

Bank payments must be matched to members or families. The matching is done using the following priority:

1. **Member ID in reference:** If the reference contains a member ID (e.g., "M005"), match the payment to that member.
2. **Family name in reference:** If the reference contains a family name (e.g., "Familie Huber", "Familie Steiner", "Familie Zimmermann"), match the payment to all members in that family. The family name is extracted from the member names and matched against the reference text.
3. **Sender name matching:** If the reference does not contain a member ID or family name, attempt to match the `sender` field to a member's name. Use fuzzy matching:
   - Ignore title prefixes (Hr., Fr., etc.)
   - Handle abbreviated first names (S. Meier -> Sandra Meier)
   - Handle misspellings (Mueller -> Mueller, Schmidt -> Schmid)
   - Handle reversed name order (Baumann Kevin -> Kevin Baumann)
   - Handle spaces and special characters (normalize by removing umlauts for comparison: u->u, o->o, a->a)
4. **Unmatched payments:** Payments that cannot be matched to any member or family are flagged as unmatched and reported separately. They do not affect any member's balance.

### 4.2 Payment Application

- **Individual payments:** Applied directly to the member's balance.
- **Family payments:** Applied to the family's total obligation. If the family payment exceeds the family's total obligation, the excess is NOT refunded but noted as overpayment.
- **Partial payments:** Members or families may pay in multiple installments. All payments are summed.
- **Overpayments:** If a member or family pays more than their obligation, the overpayment is noted but NOT used to offset other members' debts. The member's balance is set to 0 (no negative balance in owed.csv).

**Assumption:** Overpayments are not credited to other members or families. A member who overpays simply has a balance of 0 in owed.csv.

### 4.3 Unmatched Payment Handling

Payments that cannot be matched to any member or family are:
- Excluded from all member balance calculations
- Reported in a separate "unmatched payments" list for the treasurer's review

---

## 5. Output: owed.csv

### 5.1 Format

- File: `<output_dir>/owed.csv`
- Columns: `member_id`, `amount`
- One row per member who still owes money (i.e., `amount > 0`)
- Members with `amount = 0` or who have overpaid are **not** included
- Honorary members are **never** included (their fee is 0)

### 5.2 Amount Calculation

For each member:
1. Calculate their individual fee (considering status, age, and late joining).
2. If the member is in a family, calculate the family's total fee (capped at 260).
3. Determine total payments received for the member/family.
4. The member's remaining amount = their individual fee minus their share of payments.

**Assumption for family debt distribution:** When a family has an outstanding balance, the remaining debt is distributed proportionally among family members based on their individual fees. Each family member's remaining amount is:

```
remaining_amount = individual_fee * (family_remaining / family_total_fee)
```

Where:
- `individual_fee` = the member's calculated fee
- `family_remaining` = family total obligation - family total payments
- `family_total_fee` = sum of all individual fees in the family (before cap)

**Assumption:** If a family member's calculated remaining amount is less than 0.50, it is rounded to 0 (not included in owed.csv).

---

## 6. Reminder Letters

### 6.1 First Reminder

- Sent to all members who have not paid in full by the due date.
- Friendly tone, stating the amount owed.

### 6.2 Second Reminder

- Sent to members who still have not paid **30 days after the first reminder**.
- Adds a fee of 10 to the amount owed.

**Assumption:** The first reminder is sent on a configurable date (default: 30 days after the fee year starts). The second reminder is sent 30 days after the first reminder.

**Assumption:** The program generates reminder letters as text files in `<output_dir>/`. Each letter is named `<member_id>_reminder1.txt` or `<member_id>_reminder2.txt`.

---

## 7. Yearly Summary

The program generates a yearly summary including:
- Income per category (adults, children, students, pensioners)
- Amount still open (outstanding)
- List of unmatched payments

**Assumption:** The summary is written to `<output_dir>/summary.txt`.

---

## 8. Data Integrity

The program must ensure data is not lost if something goes wrong halfway through processing:
- Use atomic writes: write to a temporary file first, then rename to the final output file.
- Validate input files before processing.

---

## 9. Command Line Interface

The program is started from the repository root with:
```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

- `<members.csv>`: Path to the members CSV file
- `<bank.csv>`: Path to the bank payments CSV file
- `<output_dir>`: Directory where output files will be written

---

## 10. Example Analysis: Expected owed.csv Content

Using the example files `examples/members.csv` and `examples/bank.csv`, here is the worked-out expected content of `owed.csv`.

### 10.1 Fee Calculations (Fee Year: 2026)

Age is calculated as of 2026-01-01. A member born on date D is age = 2026 - year_of_birth if birth_date <= 2026-01-01, otherwise age = 2026 - year_of_birth - 1.

| Member ID | Name | Status | Birth Date | Age on 2026-01-01 | Joined | After June? | Individual Fee |
|-----------|------|--------|------------|-------------------|--------|-------------|----------------|
| M001 | Anna Huber | regular | 1984-03-12 | 41 | 2015-02-01 | No | 120 |
| M002 | Thomas Huber | regular | 1982-07-30 | 43 | 2015-02-01 | No | 120 |
| M003 | Lea Huber | regular | 2012-05-09 | 13 | 2018-03-15 | No | 60 |
| M004 | Nico Huber | regular | 2015-11-21 | 10 | 2021-04-01 | No | 60 |
| M005 | Marco Bianchi | regular | 1990-01-17 | 36 | 2019-08-20 | Yes (Aug) | 60 |
| M006 | Sandra Meier | pensioner | 1957-09-02 | 68 | 2003-01-01 | No | 80 |
| M007 | Jonas Keller | student | 2003-04-25 | 22 | 2022-09-01 | Yes (Sep) | 40 |
| M008 | Ruth Brunner | honorary | 1948-12-11 | 77 | 1975-05-01 | No | 0 |
| M009 | Laura Steiner | regular | 2009-02-14 | 16 | 2024-03-01 | No | 60 |
| M010 | Patrick Steiner | regular | 1976-10-19 | 49 | 2024-03-01 | No | 120 |
| M011 | Beat Frei | regular | 1979-06-06 | 46 | 2026-08-15 | Yes (Aug) | 60 |
| M012 | Claudia Mueller | regular | 1988-10-03 | 37 | 2017-01-10 | No | 120 |
| M013 | Stefan Mueller | regular | 1993-02-27 | 32 | 2020-05-05 | No | 120 |
| M014 | Fabienne Schmid | student | 2001-08-08 | 24 | 2023-02-01 | No | 80 |
| M015 | Urs Weber | pensioner | 1955-04-30 | 70 | 1990-03-01 | No | 80 |
| M016 | Mia Weber | regular | 2008-12-31 | 17 | 2022-01-15 | No | 60 |
| M017 | Daniel Graf | regular | 1985-05-16 | 40 | 2026-07-01 | Yes (Jul 1) | 60 |
| M018 | Elena Rossi | regular | 1995-12-02 | 30 | 2021-06-01 | No | 120 |
| M019 | Kevin Baumann | regular | 2010-03-03 | 15 | 2026-06-30 | No | 60 |
| M020 | Peter Zimmermann | regular | 1972-01-08 | 53 | 2011-04-01 | No | 120 |
| M021 | Sabine Zimmermann | regular | 1974-09-25 | 51 | 2011-04-01 | No | 120 |
| M022 | Tim Zimmermann | student | 2006-08-01 | 19 | 2014-04-01 | No | 80 |
| M023 | Hans Fischer | honorary | 1944-07-14 | 81 | 1968-01-01 | No | 0 |
| M024 | Nadine Lehmann | regular | 1991-11-11 | 34 | 2018-09-01 | Yes (Sep) | 60 |

**Reasoning for key cases:**
- M016 Mia Weber: Born 2008-12-31, age on 2026-01-01 is 17 (turns 18 on 2026-12-31). Under 18 -> fee 60.
- M017 Daniel Graf: Born 1985-05-16, age 40. Joined 2026-07-01, which is July 1st (after end of June) -> half fee: 120/2 = 60.
- M018 Elena Rossi: Born 1995-12-02, age 30. Joined 2021-06-01, which is June 1st (before end of June) -> full fee: 120.
- M019 Kevin Baumann: Born 2010-03-03, age 15. Joined 2026-06-30, which is June 30th (NOT after end of June) -> full fee: 60 (under 18).
- M022 Tim Zimmermann: Born 2006-08-01, age 19 (turns 20 on 2026-08-01). Student -> fee 80.

### 10.2 Family Totals

| Family | Members | Individual Fees | Sum | Capped at 260? | Family Obligation |
|--------|---------|----------------|-----|----------------|-------------------|
| F01 (Huber) | M001, M002, M003, M004 | 120+120+60+60 | 360 | Yes | 260 |
| F02 (Steiner) | M009, M010 | 60+120 | 180 | No | 180 |
| F03 (Zimmermann) | M020, M021, M022 | 120+120+80 | 320 | Yes | 260 |

### 10.3 Payment Matching

| # | Date | Amount | Sender | Reference | Matched To | Reason |
|---|------|--------|--------|-----------|------------|--------|
| 1 | 2026-01-15 | 260.00 | Thomas Huber | Mitgliederbeitrag Familie Huber 2026 | F01 | "Familie Huber" matches family F01 |
| 2 | 2026-01-20 | 120.00 | Marco Bianchi | Beitrag 2026 M005 | M005 | Reference contains "M005" |
| 3 | 2026-02-03 | 80.00 | S. Meier | Jahresbeitrag | M006 | "S. Meier" matches Sandra Meier (abbreviated first name) |
| 4 | 2026-02-10 | 40.00 | Jonas Keller | Beitrag Teil 1 | M007 | Sender name matches Jonas Keller |
| 5 | 2026-02-14 | 180.00 | P. Steiner | Familie Steiner | F02 | "Familie Steiner" matches family F02 |
| 6 | 2026-03-01 | 120.00 | Claudia Mueller | Mitgliederbeitrag | M012 | "Claudia Mueller" matches Claudia Mueller (umlaut normalization) |
| 7 | 2026-03-05 | 150.00 | Elena Rossi | Beitrag 2026 | M018 | Sender name matches Elena Rossi |
| 8 | 2026-03-10 | 40.00 | Jonas Keller | Beitrag Teil 2 | M007 | Sender name matches Jonas Keller |
| 9 | 2026-03-22 | 60.00 | Fabienne Schmidt | M014 Beitrag | M014 | Reference contains "M014" |
| 10 | 2026-04-02 | 80.00 | Hr. Weber | Beitrag Urs | M015 | "Hr. Weber" -> ignore title, "Urs" matches Urs Weber |
| 11 | 2026-04-18 | 50.00 | R. Kunz | Spende Grillfest | UNMATCHED | No member named Kunz; donation |
| 12 | 2026-05-07 | 120.00 | N. Lehmann | Mitgliedschaft | M024 | "N. Lehmann" matches Nadine Lehmann |
| 13 | 2026-06-12 | 60.00 | Baumann Kevin | Beitrag | M019 | "Baumann Kevin" matches Kevin Baumann (reversed) |
| 14 | 2026-09-01 | 60.00 | Beat Frei | Beitrag 2026 | M011 | Sender name matches Beat Frei |
| 15 | 2026-09-14 | 35.00 | Sammelkonto Kuchenverkauf | Kuchenstand Dorffest | UNMATCHED | Not a member payment |
| 16 | 2026-10-02 | 100.00 | Zimmermann | Familie Zimmermann Teilzahlung | F03 | "Familie Zimmermann" matches family F03 |
| 17 | 2026-11-03 | 100.00 | Sabine Zimmermann | Rest Familie | F03 | Family payment for F03 |

### 10.4 Balance Calculations

#### Individual Members (not in families with outstanding debt):

| Member ID | Fee | Payments | Remaining | In owed.csv? |
|-----------|-----|----------|-----------|--------------|
| M005 | 60 | 120 (overpaid) | 0 | No |
| M006 | 80 | 80 | 0 | No |
| M007 | 40 | 80 (overpaid) | 0 | No |
| M011 | 60 | 60 | 0 | No |
| M012 | 120 | 120 | 0 | No |
| M014 | 80 | 60 | 20 | Yes |
| M015 | 80 | 80 | 0 | No |
| M018 | 120 | 150 (overpaid) | 0 | No |
| M019 | 60 | 60 | 0 | No |
| M024 | 60 | 120 (overpaid) | 0 | No |
| M008 | 0 | 0 | 0 | No (honorary) |
| M023 | 0 | 0 | 0 | No (honorary) |

#### Family F01 (Huber):
- Individual fees: 120+120+60+60 = 360. Family obligation: capped at 260.
- Payments received: 260. Family remaining: 0.
- All family members paid in full. None appear in owed.csv.

#### Family F02 (Steiner):
- Individual fees: 60+120 = 180. Family obligation: 180.
- Payments received: 180. Family remaining: 0.
- All family members paid in full. None appear in owed.csv.

#### Family F03 (Zimmermann):
- Individual fees: 120+120+80 = 320. Family obligation: capped at 260.
- Payments received: 100 + 100 = 200. Family remaining: 60.
- Distribution (proportional to individual fees):
  - M020: 120 * (60/320) = 22.50
  - M021: 120 * (60/320) = 22.50
  - M022: 80 * (60/320) = 15.00

| Member ID | Individual Fee | Remaining | In owed.csv? |
|-----------|---------------|-----------|--------------|
| M020 | 120 | 22.50 | Yes |
| M021 | 120 | 22.50 | Yes |
| M022 | 80 | 15.00 | Yes |

### 10.5 Members with No Payments (not in families):

| Member ID | Name | Fee | Payments | Remaining | In owed.csv? |
|-----------|------|-----|----------|-----------|--------------|
| M013 | Stefan Mueller | 120 | 0 | 120 | Yes |
| M016 | Mia Weber | 60 | 0 | 60 | Yes |
| M017 | Daniel Graf | 60 | 0 | 60 | Yes |

### 10.6 Final Expected owed.csv

```csv
member_id,amount
M013,120
M014,20
M016,60
M017,60
M020,22.5
M021,22.5
M022,15
```

**Explanation per line:**
- **M013 (Stefan Mueller):** Fee 120, no payments received. Owes 120.
- **M014 (Fabienne Schmid):** Fee 80, paid 60. Owes 20.
- **M016 (Mia Weber):** Fee 60, no payments received. Owes 60.
- **M017 (Daniel Graf):** Fee 60 (half due to late joining), no payments received. Owes 60.
- **M020 (Peter Zimmermann):** Family F03, proportional remaining: 120/320 * 60 = 22.50.
- **M021 (Sabine Zimmermann):** Family F03, proportional remaining: 120/320 * 60 = 22.50.
- **M022 (Tim Zimmermann):** Family F03, proportional remaining: 80/320 * 60 = 15.

**Members NOT in owed.csv (and why):**
- M001-M004 (F01 Huber): Family fully paid.
- M005: Overpaid (paid 120, owed 60).
- M006: Fully paid (80/80).
- M007: Overpaid (paid 80, owed 40).
- M008: Honorary, fee 0.
- M009-M010 (F02 Steiner): Family fully paid.
- M011: Fully paid.
- M012: Fully paid.
- M015: Fully paid.
- M018: Overpaid (paid 150, owed 120).
- M019: Fully paid.
- M023: Honorary, fee 0.
- M024: Overpaid (paid 120, owed 60).

**Unmatched payments (for summary):**
- R. Kunz, 50.00, "Spende Grillfest"
- Sammelkonto Kuchenverkauf, 35.00, "Kuchenstand Dorffest"
