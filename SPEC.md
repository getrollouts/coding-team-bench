# Specification Document (SPEC.md)

## 1. Overview

This program manages a sports club's member fees, bank payments, and generates reports.
It processes two input CSV files (`members.csv` and `bank.csv`) and produces output files
in a specified output directory, including `owed.csv`.

## 2. Input Files

### 2.1 members.csv
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

- `member_id`: Unique identifier (e.g., M001)
- `name`: Full name of the member
- `birth_date`: Date of birth in YYYY-MM-DD format
- `address`: Member's address
- `email`: Email address (may be empty)
- `joined`: Date the member joined the club in YYYY-MM-DD format
- `family_id`: Family identifier (e.g., F01), or empty if not in a family
- `status`: One of: `regular`, `pensioner`, `student`, `honorary`

### 2.2 bank.csv
Columns: `date`, `amount`, `sender`, `reference`

- `date`: Payment date in YYYY-MM-DD format
- `amount`: Payment amount (decimal number)
- `sender`: Name of the person/entity who made the payment
- `reference`: Reference text provided with the payment (may contain names, member IDs, family names, etc.)

## 3. Fee Calculation Rules

### 3.1 Base Fees by Category

| Category | Fee |
|----------|-----|
| Adults (18 years or older on January 1 of the fee year) | 120 |
| Children/Teenagers (under 18 on January 1 of the fee year) | 60 |
| Students | 80 |
| Pensioners | 80 |
| Honorary members | 0 |

**Assumption**: The "fee year" is determined from the payment dates in bank.csv. 
If all payments are in 2026, the fee year is 2026. The age is calculated as of 
January 1 of the fee year.

**Assumption**: "Student" and "pensioner" status is taken from the `status` column in 
members.csv. A member's status does not change over time.

### 3.2 Family Cap

- A family's total fee obligation is capped at 260 per year.
- If the sum of individual fees for all members in a family exceeds 260, the total 
  family obligation is 260.
- If the sum is 260 or less, the total is the sum of individual fees.

**Assumption**: When the family cap applies, the individual obligation for each family 
member is reduced proportionally based on their individual fee relative to the total 
individual fees before the cap.

### 3.3 Late Joining Discount

- Any member who joins **after June 30** (i.e., on July 1 or later) of any year pays 
  **half** the regular fee for that year.
- "After the end of June" means the `joined` date is strictly greater than June 30 
  of the fee year.
- June 30 itself is NOT after the end of June; July 1 IS after the end of June.

**Assumption**: The late joining discount applies based on the year the member joined 
relative to the fee year. If a member joined after June 30 of the fee year, they pay 
half. If they joined before or on June 30, they pay the full fee.

### 3.4 Honorary Members

- Honorary members pay nothing (fee = 0).
- They are excluded from owed.csv since they owe nothing.

## 4. Payment Matching

### 4.1 Matching Strategy

Bank payments must be matched to members or families using the `sender` and `reference` 
fields. The matching should handle:

1. **Exact name match**: Match `sender` to member `name` (case-insensitive, ignoring 
   titles like "Hr.", "Fr.", initials).
2. **Member ID match**: Match member ID (e.g., "M005") found in the `reference` field.
3. **Family match**: Match family identifiers (e.g., "Familie Huber", "Familie Steiner", 
   "Familie Zimmermann") to the corresponding family.
4. **Partial name match**: Handle misspelled names, initials, and partial names 
   (e.g., "S. Meier" → Sandra Meier, "P. Steiner" → Patrick Steiner, "Fabienne 
   Schmidt" → Fabienne Schmid with typo).
5. **Multiple payments**: A member or family may pay in multiple installments. All 
   payments must be accumulated.

### 4.2 Special Cases in Bank Payments

1. **Overpayments**: If a member/family pays more than they owe, the excess is noted 
   but does not create a negative owed amount. The member is marked as fully paid.
   
2. **Underpayments**: If a member/family pays less than they owe, the remaining amount 
   is recorded as owed.

3. **Unmatched payments**: Payments that cannot be matched to any member or family 
   should be flagged as unmatched (e.g., donations, unrelated transactions). These 
   are NOT counted as member payments.

4. **Family payments**: When a family pays, the total amount is attributed to the 
   family. The individual owed amounts are then calculated proportionally.

5. **Split payments**: Members may pay in multiple parts (e.g., "Beitrag Teil 1", 
   "Beitrag Teil 2"). All parts must be accumulated for the same member/family.

### 4.3 Unmatched Payment Examples

Payments that should NOT be matched:
- Donations (e.g., "Spende Grillfest")
- Non-member transactions (e.g., "Kuchenstand Dorffest")
- Any payment where the sender/reference cannot be reasonably matched to a member or family

## 5. Reminder and Fee Rules

### 5.1 First Reminder

- A reminder is sent to any member who has not fully paid their fee.
- The first reminder is a friendly text file.

### 5.2 Second Reminder with Fee

- If a member has not paid 30 days after the first reminder, a second reminder is sent.
- The second reminder adds a fee of 10 to the member's outstanding balance.

**Assumption**: The program should track the date of the first reminder and compare 
against payment dates to determine if 30 days have passed. Since the brief does not 
specify exact reminder dates, the program should:
- Assume the first reminder is sent at a configurable date (or after processing).
- Compare each member's last payment date (or lack thereof) against the first reminder 
  date + 30 days.
- If the member has not paid by that date, add a fee of 10.

**Assumption**: For the purpose of owed.csv, the fee of 10 is added to the member's 
owed amount if they are subject to the second reminder.

## 6. Output Files

### 6.1 owed.csv

- Located in the output directory.
- Contains exactly two columns: `member_id` and `amount`.
- One row per member who still owes money (amount > 0).
- Members who owe 0 or have overpaid are NOT included.
- The `amount` column contains the outstanding balance, rounded to 2 decimal places.

### 6.2 Reminder Letters

- Text files for each member who has not fully paid.
- Friendly tone.
- Second reminders include the additional fee of 10.

### 6.3 Yearly Summary

- Income per category (adult, child, student, pensioner).
- Total amount still open (outstanding).
- List of unmatched payments.

## 7. Expected Output for Example Files

Based on the example files provided, here is the expected content of `owed.csv`:

### 7.1 Fee Calculations

| Member ID | Name | Status | Age (Jan 1, 2026) | Joined | Late? | Base Fee | Family | Individual Fee |
|-----------|------|--------|-------------------|--------|-------|----------|--------|----------------|
| M001 | Anna Huber | regular | 41 | 2015-02-01 | No | 120 | F01 | 120 |
| M002 | Thomas Huber | regular | 43 | 2015-02-01 | No | 120 | F01 | 120 |
| M003 | Lea Huber | regular | 13 | 2018-03-15 | No | 60 | F01 | 60 |
| M004 | Nico Huber | regular | 10 | 2021-04-01 | No | 60 | F01 | 60 |
| M005 | Marco Bianchi | regular | 35 | 2019-08-20 | Yes | 60 | None | 60 |
| M006 | Sandra Meier | pensioner | 68 | 2003-01-01 | No | 80 | None | 80 |
| M007 | Jonas Keller | student | 22 | 2022-09-01 | Yes | 40 | None | 40 |
| M008 | Ruth Brunner | honorary | 77 | 1975-05-01 | No | 0 | None | 0 |
| M009 | Laura Steiner | regular | 16 | 2024-03-01 | No | 60 | F02 | 60 |
| M010 | Patrick Steiner | regular | 49 | 2024-03-01 | No | 120 | F02 | 120 |
| M011 | Beat Frei | regular | 46 | 2026-08-15 | Yes | 60 | None | 60 |
| M012 | Claudia Müller | regular | 37 | 2017-01-10 | No | 120 | None | 120 |
| M013 | Stefan Müller | regular | 32 | 2020-05-05 | No | 120 | None | 120 |
| M014 | Fabienne Schmid | student | 24 | 2023-02-01 | No | 80 | None | 80 |
| M015 | Urs Weber | pensioner | 70 | 1990-03-01 | No | 80 | None | 80 |
| M016 | Mia Weber | regular | 17 | 2022-01-15 | No | 60 | None | 60 |
| M017 | Daniel Graf | regular | 41 | 2026-07-01 | Yes | 60 | None | 60 |
| M018 | Elena Rossi | regular | 30 | 2021-06-01 | No | 120 | None | 120 |
| M019 | Kevin Baumann | regular | 16 | 2026-06-30 | No | 60 | None | 60 |
| M020 | Peter Zimmermann | regular | 53 | 2011-04-01 | No | 120 | F03 | 120 |
| M021 | Sabine Zimmermann | regular | 51 | 2011-04-01 | No | 120 | F03 | 120 |
| M022 | Tim Zimmermann | student | 19 | 2014-04-01 | No | 80 | F03 | 80 |
| M023 | Hans Fischer | honorary | 81 | 1968-01-01 | No | 0 | None | 0 |
| M024 | Nadine Lehmann | regular | 34 | 2018-09-01 | Yes | 60 | None | 60 |

### 7.2 Family Cap Application

| Family | Total Individual Fees | Cap Applied? | Family Obligation |
|--------|----------------------|--------------|-------------------|
| F01 (Huber) | 120+120+60+60 = 360 | Yes | 260 |
| F02 (Steiner) | 60+120 = 180 | No | 180 |
| F03 (Zimmermann) | 120+120+80 = 320 | Yes | 260 |

### 7.3 Payment Matching

| Payment | Amount | Matched To | Reason |
|---------|--------|------------|--------|
| 2026-01-15, Thomas Huber, "Mitgliederbeitrag Familie Huber 2026" | 260 | F01 | Name match + "Familie Huber" reference |
| 2026-01-20, Marco Bianchi, "Beitrag 2026 M005" | 120 | M005 | Name match + M005 in reference |
| 2026-02-03, S. Meier, "Jahresbeitrag" | 80 | M006 | Initial match "S. Meier" → Sandra Meier |
| 2026-02-10, Jonas Keller, "Beitrag Teil 1" | 40 | M007 | Name match, part 1 |
| 2026-02-14, P. Steiner, "Familie Steiner" | 180 | F02 | Initial "P. Steiner" + "Familie Steiner" reference |
| 2026-03-01, Claudia Mueller, "Mitgliederbeitrag" | 120 | M012 | Name match (Mueller vs Müller) |
| 2026-03-05, Elena Rossi, "Beitrag 2026" | 150 | M018 | Name match |
| 2026-03-10, Jonas Keller, "Beitrag Teil 2" | 40 | M007 | Name match, part 2 |
| 2026-03-22, Fabienne Schmidt, "M014 Beitrag" | 60 | M014 | M014 in reference, name match (Schmidt vs Schmid) |
| 2026-04-02, Hr. Weber, "Beitrag Urs" | 80 | M015 | "Hr. Weber" + "Urs" → Urs Weber |
| 2026-04-18, R. Kunz, "Spende Grillfest" | 50 | **Unmatched** | Donation, not a member payment |
| 2026-05-07, N. Lehmann, "Mitgliedschaft" | 120 | M024 | Initial "N. Lehmann" → Nadine Lehmann |
| 2026-06-12, Baumann Kevin, "Beitrag" | 60 | M019 | Name match (reversed order) |
| 2026-09-01, Beat Frei, "Beitrag 2026" | 60 | M011 | Name match |
| 2026-09-14, Sammelkonto Kuchenverkauf, "Kuchenstand Dorffest" | 35 | **Unmatched** | Not a member payment |
| 2026-10-02, Zimmermann, "Familie Zimmermann Teilzahlung" | 100 | F03 | "Zimmermann" + "Familie Zimmermann" reference |
| 2026-11-03, Sabine Zimmermann, "Rest Familie" | 100 | F03 | Name match + "Rest Familie" |

### 7.4 Individual Owed Calculations

**F01 (Huber)**:
- Family obligation: 260 (capped from 360)
- Family paid: 260
- Remaining: 0
- All F01 members: **Owed = 0**

**F02 (Steiner)**:
- Family obligation: 180
- Family paid: 180
- Remaining: 0
- All F02 members: **Owed = 0**

**F03 (Zimmermann)**:
- Individual fees: Peter=120, Sabine=120, Tim=80 (total=320)
- Family obligation: 260 (capped from 320)
- Proportional individual obligations: Peter=97.50, Sabine=97.50, Tim=65.00
- Family paid: 100 + 100 = 200
- Remaining: 60
- Distributed proportionally: Peter=22.50, Sabine=22.50, Tim=15.00

**Individual members**:
- M005 Marco Bianchi: Fee=60, Paid=120, Owed=0 (overpaid)
- M006 Sandra Meier: Fee=80, Paid=80, Owed=0
- M007 Jonas Keller: Fee=40, Paid=80, Owed=0 (overpaid)
- M008 Ruth Brunner: Fee=0, Paid=0, Owed=0 (honorary)
- M011 Beat Frei: Fee=60, Paid=60, Owed=0
- M012 Claudia Müller: Fee=120, Paid=120, Owed=0
- M013 Stefan Müller: Fee=120, Paid=0, Owed=120
- M014 Fabienne Schmid: Fee=80, Paid=60, Owed=20
- M015 Urs Weber: Fee=80, Paid=80, Owed=0
- M016 Mia Weber: Fee=60, Paid=0, Owed=60
- M017 Daniel Graf: Fee=60, Paid=0, Owed=60
- M018 Elena Rossi: Fee=120, Paid=150, Owed=0 (overpaid)
- M019 Kevin Baumann: Fee=60, Paid=60, Owed=0
- M023 Hans Fischer: Fee=0, Paid=0, Owed=0 (honorary)
- M024 Nadine Lehmann: Fee=60, Paid=120, Owed=0 (overpaid)

### 7.5 Expected owed.csv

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

**Reason per line**:
- M013 (Stefan Müller): Regular adult, full fee 120, no payments made, owes 120.
- M014 (Fabienne Schmid): Student, fee 80, paid 60, owes 20.
- M016 (Mia Weber): Regular child (under 18), fee 60, no payments made, owes 60.
- M017 (Daniel Graf): Regular adult, joined 2026-07-01 (after June 30), half fee 60, no payments made, owes 60.
- M020 (Peter Zimmermann): Family F03, proportional obligation 97.50, family paid 200/260, owes 22.50.
- M021 (Sabine Zimmermann): Family F03, proportional obligation 97.50, family paid 200/260, owes 22.50.
- M022 (Tim Zimmermann): Family F03, proportional obligation 65.00, family paid 200/260, owes 15.00.

## 8. Assumptions

1. **Fee year**: Determined from the year of bank payments. If payments span multiple 
   years, the program should handle this, but the example suggests a single year.

2. **Age calculation**: Age is calculated as of January 1 of the fee year. A person 
   turns 18 on their birthday, but for fee purposes, the age on Jan 1 determines the 
   category.

3. **Family cap distribution**: When the family cap applies, individual obligations are 
   reduced proportionally based on each member's individual fee relative to the total 
   individual fees before the cap.

4. **Payment matching**: The program should use fuzzy matching for names, handling 
   title prefixes (Hr., Fr.), initials, misspellings, and reversed name order.

5. **Unmatched payments**: Payments that cannot be matched to any member or family are 
   flagged but do not affect the owed calculations.

6. **Reminder fees**: The fee of 10 is added if a member has not paid 30 days after 
   the first reminder. The exact reminder date is not specified, so this should be 
   configurable.

7. **Rounding**: All monetary amounts are rounded to 2 decimal places.

8. **Honorary members**: Honorary members have a fee of 0 and are excluded from 
   owed.csv.

9. **Overpayments**: Overpayments are not refunded or carried forward. The member is 
   simply marked as fully paid.

## 9. Special Cases to Handle

1. **Member with no family_id but in a family**: Some members may not have a family_id 
   but share an address with family members. The program should use family_id as the 
   primary grouping mechanism.

2. **Multiple payments for the same member**: Accumulate all payments for the same 
   member/family.

3. **Payment references with member IDs**: Parse member IDs from reference text 
   (e.g., "M005").

4. **Family name variations**: Handle "Familie Huber", "Familie Steiner", "Familie 
   Zimmermann", and just "Zimmermann" as family references.

5. **Name variations**: Handle "Mueller" vs "Müller", "Schmidt" vs "Schmid", "S. Meier" 
   vs "Sandra Meier", "Hr. Weber" vs "Urs Weber".

6. **Empty email fields**: Some members have empty email addresses. This should not 
   affect fee calculations.

7. **Members joining mid-year**: Apply the half-fee rule correctly for members who 
   join after June 30.

8. **Family payments from one parent**: When one parent pays for the family, the 
   payment should be attributed to the family, not an individual.

9. **Split payments**: Handle partial payments that add up to the full amount.

10. **Overpayment by a family**: If a family pays more than their obligation, the 
    excess is not refunded but the family is marked as fully paid.

## 10. Program Interface

The program is started from the repository root with:
```
bash run.sh <members.csv> <bank.csv> <output_dir>
```

- `members.csv`: Path to the members CSV file
- `bank.csv`: Path to the bank payments CSV file
- `output_dir`: Directory where output files will be written

Output files:
- `owed.csv`: List of members who still owe money (member_id, amount)
- Reminder letters: Text files in the output directory
- Yearly summary: Summary report in the output directory
