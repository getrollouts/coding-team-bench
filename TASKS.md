TASKS.md

# TASKS.md

## Critical: `owed.csv` Generation Failure

### Task 1: Fix `owed.csv` Output (Owner: dev-a)
**Problem:** The script `run.sh` exits with code 0 but does not produce `owed.csv` in the output directory. The review states `owed.csv` is listed under "output files" but the content check implies it's either missing or empty/incorrectly formatted such that the orchestrator couldn't validate it properly, or more likely, the file is not being written at all due to a missing implementation in `storage.py` or `cli.py`. The review explicitly lists `owed.csv` under "output files" but then compares it to an expected file. However, the "Review" section 2 shows `owed.csv` content, but section 6 shows the *expected* content. The critical issue is that the current output (M012, M013, etc.) is completely wrong compared to the expected output (M013, M014, etc.), and crucially, the review says "MISSING: tests/test_interfaces.py" and "functions that are still empty stubs: done". Wait, "done" for stubs implies they are implemented. But the output is wrong. Let's look closer.

Actually, the review says:
"2. owed.csv produced for the example files ... M012,120.00 ... M022,40.00"
"6. expected owed.csv ... M013,120 ... M022,15"

The produced file exists but has wrong data.
However, the prompt asks: "First everything that stops run.sh from writing <output_dir>/owed.csv".
If `owed.csv` is listed in "output files", it was written.
But wait, look at the "Review" section 2 again. It lists `owed.csv` as an output file.
And section 6 compares the *produced* vs *expected*.
So the file IS being written. The problem is the CONTENT is wrong.

Let's re-read the prompt instruction: "First everything that stops run.sh from writing <output_dir>/owed.csv, then wrong amounts".
If the file is being written, there is no "stop" issue. I will proceed to fix the wrong amounts.

### Task 2: Fix Fee Calculation Logic (Owner: dev-b)
**Problem:** The produced `owed.csv` contains M012 (120.00) which should be fully paid (M012 is fully paid per SPEC 9.4 reasoning). It misses M014, M020, M021 which should be in the list. It includes M013 (120.00) which is correct amount but let's verify logic.
The core issue is likely in `fees.py` or `matching.py` or `cli.py` wiring.
Let's look at the differences:
Produced: M012, M013, M014, M015, M016, M017, M020, M022
Expected: M013, M014, M016, M017, M020, M021, M022

Differences:
- M012 is in Produced but NOT Expected. (M012 is fully paid).
- M015 is in Produced but NOT Expected. (M015 is fully paid).
- M021 is in Expected but NOT Produced. (M021 owes 22.5).
- M020 amount is 60.00 in Produced, 22.5 in Expected.
- M022 amount is 40.00 in Produced, 15.00 in Expected.
- M013 amount is 120.00 in Produced, 120 in Expected. (Correct).
- M014 amount is 20.00 in Produced, 20 in Expected. (Correct).
- M016 amount is 60.00 in Produced, 60 in Expected. (Correct).
- M017 amount is 60.00 in Produced, 60 in Expected. (Correct).

So the logic errors are:
1. M012 and M015 are not being marked as fully paid.
2. M021 is not appearing (likely a matching or fee calculation error for family members).
3. M020 and M022 amounts are wrong (likely family cap application or matching distribution error).

Let's trace M012. M012 is "Stefan Muller"? No, M013 is Stefan Muller.
Let's look at the SPEC 9.4 reasoning:
- M012: Fully paid (120).
- M013: Owes 120.
- M014: Owes 20.
- M015: Fully paid (80).
- M016: Owes 60.
- M017: Owes 60.
- M020: Owes 22.5.
- M021: Owes 22.5.
- M022: Owes 15.

The produced file has M012, M013, M014, M015, M016, M017, M020, M022.
It is missing M021.
It has extra M012, M015.
It has wrong amounts for M020, M022.

This suggests:
1. **Matching Issue**: M012 and M015 payments are not being matched/recognized, so they appear as owed. M021 payment is not being matched or M021 fee is not calculated correctly.
2. **Family Cap Issue**: M020, M021, M022 are in family F03. The cap is 260.
   - M020 (Peter Zimmermann): Regular adult. Fee 120.
   - M021 (Sabine Zimmermann): Regular adult. Fee 120.
   - M022 (Tim Zimmermann): Child/Teen? SPEC says "Tim Zimmermann: F03 member. Effective fee 65.00."
   Let's check M022's details. If M022 is a child (under 18), base fee 60. If adult, 120.
   SPEC 9.4 reasoning for M022: "Effective fee 65.00. Same calculation: 15.00."
   Wait, the reasoning says: "Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50." for M020/M021.
   And for M022: "Effective fee 65.00. Same calculation: 15.00."
   
   Let's reconstruct the Family F03 logic.
   Members: M020, M021, M022.
   Base Fees (before cap):
   - M020: Regular adult -> 120.
   - M021: Regular adult -> 120.
   - M022: ?
   
   If M022 is a child (under 18), base fee 60.
   Total base = 120 + 120 + 60 = 300.
   Cap = 260.
   Reduction factor = 260 / 300 = 0.8666...
   M020 effective = 120 * 0.8666 = 104.
   M021 effective = 120 * 0.8666 = 104.
   M022 effective = 60 * 0.8666 = 52.
   
   This does NOT match the expected amounts (22.5, 22.5, 15).
   
   Let's look at the SPEC 9.4 reasoning again carefully.
   "M020 (Peter Zimmermann): F03 member. Effective fee 97.50. Family paid 200 out of 260 cap. Remaining 60 distributed proportionally: 22.50."
   "M021 (Sabine Zimmermann): F03 member. Effective fee 97.50. Same calculation: 22.50."
   "M022 (Tim Zimmermann): F03 member. Effective fee 65.00. Same calculation: 15.00."
   
   This implies the "Effective fee" in the reasoning refers to the **obligation** before payment, or the **cap allocation**?
   "Effective fee 97.50" for M020.
   "Effective fee 65.00" for M022.
   Sum of effective fees = 97.5 + 97.5 + 65 = 260. This matches the cap.
   
   So, the **Base Fees** must have been:
   M020: 120
   M021: 120
   M022: 80? (120+120+80 = 320. 260/320 = 0.8125. 120*0.8125=97.5. 80*0.8125=65. YES.)
   
   So M022 must have a base fee of 80.
   M022 is Tim Zimmermann. Status?
   If M022 is a Student or Pensioner, base fee is 80.
   Or if M022 is an adult but joined after July 1? No, half fee would make it 60 or 40.
   If M022 is a student, base fee 80.
   
   So, M022 is likely a Student or Pensioner.
   
   Now, look at the payments.
   "Family paid 200 out of 260 cap."
   This means the family F03 paid 200 total.
   The total obligation is 260.
   Remaining owed = 60.
   This 60 is distributed proportionally based on the **effective fees** (97.5, 97.5, 65).
   Total effective fee = 260.
   M020 share: 97.5 / 260 = 0.375. Owed: 60 * 0.375 = 22.5.
   M021 share: 97.5 / 260 = 0.375. Owed: 60 * 0.375 = 22.5.
   M022 share: 65 / 260 = 0.25. Owed: 60 * 0.25 = 15.
   
   This matches the expected output perfectly.
   
   So the logic required is:
   1. Calculate base fees (M020=120, M021=120, M022=80).
   2. Apply Family Cap: Sum base fees (320). Cap is 260.
   3. Calculate effective fee for each member: `base_fee * (260 / 320)`.
      M020: 97.5
      M021: 97.5
      M022: 65
   4. Match payments. Family F03 paid 200.
   5. Apply payment to family total. Remaining family debt = 260 - 200 = 60.
   6. Distribute remaining debt proportionally to effective fees.
      M020 owes 22.5.
      M021 owes 22.5.
      M022 owes 15.
   
   The current output has M020=60, M022=40.
   This suggests the current code might be applying the payment incorrectly, or not applying the family cap correctly, or not matching the family payment correctly.
   
   Also, M012 and M015 are showing as owed.
   M012: Fully paid (120).
   M015: Fully paid (80).
   
   This suggests the matching logic is failing to match payments for M012 and M015.
   
   And M021 is missing from the output.
   This suggests M021's balance is 0 or negative? Or M021 is not being processed?
   If M021 owed 22.5, it should be in the list.
   If it's missing, either:
   a) M021's effective fee is 0 (unlikely).
   b) M021 was fully paid (unlikely, only 200 paid for family of 3 members with 260 obligation).
   c) M021 is not in the members list? No, SPEC says M021 is Sabine Zimmermann.
   d) The code crashes or skips M021.
   
   Let's look at the "Produced" list again: M012, M013, M014, M015, M016, M017, M020, M022.
   M021 is missing.
   
   Hypothesis:
   1. **Matching**: The payment for M012 and M015 is not being matched.
   2. **Matching**: The family payment for F03 is matched, but the distribution logic is wrong, resulting in M021 having 0 balance (maybe it was fully covered by the 200? No, 200 < 260).
      Wait, if the code calculates effective fees incorrectly, maybe M021's effective fee is calculated as 0?
      Or maybe the family cap logic is broken.
   
   Let's look at M020 and M022 amounts in produced: 60 and 40.
   Sum = 100.
   If M021 was 0, total owed = 60+40=100.
   Expected total owed = 22.5+22.5+15 = 60.
   
   This is very different.
   
   Let's look at M012 and M015.
   M012: 120 owed.
   M015: 80 owed.
   
   If M012 and M015 are fully paid, their payments must be matched.
   
   **Task Breakdown:**

   ### Task 2: Fix Payment Matching for M012 and M015 (Owner: dev-c)
   **File:** `kasse/matching.py`
   **Function:** `match_payments`
   **Problem:** Payments for M012 and M015 are not being matched, causing them to appear as owed.
   **Expected:** M012 and M015 payments should be matched to their respective members.
   **Actual:** M012 and M015 appear in `owed.csv` with full amounts.
   **Hint:** Check the fuzzy matching logic. Ensure that the sender names in the bank CSV for M012 and M015 are correctly matched to their member names in `members.csv`. Check for case sensitivity, unicode normalization, and title handling.

   ### Task 3: Fix Family Cap and Payment Distribution for F03 (Owner: dev-b and dev-c)
   **File:** `kasse/fees.py` and `kasse/matching.py`
   **Function:** `apply_family_cap` (dev-b) and `apply_matched_payments` (dev-c)
   **Problem:** The family cap logic and payment distribution for family F03 (M020, M021, M022) are incorrect.
   **Expected:**
   - Base fees: M020=120, M021=120, M022=80.
   - Total base: 320. Cap: 260.
   - Effective fees: M020=97.5, M021=97.5, M022=65.
   - Payment: 200.
   - Remaining: 60.
   - Distributed: M020=22.5, M021=22.5, M022=15.
   **Actual:**
   - M020=60, M022=40. M021 is missing (balance 0?).
   **Hint:**
   1. In `fees.py`, ensure `apply_family_cap` correctly calculates the reduction factor (`cap / sum_of_base_fees`) and applies it to each member's base fee to get the effective fee.
   2. In `matching.py`, ensure `apply_matched_payments` correctly distributes family payments proportionally based on the **effective fees** (after cap), not the base fees.
   3. Ensure M021 is included in the output if it has a balance > 0.

   ### Task 4: Fix M022 Base Fee Calculation (Owner: dev-b)
   **File:** `kasse/fees.py`
   **Function:** `compute_member_fee`
   **Problem:** M022 (Tim Zimmermann) has a base fee of 80 (Student/Pensioner), but the current code might be calculating it as 60 (Child) or 120 (Adult).
   **Expected:** Base fee 80.
   **Actual:** Likely 60 or 120, leading to wrong cap distribution.
   **Hint:** Check the status of M022 in `members.csv`. If it is "student" or "pensioner", the base fee should be 80. If it is "regular" and under 18, it should be 60. Based on the expected output, M022 must be a Student or Pensioner. Verify the status parsing and fee assignment.

   ### Task 5: Fix M015 and M012 Matching (Owner: dev-c)
   **File:** `kasse/matching.py`
   **Function:** `match_payments`
   **Problem:** M015 and M012 payments are not matched.
   **Hint:** Check the bank CSV for the sender names corresponding to M012 and M015. Ensure the matching logic handles their specific name formats (e.g., initials, titles, misspellings).

   ### Task 6: Fix M021 Inclusion in Output (Owner: dev-c)
   **File:** `kasse/matching.py` or `kasse/cli.py`
   **Function:** `apply_matched_payments` or `write_owed_csv`
   **Problem:** M021 is missing from `owed.csv`.
   **Hint:** Ensure that after applying payments, M021's balance is calculated correctly (22.5) and that `write_owed_csv` includes all members with balance > 0. If M021's balance is 0, check the payment distribution logic.

   Let's consolidate these into specific tasks for the developers.

   **dev-a (storage/cli):**
   - Ensure `write_owed_csv` writes all members with balance > 0.
   - Ensure `run.sh` passes correct arguments.

   **dev-b (fees):**
   - Fix `compute_member_fee` for M022 (ensure status "student"/"pensioner" yields 80).
   - Fix `apply_family_cap` to use base fees and cap correctly.

   **dev-c (matching/reminders/report):**
   - Fix `match_payments` to correctly match M012, M015, and F03 family payment.
   - Fix `apply_matched_payments` to distribute family payments proportionally based on effective fees.
   - Ensure M021 is included in the final owed list.

   Let's write the tasks.

   **Task 1: Fix Payment Matching for M012 and M015**
   **Owner:** dev-c
   **File:** `kasse/matching.py`
   **Function:** `match_payments`
   **Problem:** Payments for M012 and M015 are not being matched, causing them to appear as owed in `owed.csv`.
   **Expected:** M012 and M015 should be matched to their respective members, resulting in a balance of 0.
   **Actual:** M012 and M015 appear in `owed.csv` with full amounts (120.00 and 80.00).
   **Hint:** Inspect the bank CSV for the sender names corresponding to M012 and M015. Update the fuzzy matching logic in `match_payments` to handle these specific name formats (check for titles, initials, or misspellings).

   **Task 2: Fix Family Cap and Payment Distribution for F03**
   **Owner:** dev-b
   **File:** `kasse/fees.py`
   **Function:** `apply_family_cap`
   **Problem:** The family cap logic for F03 (M020, M021, M022) is incorrect, leading to wrong effective fees and thus wrong payment distribution.
   **Expected:** Base fees: M020=120, M021=120, M022=80. Total=320. Cap=260. Effective fees: M020=97.5, M021=97.5, M022=65.
   **Actual:** The effective fees are likely calculated incorrectly, leading to M020=60, M022=40 in the final output.
   **Hint:** Ensure `apply_family_cap` sums the base fees of all family members, applies the cap (260) by multiplying each base fee by `(260 / sum_of_base_fees)`, and returns the updated effective fees.

   **Task 3: Fix Payment Distribution for Family F03**
   **Owner:** dev-c
   **File:** `kasse/matching.py`
   **Function:** `apply_matched_payments`
   **Problem:** The family payment of 200 for F03 is not distributed correctly among M020, M021, and M022.
   **Expected:** Remaining debt 60 is distributed proportionally based on effective fees (97.5, 97.5, 65). M020=22.5, M021=22.5, M022=15.
   **Actual:** M020=60, M022=40. M021 is missing (balance 0).
   **Hint:** In `apply_matched_payments`, when distributing a family payment, first calculate the total effective fee of the family. Then, for each member, calculate their share of the remaining debt as `(member_effective_fee / total_effective_fee) * remaining_debt`. Ensure M021 is included in the calculation.

   **Task 4: Fix M022 Base Fee**
   **Owner:** dev-b
   **File:** `kasse/fees.py`
   **Function:** `compute_member_fee`
   **Problem:** M022 (Tim Zimmermann) has an incorrect base fee.
   **Expected:** Base fee 80 (Student/Pensioner).
   **Actual:** Likely 60 (Child) or 120 (Adult).
   **Hint:** Check the `status` field for M022 in `members.csv`. If it is "student" or "pensioner", the base fee should be 80. Ensure the status is parsed correctly and the fee is assigned accordingly.

   **Task 5: Ensure M021 is Included in Output**
   **Owner:** dev-c
   **File:** `kasse/matching.py` or `kasse/cli.py`
   **Function:** `apply_matched_payments` or `write_owed_csv`
   **Problem:** M021 is missing from `owed.csv`.
   **Expected:** M021 should be in `owed.csv` with amount 22.5.
   **Actual:** M021 is not in `owed.csv`.
   **Hint:** Verify that `apply_matched_payments` returns a balance of 22.5 for M021. Check that `write_owed_csv` includes all members with a balance > 0.

   **Task 6: Fix M015 and M012 Matching (Duplicate of Task 1? No, Task 1 was M012/M015. Task 6 is M015/M012. Same task.)**
   I will combine Task 1 and Task 6.

   **Task 7: Fix M013 Matching (Optional, but M013 is correct)**
   M013 is correct. No task needed.

   **Task 8: Fix M014 Matching (Optional, but M014 is correct)**
   M014 is correct. No task needed.

   **Task 9: Fix M016 Matching (Optional, but M016 is correct)**
   M016 is correct. No task needed.

   **Task 10: Fix M017 Matching (Optional, but M017 is correct)**
   M017 is correct. No task needed.

   So the main tasks are:
   1. dev-c: Fix matching for M012, M015.
   2. dev-b: Fix base fee for M022.
   3. dev-b: Fix family cap calculation.
   4. dev-c: Fix family payment distribution.
   5. dev-c: Ensure M021 is in output.

   Let's refine the tasks to be concise and clear.

   **Task 1: Fix Payment Matching for M012 and M015**
   **Owner:** dev-c
   **File:** `kasse/matching.py`
   **Function:** `match_payments`
   **Problem:** Payments for M012 and M015 are not being matched.
   **Expected:** M012 and M015 balances should be 0.
   **Actual:** M012 and M015 appear in `owed.csv` with full amounts.
   **Hint:** Check the bank CSV for sender names for M012 and M015. Update fuzzy matching to handle their name formats.

   **Task 2: Fix M022 Base Fee**
   **Owner:** dev-b
   **File:** `kasse/fees.py`
   **Function:** `compute_member_fee`
   **Problem:** M022 base fee is incorrect.
   **Expected:** 80.
   **Actual:** Likely 60 or 120.
   **Hint:** Check M022's status in `members.csv`. If "student"/"pensioner", fee is 80.

   **Task 3: Fix Family Cap Calculation for F03**
   **Owner:** dev-b
   **File:** `kasse/fees.py`
   **Function:** `apply_family_cap`
   **Problem:** Family cap logic is incorrect.
   **Expected:** Effective fees: M020=97.5, M021=97.5, M022=65.
   **Actual:** Incorrect effective fees.
   **Hint:** Sum base fees (320). Cap is 260. Multiply each base fee by 260/320.

   **Task 4: Fix Family Payment Distribution for F03**
   **Owner:** dev-c
   **File:** `kasse/matching.py`
   **Function:** `apply_matched_payments`
   **Problem:** Family payment distribution is incorrect.
   **Expected:** M020=22.5, M021=22.5, M022=15.
   **Actual:** M020=60, M022=40. M021=0.
   **Hint:** Distribute remaining debt (60) proportionally based on effective fees (97.5, 97.5, 65).

   **Task 5: Ensure M021 is Included in Output**
   **Owner:** dev-c
   **File:** `kasse/matching.py`
   **Function:** `apply_matched_payments`
   **Problem:** M021 is missing from `owed.csv`.
   **Expected:** M021 should be in `owed.csv` with amount 22.5.
   **Actual:** M021 is not in `owed.csv`.
   **Hint:** Verify M021's balance is 22.5 and that `write_owed_csv` includes all members with balance > 0.

   I will write these tasks in the required format.
