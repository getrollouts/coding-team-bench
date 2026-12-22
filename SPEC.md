# SPEC.md - Club Fee Calculator

## 1. Overview

This specification defines the behavior of a program that:
1. Reads a members list (members.csv) and bank payments (bank.csv).
2. Computes what each member owes for the current year.
3. Matches bank payments to members.
4. Produces owed.csv, reminder letters, a yearly summary, and a list of unmatched payments.

Run command: bash run.sh <members.csv> <bank.csv> <output_dir>

The program must write <output_dir>/owed.csv and optionally other files in <output_dir>.

## 2. Input File Formats

### 2.1 members.csv

CSV with header: member_id,name,birth_date,address,email,joined,family_id,status

- member_id: unique identifier (e.g., M001)
- name: full name
- birth_date: date in YYYY-MM-DD format
- address: postal address (may contain commas, so it is quoted)
- email: email address (may be empty)
- joined: date the member joined the club, in YYYY-MM-DD format
- family_id: family identifier (e.g., F01), empty string if not in a family
- status: one of regular, student, pensioner, honorary

### 2.2 bank.csv

CSV with header: date,amount,sender,reference

- date: payment date in YYYY-MM-DD format
- amount: payment amount as a decimal number
- sender: name of the person who made the payment
- reference: free-text reference field (may contain member numbers, family names, etc.)

## 3. Fee Calculation Rules

### 3.1 Reference Date

All age calculations use the current date (the date the program is run). The current year for fee purposes is the year of the current date.

Assumption: The program determines the current year from the system date at runtime.

### 3.2 Individual Fee by Category

| Category | Condition | Fee |
|----------|-----------|-----|
| Honorary | status == honorary | 0 |
| Student | status == student | 80 |
| Pensioner | status == pensioner | 80 |
| Child/Teenager | age < 18 and status == regular | 60 |
| Adult | age >= 18 and status == regular | 120 |

Age calculation: Age is computed as of the current date (the date the program runs). A person is under 18 if their 18th birthday has not yet occurred as of the current date.

### 3.3 Half-Fee Rule for Late Joiners

If a member joined after the end of June (i.e., on or after July 1) of the current year, they pay half their regular fee for that year.

- "After the end of June" means joined >= July 1 of the current year.
- A member who joined on June 30 pays the full fee.
- Half-fee members: fee = base_fee / 2

Assumption: The half-fee applies regardless of the member's category (student, pensioner, child, adult). If a student joined after June 30, they pay 40 (half of 80).

### 3.4 Family Cap

- Members with the same non-empty family_id belong to the same family.
- A family's total fee obligation is capped at 260.
- If the sum of individual fees for all family members exceeds 260, the family owes only 260.
- If the sum is 260 or less, the family owes the sum.

How to distribute family debt in owed.csv: When a family owes money (i.e., total paid < family cap), the remaining debt should be distributed among family members proportionally to their individual fees. Each member's amount in owed.csv is their share of the remaining family debt.

Assumption: For family members who have already paid their individual fee (or more), they are not listed in owed.csv for the family portion. Only members whose proportional share of the remaining debt is > 0 appear.

### 3.5 Summary of Fee Rules

1. Honorary members: fee = 0, always fully paid.
2. Students: fee = 80 (or 40 if joined after June 30).
3. Pensioners: fee = 80 (or 40 if joined after June 30).
4. Regular members under 18: fee = 60 (or 30 if joined after June 30).
5. Regular members 18+: fee = 120 (or 60 if joined after June 30).
6. Family total is capped at 260.

## 4. Payment Matching

### 4.1 Matching Strategy

Bank payments must be matched to members. The matching should handle:

1. Member ID in reference: If the reference contains a member ID (e.g., M005), match to that member.
2. Exact name match: If the sender name matches a member's name exactly, match to that member.
3. Partial name match: If the sender name is a partial match (e.g., S. Meier for Sandra Meier, Hr. Weber for Urs Weber, P. Steiner for Patrick Steiner, N. Lehmann for Nadine Lehmann), match to the member.
4. Family name in reference: If the reference contains a family name (e.g., Familie Huber, Familie Steiner, Familie Zimmermann), match to all members in that family.
5. Unmatched payments: Payments that cannot be matched to any member or family are listed as unmatched.

### 4.2 Matching Priority

1. First, check if the reference contains a member ID. If found, match to that member.
2. If no member ID, check if the reference contains a known family name (from family members' last names). If found, match to all family members.
3. If no family match, try to match the sender name to a member using fuzzy matching:
   - Normalize names: remove umlauts (ue, oe, ae), remove titles (Hr., Fr., etc.), remove spaces.
   - Check if the normalized sender name is contained in the normalized member name, or vice versa.
4. If still no match, mark as unmatched.

### 4.3 Payment Allocation

- If a payment is matched to a single member, the full amount is credited to that member.
- If a payment is matched to a family (e.g., "Familie Huber"), the full amount is credited to the family's total.
- If a member has overpaid, the overpayment is noted but the member's owed amount is 0 (no negative amounts in owed.csv).
- If a family has overpaid (total payments > 260), the excess is noted but the family's owed amount is 0.

Assumption: Overpayments are not refunded automatically; they are noted in the summary but do not create negative owed amounts. The program should track overpayments for reporting purposes.

## 5. Output: owed.csv

### 5.1 Format

CSV with header: member_id,amount

- member_id: the member's ID
- amount: the amount still owed (positive number, no negative values)

### 5.2 Rules

- Only include members who still owe money (amount > 0).
- Honorary members (fee = 0) are never included.
- Members who have paid in full or overpaid are not included.
- For family members, the amount reflects their share of the remaining family debt.

## 6. Reminder Letters

### 6.1 First Reminder

- Sent to all members who have not paid in full by the first reminder date.
- Friendly tone, stating the amount owed.
- Given a deadline (e.g., 30 days).

### 6.2 Second Reminder

- If a member has not paid within 30 days of the first reminder, a second reminder is sent.
- The second reminder includes an additional fee of 10.
- The member's total owed increases by 10.

Assumption: For the purpose of this specification, the program generates reminder letters for all members who owe money. The first reminder has no fee. The second reminder (generated if the member hasn't paid within 30 days of the first) adds a fee of 10. The program should track which reminders have been sent.

## 7. Yearly Summary

The program should produce a yearly summary including:

1. Income per category: Total payments received from each category (adult, child, student, pensioner, family).
2. Outstanding balance: Total amount still owed by all members.
3. Unmatched payments: List of payments that could not be matched to any member or family, with their amounts.

## 8. Data Safety

- The program should not lose data if something goes wrong halfway through.
- Assumption: The program writes output files atomically (write to a temp file, then rename).
- The program should validate input files and report errors clearly.

## 9. Special Cases and Edge Cases

### 9.1 Overpayments

- If a member pays more than their fee, the overpayment is noted but the member's owed amount is 0.
- Overpayments are tracked for the summary but do not create negative owed amounts.

### 9.2 Family Payments

- A family payment (e.g., "Familie Huber") is credited to the family's total.
- If one parent pays for the whole family, the full family obligation is reduced.
- Partial family payments (e.g., "Teilzahlung") are credited to the family's total.

### 9.3 Unmatched Payments

- Payments that cannot be matched to any member or family are listed as unmatched.
- Examples from the test data: "R. Kunz, Spende Grillfest" and "Sammelkonto Kuchenverkauf, Kuchenstand Dorffest" are not member payments.

### 9.4 Name Matching

- Names may be misspelled or abbreviated (e.g., "S. Meier" for "Sandra Meier", "Claudia Mueller" for "Claudia Muller", "Fabienne Schmidt" for "Fabienne Schmid").
- The program should use fuzzy matching to handle these cases.
- Assumption: The program normalizes names by removing umlauts and comparing substrings.

### 9.5 Multiple Payments

- A member may pay in multiple installments (e.g., Jonas Keller paid 40 + 40 = 80, but owed only 40).
- The program should sum all payments for each member/family.

### 9.6 Honorary Members

- Honorary members pay nothing (fee = 0).
- They should not appear in owed.csv.
- They should not receive reminder letters.

### 9.7 New Members

- Members who join during the year may have reduced fees (half fee if joined after June 30).
- Members who join after the current year's assessment date may not be included.

Assumption: All members in the input file are included in the current year's assessment, regardless of when they joined. The half-fee rule handles the timing.

## 10. Assumptions

1. Reference date: The program uses the current system date to determine the current year and calculate ages.
2. Half-fee cutoff: "After the end of June" means on or after July 1 of the current year.
3. Family cap distribution: When a family owes money, the remaining debt is distributed proportionally based on individual fees (after applying the cap).
4. Overpayments: Overpayments are not refunded automatically; they are noted in the summary.
5. Name matching: The program uses normalized name matching (remove umlauts, titles, and compare substrings).
6. Reminder timing: For the purpose of this specification, the program generates reminders for all members who owe money. The second reminder fee of 10 is added if a member hasn't paid within 30 days of the first reminder.
7. Currency: All amounts are in Swiss Francs (CHF), but the program does not need to handle currency symbols.
8. Precision: Amounts may be fractional (e.g., 22.5). The program should handle decimal amounts.
9. Unmatched payments: Payments with references like "Spende" (donation) or non-member senders are considered unmatched.

## 11. Expected owed.csv for the Example Files

The expected content of owed.csv for the provided example files:

member_id,amount
M013,120.0
M016,60.0
M017,60.0
M014,20.0
M020,22.5
M021,22.5
M022,15.0

### Line-by-line reasoning:

- M013 (Stefan Muller): Regular adult, fee 120. No payments received. Owes 120.00.
- M016 (Mia Weber): Regular child (age 17), fee 60. No payments received. Owes 60.00.
- M017 (Daniel Graf): Regular adult, joined 2026-07-01 (after June 30), half fee = 60. No payments received. Owes 60.00.
- M014 (Fabienne Schmid): Student, fee 80. Received 60 (from "Fabienne Schmidt", reference "M014 Beitrag"). Owes 20.00.
- M020 (Peter Zimmermann): Family F03, cap-adjusted fee 97.5. Family paid 200, proportional share 75. Owes 22.50.
- M021 (Sabine Zimmermann): Family F03, cap-adjusted fee 97.5. Family paid 200, proportional share 75. Owes 22.50.
- M022 (Tim Zimmermann): Family F03, cap-adjusted fee 65. Family paid 200, proportional share 50. Owes 15.00.

### Members NOT in owed.csv (and why):

- M001-M004 (Huber family): Family paid 260, cap is 260. Fully paid.
- M005 (Marco Bianchi): Fee 60, paid 120. Overpaid.
- M006 (Sandra Meier): Fee 80, paid 80. Fully paid.
- M007 (Jonas Keller): Fee 40, paid 80. Overpaid.
- M008 (Ruth Brunner): Honorary, fee 0.
- M009-M010 (Steiner family): Family paid 180, cap 180. Fully paid.
- M011 (Beat Frei): Fee 60, paid 60. Fully paid.
- M012 (Claudia Muller): Fee 120, paid 120. Fully paid.
- M015 (Urs Weber): Fee 80, paid 80. Fully paid.
- M018 (Elena Rossi): Fee 120, paid 150. Overpaid.
- M019 (Kevin Baumann): Fee 60, paid 60. Fully paid.
- M023 (Hans Fischer): Honorary, fee 0.
- M024 (Nadine Lehmann): Fee 60, paid 120. Overpaid.
