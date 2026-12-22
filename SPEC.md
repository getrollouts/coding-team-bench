# SPECIFICATION: Club Fee Management System

## 1. Overview

A program that manages a sports club's membership fees and bank payments. It reads a member list and bank payments, calculates what each member owes, and produces an `owed.csv` file listing members who still have outstanding balances.

## 2. Input Files

### 2.1. Members CSV (`members.csv`)
Columns: `member_id`, `name`, `birth_date`, `address`, `email`, `joined`, `family_id`, `status`

- `member_id`: Unique identifier (e.g., "M001")
- `name`: Full name of the member
- `birth_date`: Date of birth in YYYY-MM-DD format
- `address`: Mailing address
- `email`: Email address (may be empty)
- `joined`: Date the member joined the club in YYYY-MM-DD format
- `family_id`: Family identifier (e.g., "F01"). Empty string or missing for non-family members.
- `status`: One of `regular`, `student`, `pensioner`, `honorary`

### 2.2. Bank CSV (`bank.csv`)
Columns: `date`, `amount`, `sender`, `reference`

- `date`: Payment date in YYYY-MM-DD format
- `amount`: Payment amount (positive number, may have decimal places)
- `sender`: Name of the person who made the payment
- `reference`: Payment reference/description (free text, may contain names, member IDs, family names)

## 3. Fee Calculation Rules

### 3.1. Base Fees by Category

| Category | Base Fee |
|----------|----------|
| Regular adult (18 or older) | 120 |
| Child/Teenager (under 18) | 60 |
| Student | 80 |
| Pensioner | 80 |
| Honorary member | 0 |

**Age calculation**: A member's age is determined as of January 1 of the reference year (the year of the bank payments, typically 2026). If `birth_date` year + 18 > reference year, the member is under 18.

**Priority**: `honorary` status takes precedence (fee = 0 regardless of other factors). For non-honorary members, check `status` first (student/pensioner = 80), then age (under 18 = 60), otherwise regular adult = 120.

### 3.2. Half-Year Rule

If a member joins **after the end of June** (i.e., on or after July 1st) of the reference year, they pay **half** their calculated fee for that year.

- "End of June" = June 30th
- Joining on June 30th: full fee
- Joining on July 1st or later: half fee

### 3.3. Family Cap

Members sharing the same `family_id` form a family. The **total amount a family owes is capped at 260**, regardless of the sum of individual fees.

**Implementation**: 
1. Calculate each family member's individual fee (applying age, status, and half-year rules)
2. Sum all individual fees within the family
3. If the sum exceeds 260, the family's total obligation is reduced to 260
4. Individual owed amounts are calculated proportionally based on each member's share of the total individual fees

**Example**: Family with members owing 120, 120, 80 (total 320). Cap is 260. Reduction factor = 260/320 = 0.8125. Individual effective obligations: 97.50, 97.50, 65.00.

### 3.4. Honorary Members

Honorary members (`status = "honorary"`) pay **nothing** (fee = 0). They are excluded from family cap calculations (their fee is 0, so they don't affect the family total). **Assumption**: Honorary members can still be part of a family (have a `family_id`), but their 0 fee doesn't contribute to the family total.

## 4. Payment Matching

### 4.1. Matching Strategy

Bank payments must be matched to members or families. The matching should handle:

1. **Member ID in reference**: If the reference contains a member ID (e.g., "M005"), match to that member directly.
2. **Family name in reference**: If the reference contains "Familie [Name]" or "family [Name]" (case-insensitive), match to all members with that family name in their address or to the family_id if identifiable.
3. **Sender name matching**: Match the sender name to member names using fuzzy matching:
   - Handle misspellings (e.g., "Mueller" vs "Müller", "Schmidt" vs "Schmid")
   - Handle initials (e.g., "S. Meier" -> Sandra Meier)
   - Handle titles (e.g., "Hr. Weber" -> Mr. Weber -> find Weber)
   - Handle name order variations (e.g., "Baumann Kevin" -> Kevin Baumann)
   - Normalize unicode characters (e.g., u -> u)
4. **Unmatched payments**: Payments that cannot be confidently matched to any member or family are recorded as unmatched and reported in the summary.

### 4.2. Payment Application

- **Individual payments**: Applied to the matched member's outstanding balance.
- **Family payments**: Applied to the family's total outstanding balance.
- **Partial payments**: A member/family may pay in multiple installments. Track cumulative payments.
- **Overpayments**: If a member/family pays more than they owe, the overpayment is noted but **does not create a negative balance**. The member is considered fully paid (amount = 0 in owed.csv). Overpayments are NOT refunded or carried forward to other members.
- **Payment order**: Process payments in chronological order (by date).

### 4.3. Special Cases in Bank Payments

| Scenario | Handling |
|----------|----------|
| Misspelled name in sender/reference | Use fuzzy matching with normalization |
| Member ID in reference | Direct match to member_id |
| Family name in reference | Match to family, apply to family cap |
| One parent paying for family | Apply payment to family total |
| Split payments ("Teil 1", "Teil 2") | Accumulate all parts for the same member/family |
| Overpayment | Mark as fully paid, do not carry forward |
| Non-member payment (donations, events) | Mark as unmatched, report in summary |
| Payment by someone not in member list | Try to match via reference; if no match, unmatched |

## 5. Reminder System

### 5.1. First Reminder

- Send a friendly reminder letter to every member who hasn't fully paid.
- Reminder letters are text files in the output directory.

### 5.2. Second Reminder

- If a member hasn't paid **30 days after the first reminder**, send a second reminder.
- The second reminder adds a **fee of 10** to the member's outstanding amount.
- **Assumption**: The program assumes a fixed date for the first reminder (e.g., a configurable date). If the program runs on a date that is more than 30 days after the first reminder date, members who still haven't paid get the 10 fee added.
- **Assumption**: The first reminder date is configurable or defaults to a specific date (e.g., March 1st of the reference year). This needs clarification.

## 6. Output Files

### 6.1. owed.csv (Required)

- **Location**: `<output_dir>/owed.csv`
- **Columns**: `member_id`, `amount`
- **Content**: One row per member who **still owes money** (amount > 0)
- **amount**: The outstanding balance (positive number, rounded to 2 decimal places)
- **Order**: Sorted by `member_id` ascending
- **Only members with amount > 0** are included. Members who are fully paid, honorary, or have overpaid are excluded.

### 6.2. Reminder Letters

- Text files in `<output_dir>/`
- One file per member who hasn't fully paid
- Friendly, polite tone

### 6.3. Yearly Summary

- A summary file in `<output_dir>/`
- Income per category (adult, child, student, pensioner)
- Total still outstanding
- List of unmatched payments

### 6.4. Data Safety

- The program must not lose data if it crashes halfway through.
- **Assumption**: Write to temporary files and rename atomically, or write all outputs only after successful processing.

## 7. Command Line Interface

```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

- `members.csv`: Path to the members CSV file
- `bank.csv`: Path to the bank payments CSV file
- `output_dir`: Directory where output files will be written

## 8. Assumptions

1. **Reference year**: The year of the bank payments (extracted from payment dates) is the fee year.
2. **Family cap allocation**: When a family's total fee exceeds 260, individual obligations are reduced proportionally based on each member's share of the total individual fees.
3. **Overpayments**: Overpayments are not refunded or carried forward. A member who overpays is considered fully paid (0 owed).
4. **First reminder date**: A fixed date (e.g., March 1st of the reference year) is used as the first reminder date. This needs clarification from the client.
5. **Second reminder fee**: The 10 fee is added only if the current date is more than 30 days after the first reminder date AND the member still hasn't paid.
6. **Honorary members in families**: Honorary members can have a `family_id`, but their 0 fee doesn't affect the family cap calculation.
7. **Matching confidence**: The program should use a best-effort matching strategy. If multiple members could match a payment, prefer the most specific match (e.g., member ID > name match > fuzzy name match).
8. **Currency**: All amounts are in a single currency (likely CHF based on .ch email domains). No currency conversion needed.
9. **Payment dates**: All payments are within the reference year. No need to handle payments from previous or future years.

## 9. Expected Output for Example Files

### 9.1. Fee Calculations for Example Members

| member_id | name | status | birth | age | joined | family | base fee | half? | final fee |
|-----------|------|--------|-------|-----|--------|--------|----------|-------|-----------|
| M001 | Anna Huber | regular | 1984 | 42 | 2015-02-01 | F01 | 120 | No | 120 |
| M002 | Thomas Huber | regular | 1982 | 44 | 2015-02-01 | F01 | 120 | No | 120 |
| M003 | Lea Huber | regular | 2012 | 14 | 2018-03-15 | F01 | 60 | No | 60 |
| M004 | Nico Huber | regular | 2015 | 11 | 2021-04-01 | F01 | 60 | No | 60 |
| M005 | Marco Bianchi | regular | 1990 | 36 | 2019-08-20 | - | 120 | Yes (Aug) | 60 |
| M006 | Sandra Meier | pensioner | 1957 | 69 | 2003-01-01 | - | 80 | No | 80 |
| M007 | Jonas Keller | student | 2003 | 23 | 2022-09-01 | - | 80 | Yes (Sep) | 40 |
| M008 | Ruth Brunner | honorary | 1948 | 78 | 1975-05-01 | - | 0 | - | 0 |
| M009 | Laura Steiner | regular | 2009 | 17 | 2024-03-01 | F02 | 60 | No | 60 |
| M010 | Patrick Steiner | regular | 1976 | 50 | 2024-03-01 | F02 | 120 | No | 120 |
| M011 | Beat Frei | regular | 1979 | 47 | 2026-08-15 | - | 120 | Yes (Aug) | 60 |
| M012 | Claudia Muller | regular | 1988 | 38 | 2017-01-10 | - | 120 | No | 120 |
| M013 | Stefan Muller | regular | 1993 | 33 | 2020-05-05 | - | 120 | No | 120 |
| M014 | Fabienne Schmid | student | 2001 | 25 | 2023-02-01 | - | 80 | No | 80 |
| M015 | Urs Weber | pensioner | 1955 | 71 | 1990-03-01 | - | 80 | No | 80 |
| M016 | Mia Weber | regular | 2008 | 17 | 2022-01-15 | - | 60 | No | 60 |
| M017 | Daniel Graf | regular | 1985 | 41 | 2026-07-01 | - | 120 | Yes (Jul) | 60 |
| M018 | Elena Rossi | regular | 1995 | 31 | 2021-06-01 | - | 120 | No | 120 |
| M019 | Kevin Baumann | regular | 2010 | 16 | 2026-06-30 | - | 60 | No (Jun 30) | 60 |
| M020 | Peter Zimmermann | regular | 1972 | 54 | 2011-04-01 | F03 | 120 | No | 120 |
| M021 | Sabine Zimmermann | regular | 1974 | 52 | 2011-04-01 | F03 | 120 | No | 120 |
| M022 | Tim Zimmermann | student | 2006 | 20 | 2014-04-01 | F03 | 80 | No | 80 |
| M023 | Hans Fischer | honorary | 1944 | 82 | 1968-01-01 | - | 0 | - | 0 |
| M024 | Nadine Lehmann | regular | 1991 | 35 | 2018-09-01 | - | 120 | Yes (Sep) | 60 |

### 9.2. Family Analysis

**Family F01** (Huber): M001(120) + M002(120) + M003(60) + M004(60) = 360. Cap: 260.
- Reduction factor: 260/360 = 0.7222
- Effective fees: M001=86.67, M002=86.67, M003=43.33, M004=43.33
- Payment: 260 by Thomas Huber (P1). Fully paid.
- **All F01 members: 0 owed**

**Family F02** (Steiner): M009(60) + M010(120) = 180. Cap: 260 (no reduction).
- Payment: 180 by P. Steiner (P5). Fully paid.
- **All F02 members: 0 owed**

**Family F03** (Zimmermann): M020(120) + M021(120) + M022(80) = 320. Cap: 260.
- Reduction factor: 260/320 = 0.8125
- Effective fees: M020=97.50, M021=97.50, M022=65.00
- Payments: 100 (P16) + 100 (P17) = 200
- Remaining: 60
- Remaining distributed proportionally: M020=22.50, M021=22.50, M022=15.00

### 9.3. Payment Matching Analysis

| Payment | Sender | Amount | Reference | Matched To | Reason |
|---------|--------|--------|-----------|------------|--------|
| P1 | Thomas Huber | 260 | Mitgliederbeitrag Familie Huber 2026 | F01 | Family name "Huber" in reference |
| P2 | Marco Bianchi | 120 | Beitrag 2026 M005 | M005 | Member ID M005 in reference |
| P3 | S. Meier | 80 | Jahresbeitrag | M006 | Initial "S." + surname "Meier" |
| P4 | Jonas Keller | 40 | Beitrag Teil 1 | M007 | Full name match |
| P5 | P. Steiner | 180 | Familie Steiner | F02 | Family name "Steiner" in reference |
| P6 | Claudia Mueller | 120 | Mitgliederbeitrag | M012 | Name match (Mueller = Muller) |
| P7 | Elena Rossi | 150 | Beitrag 2026 | M018 | Full name match |
| P8 | Jonas Keller | 40 | Beitrag Teil 2 | M007 | Full name match, second installment |
| P9 | Fabienne Schmidt | 60 | M014 Beitrag | M014 | Member ID M014 in reference; Schmidt approx Schmid |
| P10 | Hr. Weber | 80 | Beitrag Urs | M015 | Title "Hr." + first name "Urs" |
| P11 | R. Kunz | 50 | Spende Grillfest | UNMATCHED | Donation, not a fee payment |
| P12 | N. Lehmann | 120 | Mitgliedschaft | M024 | Initial "N." + surname "Lehmann" |
| P13 | Baumann Kevin | 60 | Beitrag | M019 | Name order reversed (Baumann Kevin = Kevin Baumann) |
| P14 | Beat Frei | 60 | Beitrag 2026 | M011 | Full name match |
| P15 | Sammelkonto Kuchenverkauf | 35 | Kuchenstand Dorffest | UNMATCHED | Event income, not a member fee |
| P16 | Zimmermann | 100 | Familie Zimmermann Teilzahlung | F03 | Family name "Zimmermann" in reference |
| P17 | Sabine Zimmermann | 100 | Rest Familie | F03 | Full name match + "Rest Familie" indicates family payment |

### 9.4. Expected owed.csv

```
member_id,amount
M013,120
M014,20
M016,60
M017,60
M020,22.5
M021,22.5
M022,15
```

**Reasoning per line:**
- **M013** (Stefan Muller): Regular adult, fee 120. No payment matched. Owes 120.
- **M014** (Fabienne Schmid): Student, fee 80. Paid 60 (P9, misspelled as "Schmidt"). Owes 20.
- **M016** (Mia Weber): Regular, under 18 (age 17), fee 60. No payment matched. Owes 60.
- **M017** (Daniel Graf): Regular adult, joined 2026-07-01 (after June), half fee = 60. No payment matched. Owes 60.
- **M020** (Peter Zimmermann): F03 member. Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50.
- **M021** (Sabine Zimmermann): F03 member. Effective fee 97.50. Same calculation: 22.50.
- **M022** (Tim Zimmermann): F03 member. Effective fee 65.00. Same calculation: 15.00.

**Members NOT in owed.csv (fully paid or no obligation):**
- M001-M004: F01 fully paid (260 cap met)
- M005: Overpaid (paid 120, owed 60)
- M006: Fully paid (80)
- M007: Fully paid (40)
- M008: Honorary (0)
- M009-M010: F02 fully paid (180)
- M011: Fully paid (60)
- M012: Fully paid (120)
- M015: Fully paid (80)
- M018: Overpaid (paid 150, owed 120)
- M019: Fully paid (60)
- M023: Honorary (0)
- M024: Overpaid (paid 120, owed 60)

## 10. Edge Cases to Handle

1. **Member with no family_id**: Treated as individual, no family cap.
2. **Family with one member**: No cap issue if individual fee <= 260.
3. **All honorary members in a family**: Family total = 0, no payment expected.
4. **Payment with no clear match**: Record as unmatched, don't assign to anyone.
5. **Multiple possible matches for a payment**: Use confidence scoring (member ID > exact name > fuzzy name > initial + surname).
6. **Payment amount doesn't match expected fee**: Accept any amount, track over/under payment.
7. **Empty bank.csv**: No payments to process, all members owe their full amount.
8. **Empty members.csv**: No members, owed.csv has only the header.
9. **Member joins exactly on June 30**: Full fee (not after end of June).
10. **Member joins on July 1**: Half fee.
11. **Age exactly 18 on Jan 1**: Adult (not under 18), regular fee.
12. **Age exactly 17 on Jan 1**: Child, 60 fee.
13. **Duplicate member IDs**: Should not occur, but if it does, last one wins or error.
14. **Family with mixed statuses**: Cap applies to total, individual fees calculated normally.
15. **Payment by non-member**: Try to match via reference; if no match, unmatched.
16. **Very large overpayment**: Treat as fully paid, excess is lost.
17. **Negative amounts in bank.csv**: Should not occur, but if so, treat as 0 or skip.
18. **Missing fields in CSV**: Handle gracefully (empty name, missing email, etc.).
