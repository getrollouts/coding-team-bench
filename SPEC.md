# SPEC.md - Fee Calculation and Payment Matching Specification

## 1. Overview

This document specifies the behavior of the club fee management program based on the brief (BRIEF.md) and the example data files (examples/members.csv, examples/bank.csv). The program reads a member list and bank payments, calculates what each member owes, matches payments to members, and produces an owed.csv file plus reminder letters and a yearly summary.

---

## 2. Input Files

### 2.1. Members CSV (<members.csv>)

Columns:
- member_id: Unique identifier (e.g., M001)
- name: Full name
- birth_date: Date of birth, format YYYY-MM-DD
- address: Full address (may contain commas, enclosed in quotes)
- email: Email address (may be empty)
- joined: Date the member joined the club, format YYYY-MM-DD
- family_id: Family identifier (e.g., F01), may be empty for non-family/single members
- status: One of regular, pensioner, student, honorary

### 2.2. Bank CSV (<bank.csv>)

Columns:
- date: Payment date, format YYYY-MM-DD
- amount: Payment amount (decimal, e.g., 260.00)
- sender: Name of the person who made the payment
- reference: Free-text reference field (may contain member ID, family name, misspelled names, etc.)

### 2.3. Output Directory (<output_dir>)

The program writes the following files into the output directory:
- owed.csv: Members who still owe money
- Reminder letter files (one per member who has not fully paid)
- Yearly summary file
- Any other auxiliary files as needed

---

## 3. Fee Rules

### 3.1. Base Fees by Category

| Category | Fee |
|----------|-----|
| Regular adult (age >= 18) | 120 CHF |
| Child/teenager under 18 (regular status) | 60 CHF |
| Student | 80 CHF |
| Pensioner | 80 CHF |
| Honorary member | 0 CHF |

**Age determination:** A member age is calculated as of the current year (2026 for this project). A member is considered under 18 if their 18th birthday has not yet occurred by December 31 of the current year.
- If birth_date + 18 years > December 31 of the current year, the member is under 18.
- If birth_date + 18 years <= December 31 of the current year, the member is 18 or older.

**Assumption:** The current year for fee calculation is 2026. This assumption should be confirmed with the client. Under 18 means the member has not yet turned 18 by December 31, 2026.

Examples:
- Mia Weber (born 2008-12-31): turns 18 on 2026-12-31, so she is under 18 for the entire year of 2026 -> fee = 60
- Laura Steiner (born 2009-02-14): turns 18 on 2027-02-14, so she is under 18 -> fee = 60
- Lea Huber (born 2012-05-09): turns 18 on 2030-05-09, so she is under 18 -> fee = 60
- Nico Huber (born 2015-11-21): turns 18 on 2033-11-21, so he is under 18 -> fee = 60
- Kevin Baumann (born 2010-03-03): turns 18 on 2028-03-03, so he is under 18 -> fee = 60
- Fabienne Schmid (born 2001-08-08): turns 18 on 2019-08-08, so she is 18+ -> status is student, fee = 80
- Tim Zimmermann (born 2006-08-01): turns 18 on 2024-08-01, so he is 18+ -> status is student, fee = 80

### 3.2. Half Fee for Late Joiners

If a member joins **after the end of June** (i.e., on or after July 1) of the **current year** (2026), they pay **half** their regular fee for that year.

- joined date >= 2026-07-01 -> half fee
- joined date <= 2026-06-30 -> full fee

**Assumption:** The half-fee rule applies only if the member joined date is after June 30 of the **current year** (2026). Members who joined in prior years pay full fee regardless of their original join month. This is because the brief says Anyone who joins after the end of June pays half for that year -- that year refers to the year of joining.

Examples:
- Beat Frei: joined 2026-08-15 -> half fee (120/2 = 60 for regular adult)
- Daniel Graf: joined 2026-07-01 -> half fee (120/2 = 60 for regular adult)
- Kevin Baumann: joined 2026-06-30 -> NOT after end of June -> full fee (60 for under 18)
- Marco Bianchi: joined 2019-08-20 -> prior year, full fee (120 for regular adult)
- Jonas Keller: joined 2022-09-01 -> prior year, full fee (80 for student)
- Nadine Lehmann: joined 2018-09-01 -> prior year, full fee (120 for regular adult)
- Elena Rossi: joined 2021-06-01 -> prior year, full fee (120 for regular adult)

### 3.3. Family Cap

A family (members sharing the same family_id) never pays more than **260 CHF in total**, regardless of the sum of individual fees.

- If the sum of individual fees for all members in a family is <= 260, the family total equals the sum.
- If the sum exceeds 260, the family total is capped at 260.

### 3.4. Honorary Members

Honorary members (status = honorary) pay **nothing**. Their fee is 0, and they never appear in owed.csv.

---

## 4. Payment Matching

### 4.1. Matching Strategy

The program must match bank payments to members by analyzing the sender and reference fields. The matching should be done in the following priority order:

1. **Member ID in reference:** If the reference contains a member ID (e.g., M005, M014), match the payment to that member.
2. **Family name in reference:** If the reference contains a family name (e.g., Familie Huber, Familie Steiner, Familie Zimmermann), match the payment to all members in that family.
3. **Sender name matching:** Try to match the sender field to a member name using fuzzy matching:
   - Exact match (case-insensitive)
   - Partial match (first name, last name, initials)
   - Handle common abbreviations and misspellings (e.g., S. Meier -> Sandra Meier, Hr. Weber -> Urs Weber, Claudia Mueller without umlaut -> Claudia Müller, Fabienne Schmidt misspelled -> Fabienne Schmid, N. Lehmann -> Nadine Lehmann, Zimmermann -> any Zimmermann family member)
4. **Unmatched payments:** Payments that cannot be matched to any member or family are recorded as unmatched payments and appear in the yearly summary.

### 4.2. Payment Allocation Rules

- **Individual payments:** If a payment is matched to a single member, the full amount is credited to that member.
- **Family payments:** If a payment is matched to a family, the full amount is credited to the family. The family payment is then allocated to individual members proportionally based on their individual fees (within the family cap).
- **Split payments:** If a member/family makes multiple payments, all payments are summed.
- **Overpayments:** If a member/family pays more than owed, the excess is recorded as a credit (overpayment). The member owed amount is 0, and the overpayment is noted but does not create a negative owed amount.

### 4.3. Family Payment Allocation

When a family payment is received, allocate it to individual family members proportionally based on their individual fees:

1. Compute each member individual fee.
2. Compute the family total (sum of individual fees, capped at 260).
3. Each member effective obligation = (member_fee / sum_of_individual_fees) * family_obligation_capped.
4. Each member allocated payment = (member_fee / sum_of_individual_fees) * family_payment_received.
5. Each member remaining owed = effective_obligation - allocated_payment.
6. If a member remaining owed is <= 0, they have paid in full (any excess is an overpayment).

**Assumption:** This proportional allocation is used for family payments. The brief does not specify the allocation method, so this is an assumption that should be confirmed with the client.

---

## 5. Reminder System

### 5.1. First Reminder

- A first reminder letter is generated for any member who has not fully paid their owed amount.
- The reminder is a friendly text file in the output directory.
- The reminder includes the member name, the amount still owed, and a polite request to pay.

### 5.2. Second Reminder

- If a member still has not paid **30 days after the first reminder was sent**, a second reminder is generated.
- The second reminder adds a **fee of 10 CHF** to the member outstanding balance.
- The second reminder letter references the first reminder and states the additional fee.

**Assumption:** The first reminder date is assumed to be a fixed date (e.g., the program execution date or a specified date). The developer should confirm this with the client. For simplicity, assume the first reminder is sent on 2026-02-01 (or the date the program is run). The second reminder is sent 30 days later if the member still has not paid.

**Assumption:** Since the program is run once and produces all outputs, the reminder system is simulated. The program determines which members would receive a first reminder and which would receive a second reminder based on the payment dates relative to the reminder date.

---

## 6. Output: owed.csv

### 6.1. Format

- File name: owed.csv
- Columns: member_id, amount
- One row per member who still owes money (amount > 0)
- Members with amount = 0 or honorary members are not included.
- Amounts should be in CHF, with two decimal places.

### 6.2. Content Rules

- Only members with a positive outstanding balance are included.
- Honorary members are excluded (their fee is 0).
- Members who have overpaid are not included (their owed amount is 0).
- For family members: if the family still owes money, each family member individual outstanding balance is reported separately.

---

## 7. Output: Reminder Letters

- One text file per member who has not fully paid.
- File name: <member_id>_reminder.txt or similar.
- Content: Friendly reminder message with the amount owed.
- Second reminders include the 10 CHF fee.

---

## 8. Output: Yearly Summary

- A summary file (e.g., summary.txt) containing:
  - Total income per category (adult, child, student, pensioner)
  - Total amount still open (outstanding)
  - List of unmatched payments (payments that could not be matched to any member/family)

---

## 9. Data Safety

- The program must ensure data is never lost, even if something goes wrong halfway through.
- **Assumption:** Use atomic writes: write to a temporary file first, then rename to the final output file. This ensures that if the program crashes, the output directory is not left in a corrupted state.

---
