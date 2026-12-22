TASKS.md

# TASKS.md

## Blocker: `run.sh` fails with `NotImplementedError`

**Owner:** dev-c
**File:** `kasse/reminders.py`
**Function:** `generate_reminders`
**Problem:** The function `generate_reminders` is currently an empty stub that raises `NotImplementedError`. This prevents `cli.py` from completing execution, so `owed.csv` is never written.
**Expected Result:** The function should return a list of `ReminderLetter` objects based on the `owed` dictionary and current date logic.
**Actual Result:** `NotImplementedError` is raised.
**Hint:** Implement the logic described in SPEC.md Section 5.
1. Iterate through `owed` dict.
2. For each member with `amount > 0`, create a `ReminderLetter`.
3. Check if `current_date` (default to `first_reminder_date + 31 days` if None) is > 30 days after `first_reminder_date`.
4. If yes, add 10 to `amount_owed` and set `letter_type` to "second".
5. If no, set `letter_type` to "first".
6. Generate polite text content for the letter.
7. Return the list of letters.

## Blocker: `generate_yearly_summary` is empty

**Owner:** dev-c
**File:** `kasse/report.py`
**Function:** `generate_yearly_summary`
**Problem:** The function is an empty stub. While it doesn't crash the main flow immediately (if `cli.py` doesn't call it before writing owed.csv, or if the error happens earlier), it is required for the full pipeline and likely called by `cli.py`.
**Expected Result:** Returns a `YearlySummary` object with correct aggregates.
**Actual Result:** Empty stub (likely raises error or returns None/empty if implemented as pass, but review says "empty stub").
**Hint:** Implement the logic described in SPEC.md Section 6.3 and DESIGN.md 3.5.
1. Calculate `total_expected` from `fees` (sum of `effective_fee`).
2. Calculate `total_received` from `matched_payments` (sum of `payment.amount`).
3. Calculate `total_outstanding` = `total_expected` - `total_received` (or sum of `owed` values).
4. Group payments by category for `income_by_category`.
5. Identify unmatched payments from `matched_payments` where `match_type == "unmatched"`.
6. Create `family_summaries` by grouping members by `family_id` and summing their fees/payments.

## Wrong Amounts: M013 (Stefan Muller)

**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments` / `apply_matched_payments`
**Problem:** M013 owes 120. This implies no payment was matched to M013. If the produced `owed.csv` differs from expected, check if M013's payment was incorrectly matched or if the matching logic failed to identify a non-payment. However, looking at the expected output, M013 is in the list. If the produced file is missing or has wrong amounts, verify that M013 has no matching payment in the bank CSV. If there IS a payment for M013 in the bank CSV that wasn't matched, `match_payments` is failing. If there is NO payment, the logic is correct.
**Expected Result:** M013 amount = 120.
**Actual Result:** Check `owed.csv`. If M013 is missing or amount != 120.
**Hint:** Verify the bank CSV content. If M013 has no payment, ensure `apply_matched_payments` doesn't accidentally assign a payment to him. If he has a payment that should be matched but isn't, fix the fuzzy matching or reference parsing in `match_payments`. Specifically, check if "M013" appears in any reference field.

## Wrong Amounts: M014 (Fabienne Schmid)

**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** M014 owes 20. Base fee 80 (student). Paid 60. The payment of 60 was made by "Schmidt" (misspelled "Schmid"). The matching logic must handle this fuzzy match.
**Expected Result:** M014 amount = 20.
**Actual Result:** If amount != 20, the payment of 60 was likely not matched to M014.
**Hint:** In `match_payments`, ensure the fuzzy matching logic handles "Schmidt" vs "Schmid". The similarity score should be high enough to select M014. Check if the reference field or sender field contains "Schmidt". If the match confidence is too low, lower the threshold or improve the normalization (e.g., Levenshtein distance).

## Wrong Amounts: M016 (Mia Weber)

**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** M016 owes 60. Base fee 60 (under 18). No payment matched.
**Expected Result:** M016 amount = 60.
**Actual Result:** If amount != 60, check if a payment was incorrectly matched or if a payment that should have been matched was missed.
**Hint:** Verify bank CSV for any payments referencing M016 or "Mia Weber". If none, the logic is correct. If there is a payment, ensure it is NOT matched to M016 if it belongs elsewhere, or IS matched if it belongs to her.

## Wrong Amounts: M017 (Daniel Graf)

**Owner:** dev-c
**File:** `kasse/fees.py`
**Function:** `compute_member_fee`
**Problem:** M017 owes 60. Joined 2026-07-01. Regular adult fee 120. Half-year rule applies (joined >= July 1), so fee is 60.
**Expected Result:** M017 amount = 60.
**Actual Result:** If amount != 60, the half-year calculation might be wrong.
**Hint:** In `compute_member_fee`, check the join date. If `joined >= date(reference_year, 7, 1)`, set `half_year = True` and `effective_fee = base_fee / 2`. Ensure the date comparison is correct (inclusive of July 1st).

## Wrong Amounts: M020, M021, M022 (Zimmermann Family F03)

**Owner:** dev-b
**File:** `kasse/fees.py`
**Function:** `apply_family_cap`
**Problem:** Family F03 has members M020, M021, M022.
- M020: Regular adult, fee 120.
- M021: Regular adult, fee 120.
- M022: Regular adult, fee 120.
Total individual fees = 360. Cap is 260.
Reduction factor = 260 / 360 = 0.7222...
- M020 effective: 120 * 0.7222... = 86.67? No, wait.
Let's re-read the SPEC example reasoning:
"M020 (Peter Zimmermann): F03 member. Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50."
Wait, the reasoning says "Family paid 200 out of 260 cap". This implies the *payment* was 200? No, "Effective fee 97.50".
Let's look at the base fees again.
M020, M021, M022 are all regular adults?
If they are all regular adults (120 each), total 360. Cap 260.
Proportional share:
M020: 120/360 * 260 = 86.67
M021: 120/360 * 260 = 86.67
M022: 120/360 * 260 = 86.67
This does NOT match the expected output (22.5, 22.5, 15).

Let's re-read the SPEC reasoning carefully:
"M020 ... Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50."
This reasoning seems to describe the *remaining owed* after a payment of 200 was made.
If the family cap is 260, and they paid 200, they owe 60 total.
The individual effective fees *before* payment must be calculated to distribute the remaining 60.
If M020 owes 22.5, M021 owes 22.5, M022 owes 15.
Total owed = 60.
This implies the individual effective fees (obligations) were:
M020: 97.50
M021: 97.50
M022: 65.00
Sum = 260.
So the base fees before cap must have been proportional to 97.5, 97.5, 65.
Ratio: 3 : 3 : 2.
Total parts = 8.
If M022 (2 parts) has base fee 65, then 1 part = 32.5.
M020 (3 parts) = 97.5.
M021 (3 parts) = 97.5.
What base fees result in this?
Maybe M020 and M021 are Regular (120) and M022 is Student (80)?
120 : 120 : 80 = 3 : 3 : 2.
Yes!
So M020 and M021 are Regular Adults (120). M022 is a Student (80).
Total base = 320.
Cap 260.
Factor = 260 / 320 = 0.8125.
M020: 120 * 0.8125 = 97.50.
M021: 120 * 0.8125 = 97.50.
M022: 80 * 0.8125 = 65.00.
Family Paid 200.
Remaining to be paid: 260 - 200 = 60.
Distribute 60 proportionally to the effective fees (97.5, 97.5, 65).
M020 share: 97.5 / 260 * 60 = 22.5.
M021 share: 97.5 / 260 * 60 = 22.5.
M022 share: 65 / 260 * 60 = 15.0.
This matches the expected output.

**Problem:** The `apply_family_cap` function must correctly calculate the proportional reduction. If the produced `owed.csv` has wrong amounts for M020-M022, the cap application or the base fee calculation (specifically M022's status) is wrong.
**Expected Result:** M020=22.5, M021=22.5, M022=15.
**Actual Result:** Check `owed.csv`.
**Hint for dev-b:** Ensure `apply_family_cap` correctly sums the *effective* fees (after half-year but before cap? No, SPEC says "Sum individual effective fees" then cap. Wait. DESIGN says "Sum individual effective fees" in `apply_family_cap`. But SPEC 3.3 says "Calculate each family member's individual fee (applying age, status, and half-year rules)" then "Sum all individual fees".
So `compute_member_fee` must return the fee *after* half-year but *before* cap?
DESIGN 3.2: `compute_member_fee` returns `effective_fee`.
DESIGN 3.2: `apply_family_cap` takes `List[MemberFee]`.
If `compute_member_fee` already applied half-year, then `apply_family_cap` sums those.
In the example:
M020: 120 (no half year)
M021: 120 (no half year)
M022: 80 (student, no half year mentioned for M022 in reasoning, but if M022 joined after July, it would be 40. The reasoning says "Effective fee 65.00" which is 80 * 0.8125. So M022 did NOT get half-year. M022 must have joined before July 1 or is not subject to half-year? Or maybe M022 is a student and joined before July?
Check M022's join date in `members.csv`. If M022 joined after July 1, `compute_member_fee` should return 40. Then total base = 120+120+40=280. Cap 260. Factor 260/280.
M022 effective = 40 * (260/280) = 37.14.
This does NOT match 65.
So M022 must NOT have half-year applied.
Ensure `compute_member_fee` correctly checks the join date for M022. If M022 joined before July 1, fee is 80. If after, 40.
Also ensure `apply_family_cap` uses the fees returned by `compute_member_fee` (which include half-year) to calculate the cap reduction.

## Wrong Amounts: M020/M021/M022 Payment Matching

**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments` / `apply_matched_payments`
**Problem:** The family F03 paid 200. This payment must be matched to the family.
**Expected Result:** 200 is deducted from the family total.
**Actual Result:** If amounts are wrong, the 200 might not have been matched to F03.
**Hint:** Check the bank CSV for a payment of 200. Check the reference/sender. It likely says "Familie Zimmermann" or similar. Ensure `match_payments` identifies this as a family match for F03. Then `apply_matched_payments` must distribute the 200 payment across M020, M021, M022 proportionally to their effective fees (97.5, 97.5, 65).
