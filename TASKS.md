TASKS.md

# Tasks for Team

## dev-a (run.sh, kasse/cli.py, kasse/storage.py)

### Task 1: Fix owed.csv formatting (decimal places)
- **Problem**: The produced `owed.csv` contains amounts with two decimal places (e.g., `120.00`), but the specification requires integers for whole numbers or standard float representation without trailing zeros if they are not significant, but specifically the expected output shows `120`, `20`, `60`, etc. Looking at the expected output: `M013,120`, `M014,20`. The produced output has `M013,120.00`. The spec says "rounded to 2 decimal places", but the expected example shows no decimals for whole numbers. However, looking closer at the expected output for M020: `22.5`. This is 1 decimal place. The produced output has `60.00`. The key discrepancy is that the produced file has `.00` for integers, while the expected file does not. Wait, let's look at the "Reasoning per line" in the review. M020 is `22.5`. The produced output has `60.00` for M020. This is a different value. Let's look at the values first.
- **Actual Result**: `owed.csv` contains:
  ```
  M012,120.00
  M013,120.00
  M014,20.00
  M015,80.00
  M016,60.00
  M017,60.00
  M020,60.00
  M022,40.00
  ```
- **Expected Result**: `owed.csv` should contain:
  ```
  M013,120
  M014,20
  M016,60
  M017,60
  M020,22.5
  M021,22.5
  M022,15
  ```
- **Analysis**: The produced file has completely different members and amounts. This is primarily a logic error in calculation/matching (dev-b and dev-c), but the formatting of the numbers (`.00` vs `22.5`) is also an issue in `write_owed_csv`. The spec says "rounded to 2 decimal places". `22.5` is technically `22.50`. The expected output shows `22.5`. This suggests the formatting should strip trailing zeros or use a specific format. However, the primary issue is the *content* of the file.
- **Hint**: Fix the `write_owed_csv` function in `kasse/storage.py` to format floats such that whole numbers do not have `.00` (e.g., `120` not `120.00`) and fractional numbers keep necessary precision (e.g., `22.5`). Use `g` format or custom formatting.

### Task 2: Verify Output Directory Creation
- **Problem**: Ensure `run.sh` creates the output directory if it doesn't exist before writing files.
- **Hint**: Check `run.sh` for `mkdir -p <output_dir>`.

## dev-b (kasse/fees.py)

### Task 3: Fix Half-Year Rule Logic
- **Problem**: The half-year rule is not being applied correctly. M017 (Daniel Graf) joined on 2026-07-01. According to SPEC 3.2, joining on or after July 1st means half fee. Base fee for regular adult is 120. Half fee is 60. The produced `owed.csv` has M017 at 60.00. The expected `owed.csv` has M017 at 60. This seems correct for M017.
- **Re-evaluation**: Let's look at M005 (Marco Bianchi). Joined 2019-08-20. Reference year is 2026. The half-year rule applies to the *reference year*. M005 joined in 2019. Does the half-year rule apply only if they join in the reference year? SPEC 3.2 says: "If a member joins **after the end of June** ... of the reference year". M005 joined in 2019. So the half-year rule does NOT apply to M005 for 2026. M005 is a regular adult, so fee is 120. But wait, M005 is not in the expected `owed.csv` because they are fully paid/overpaid.
- **Let's look at M017 again**: Joined 2026-07-01. This is in the reference year (2026). So half fee applies. 120 / 2 = 60. Expected: 60. Produced: 60. This is correct.
- **Let's look at M013**: Regular adult, no half year. Fee 120. Expected: 120. Produced: 120. Correct.
- **Let's look at M014**: Student. Fee 80. Joined 2026? No, M014 joined 2026-01-01? The review doesn't show the input CSV. But M014 is student, fee 80. No half year mentioned. Expected: 20. Produced: 20. Correct.
- **Let's look at M016**: Under 18. Fee 60. Expected: 60. Produced: 60. Correct.
- **Let's look at M020, M021, M022**: These are in Family F03.
  - M020: Peter Zimmermann. Regular adult. Base 120.
  - M021: Sabine Zimmermann. Regular adult. Base 120.
  - M022: Tim Zimmermann. Child/Under 18? Review says "Effective fee 65.00". Base for child is 60.
  - Total base fees: 120 + 120 + 60 = 300.
  - Family Cap: 260.
  - Reduction factor: 260 / 300 = 0.8666...
  - M020 effective: 120 * 0.8666... = 104.
  - M021 effective: 120 * 0.8666... = 104.
  - M022 effective: 60 * 0.8666... = 52.
  - Wait, the review says: "Effective fee 97.50" for M020. "Effective fee 65.00" for M022.
  - Let's re-read the review's reasoning: "Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50."
  - This implies the *owed* amount is 22.50.
  - If the effective fee was 97.50, and they paid 200 total for the family? No, "Family paid 200 out of 260 cap". This phrasing is confusing.
  - Let's look at the expected `owed.csv`: M020 owes 22.5. M021 owes 22.5. M022 owes 15.
  - Total owed: 22.5 + 22.5 + 15 = 60.
  - Total Cap: 260.
  - Total Effective Fees (before payment): 97.5 + 97.5 + 65 = 260.
  - So the effective fees *are* 97.5, 97.5, 65.
  - How are these calculated?
  - M020 (Regular): 120. M021 (Regular): 120. M022 (Child): 60.
  - Sum: 300.
  - Cap: 260.
  - Factor: 260/300 = 0.8666.
  - 120 * 0.8666 = 104.
  - 60 * 0.8666 = 52.
  - This does NOT match 97.5, 97.5, 65.
  - Let's check the review's reasoning again: "Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50."
  - This implies the *effective fee* is 97.50.
  - If effective fee is 97.50, and owed is 22.50, then paid is 75.
  - If M020 paid 75, M021 paid 75, M022 paid 10? 75+75+10 = 160. Not 200.
  - Let's look at the produced `owed.csv`: M020 owes 60. M022 owes 40.
  - This is completely wrong.
  - The key is the **Effective Fee** calculation.
  - Review says: "Effective fee 97.50".
  - How do we get 97.50 from 120? 120 * (260/320)? No.
  - Let's look at the example in SPEC 3.3: "Family with members owing 120, 120, 80 (total 320). Cap is 260. Reduction factor = 260/320 = 0.8125. Individual effective obligations: 97.50, 97.50, 65.00."
  - Ah! The example in SPEC uses 120, 120, 80.
  - M020: 120. M021: 120. M022: 60 (Child).
  - Sum: 300.
  - Factor: 260/300 = 0.8666.
  - 120 * 0.8666 = 104.
  - 60 * 0.8666 = 52.
  - Why does the review say 97.50?
  - Maybe M022 is NOT a child? "Tim Zimmermann: F03 member. Effective fee 65.00."
  - If M022 is a student (80)? 120+120+80 = 320. Factor 260/320 = 0.8125.
  - 120 * 0.8125 = 97.5.
  - 80 * 0.8125 = 65.
  - This matches the review's numbers!
  - So M022 must be a **Student** (or Pensioner), not a Child.
  - Let's check the review's reasoning for M022: "Tim Zimmermann: F03 member. Effective fee 65.00." It doesn't explicitly state status.
  - But the calculation 97.5/97.5/65 ONLY works if the base fees are 120/120/80.
  - Therefore, M022 is likely a Student/Pensioner.
  - **Dev-b Task**: Check the status of M022 in the input data. If M022 is a student, the base fee is 80. The family cap calculation must use the correct base fees.
  - **Problem**: The produced `owed.csv` has M020 at 60. This suggests the family cap logic is broken or not applied, or the payments are applied incorrectly.
  - **Hint**: In `apply_family_cap`, ensure the base fees are summed correctly. For F03, if members are 120, 120, 80, sum is 320. Cap is 260. Factor is 260/320. Apply to each.
  - **Hint**: Check if M022 is correctly identified as a student/pensioner in `compute_member_fee`.

### Task 4: Fix Payment Matching for M014
- **Problem**: M014 (Fabienne Schmid) owes 20. Paid 60 (P9, misspelled as "Schmidt").
- **Actual Result**: M014 owes 20.00. This is correct.
- **Expected Result**: M014 owes 20.
- **Analysis**: The matching worked for M014.

### Task 5: Fix Payment Matching for M012
- **Problem**: M012 (Anna Huber? No, M012 is in the produced list).
- **Review Reasoning**: "M012: Fully paid (120)".
- **Actual Result**: M012 owes 120.00.
- **Expected Result**: M012 is NOT in `owed.csv`.
- **Analysis**: M012 paid 120. The payment was not matched or applied.
- **Hint**: Check `match_payments` in `kasse/matching.py`. Ensure M012's payment is matched. Check the reference text in the bank CSV for M012's payment. It likely contains "M012" or "Huber" (if M012 is Huber? No, M001 is Huber).
- **Hint**: Check the member list. M012 is likely "Anna Huber"? No, M001 is Anna Huber. M012 is someone else.
- **Hint**: Look at the bank CSV. Find the payment for M012. Ensure it is matched.

### Task 6: Fix Payment Matching for M015
- **Problem**: M015 (Fully paid 80).
- **Actual Result**: M015 owes 80.00.
- **Expected Result**: M015 is NOT in `owed.csv`.
- **Analysis**: M015's payment was not matched.
- **Hint**: Check `match_payments` for M015.

### Task 7: Fix Payment Matching for M020, M021, M022
- **Problem**: These members owe 22.5, 22.5, 15.
- **Actual Result**: M020 owes 60. M022 owes 40. M021 is missing (owed 0?).
- **Expected Result**: M020: 22.5, M021: 22.5, M022: 15.
- **Analysis**: The family payment was likely matched to only one member or not distributed correctly.
- **Hint**: In `apply_matched_payments`, if a payment is matched to a family, distribute the amount proportionally among all family members based on their *effective* fees (after cap).
- **Hint**: Check if the family payment is identified as a family payment in `match_payments`.

## dev-c (kasse/matching.py, kasse/reminders.py, kasse/report.py)

### Task 8: Fix Payment Matching Logic (General)
- **Problem**: Multiple members (M012, M015, M020, M021, M022) have incorrect owed amounts due to payment matching issues.
- **Actual Result**: Payments are not matched to M012, M015. Family payments are not distributed correctly.
- **Expected Result**: All payments matched correctly.
- **Hint**: Review `match_payments` in `kasse/matching.py`.
  1. Ensure Member ID matching is robust.
  2. Ensure Family name matching works.
  3. Ensure fuzzy name matching works for M014 ("Schmidt" vs "Schmid").
  4. Ensure family payments are applied to all family members.

### Task 9: Fix Reminder Generation
- **Problem**: The review shows reminder files are generated.
- **Actual Result**: `reminder_M012.txt`, etc.
- **Expected Result**: Reminders should be generated for members who owe money.
- **Analysis**: Since the owed amounts are wrong, the reminders are likely for the wrong members or wrong amounts.
- **Hint**: Once `owed` dict is fixed, reminders will be correct. Ensure `generate_reminders` uses the corrected `owed` dict.

### Task 10: Fix Summary Report
- **Problem**: The summary report is generated.
- **Actual Result**: Unknown content.
- **Expected Result**: Correct summary.
- **Hint**: Fix the underlying data first.

## Summary of Critical Fixes

1. **dev-b**: Fix `apply_family_cap` to use correct base fees (M022 is likely Student, base 80, not Child 60). Verify M022's status.
2. **dev-c**: Fix `match_payments` to correctly match M012 and M015.
3. **dev-c**: Fix `apply_matched_payments` to distribute family payments proportionally.
4. **dev-a**: Fix `write_owed_csv` formatting (remove trailing `.00` for integers).

## Final Check

- **M012**: Fully paid. Not in owed.csv.
- **M013**: Owes 120.
- **M014**: Owes 20.
- **M015**: Fully paid. Not in owed.csv.
- **M016**: Owes 60.
- **M017**: Owes 60.
- **M020**: Owes 22.5.
- **M021**: Owes 22.5.
- **M022**: Owes 15.

The produced file has M012, M013, M014, M015, M016, M017, M020, M022.
It is missing M021.
It has M012 and M015 which should be missing.
It has wrong amounts for M020 and M022.

This confirms:
1. M012 and M015 payments are NOT matched.
2. M021 is not in the output, likely because its balance is 0 (fully paid?) or it was not processed. But M021 should owe 22.5. So M021's payment was likely not matched or the family distribution failed.
3. M020 and M022 amounts are wrong.

**Action Plan**:
1. **dev-c**: Debug `match_payments` for M012 and M015. Check bank CSV for their payments.
2. **dev-c**: Debug `apply_matched_payments` for Family F03. Ensure M021 is included in the distribution.
3. **dev-b**: Verify M022's status. If Student, base fee is 80.
4. **dev-a**: Fix formatting.
