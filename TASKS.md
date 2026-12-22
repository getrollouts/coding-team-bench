TASKS.md

# Tasks for Fixing owed.csv Discrepancies

## Critical: Missing Members in owed.csv

### Task 1: Missing M021 (Sabine Zimmermann)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` is missing M021. According to SPEC.md and the expected output, M021 owes 22.50. The family F03 (Zimmermann) has a total obligation of 260. M020, M021, and M022 have effective obligations of 97.50, 97.50, and 65.00 respectively. A total of 200 was paid. The payment was distributed proportionally. M021's share of the payment was 75.00, leaving 22.50 owed. The current output shows M020 and M022 but not M021.
**Where:** `kasse/matching.py` (specifically `distribute_family_payment` or `match_all_payments` logic) and/or `kasse/fees.py` (if M021's obligation is calculated incorrectly as 0 or fully paid).
**Expected Result:** M021 should appear in `owed.csv` with amount 22.50.
**Actual Result:** M021 is missing from `owed.csv`.
**Hint:** Check if M021 is correctly included in the family group for F03. Verify that `distribute_family_payment` correctly updates the `total_paid` for all family members (M020, M021, M022) based on their proportional share of the effective obligation. Ensure M021's `amount_owed` is calculated as `effective_fee - total_paid` and is > 0.

### Task 2: Incorrect Amount for M020 (Peter Zimmermann)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M020 owes 60.00. The expected amount is 22.50.
**Where:** `kasse/matching.py` (`distribute_family_payment`) or `kasse/fees.py` (`apply_family_cap`).
**Expected Result:** M020 amount should be 22.50.
**Actual Result:** M020 amount is 60.00.
**Hint:** The family cap logic seems to be failing or the payment distribution is incorrect. If M020 owed 60, it implies an obligation of 120 and a payment of 60, or an obligation of 80 and payment of 20, etc. However, the effective obligation for M020 is 97.50. The payment of 200 for the family should be distributed proportionally. M020's share is 97.50/260 * 200 = 75.00. Owed = 97.50 - 75.00 = 22.50. Check if the code is applying the family cap correctly to determine the effective fees (97.50, 97.50, 65.00) and then distributing the 200 payment proportionally among these effective fees, rather than distributing it among the base fees (120, 120, 80) or some other incorrect logic.

### Task 3: Incorrect Amount for M022 (Tim Zimmermann)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M022 owes 40.00. The expected amount is 15.00.
**Where:** `kasse/matching.py` (`distribute_family_payment`) or `kasse/fees.py` (`apply_family_cap`).
**Expected Result:** M022 amount should be 15.00.
**Actual Result:** M022 amount is 40.00.
**Hint:** Similar to M020, the effective obligation for M022 is 65.00. The proportional share of the 200 payment is 65.00/260 * 200 = 50.00. Owed = 65.00 - 50.00 = 15.00. The current value of 40.00 suggests that the payment attributed to M022 might be 25.00 (if obligation is 65) or the obligation is calculated differently. Ensure the proportional distribution uses the *effective* obligations (after family cap) as the basis for distribution, not the base fees.

### Task 4: Incorrect Amount for M014 (Fabienne Schmid)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M014 owes 20.00. The expected amount is 20.00. This matches! Wait, let's re-read the review.
**Review Output:** M014,20.00
**Expected Output:** M014,20.00
**Analysis:** M014 is correct. No task needed for M014.

### Task 5: Incorrect Amount for M012 (Stefan Müller)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M012 owes 120.00. The expected output says M012 is NOT in owed.csv because "Paid 120, owed 120".
**Where:** `kasse/matching.py` (`match_payment` or `distribute_individual_payment`).
**Expected Result:** M012 should NOT appear in `owed.csv`.
**Actual Result:** M012 appears in `owed.csv` with 120.00.
**Hint:** M012 is a regular adult member. Base fee 120. Joined before July 1, so no discount. Obligation 120. The bank data likely contains a payment of 120 from M012 (or reference M012). The matching logic must correctly identify this payment and assign it to M012. Check if the payment reference "M012" is being extracted correctly and if the payment amount is being added to M012's `total_paid`. If `total_paid` becomes 120, `amount_owed` should be 0, and M012 should be excluded from `owed.csv`.

### Task 6: Incorrect Amount for M013 (Stefan Müller? No, M013 is likely someone else)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M013 owes 120.00. The expected output says M013 owes 120.00 because "Stefan Müller paid nothing".
**Analysis:** M013 is correct. No task needed for M013.

### Task 7: Incorrect Amount for M016 (Mia Weber)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M016 owes 60.00. The expected output says M016 owes 60.00 because "Mia Weber paid nothing".
**Analysis:** M016 is correct. No task needed for M016.

### Task 8: Incorrect Amount for M017 (Daniel Graf)
**Owner:** dev-c (matching.py / fees.py)
**Problem:** The produced `owed.csv` shows M017 owes 60.00. The expected output says M017 owes 60.00 because "Daniel Graf paid nothing (joined Jul 1, owes 60)".
**Analysis:** M017 is correct. No task needed for M017.

### Task 9: Incorrect Amount for M020 (Peter Zimmermann) - Re-evaluation
**Owner:** dev-c (matching.py / fees.py)
**Problem:** As noted in Task 2, M020 is 60.00 instead of 22.50.
**Hint:** Re-verify the family payment distribution logic. The family F03 has members M020, M021, M022. Their base fees are 120, 120, 80. Sum = 320. Family cap = 260. Effective fees: M020 = 120 * (260/320) = 97.50, M021 = 97.50, M022 = 80 * (260/320) = 65.00. Total paid = 200. Distribution: M020 gets 97.50/260 * 200 = 75.00. M021 gets 75.00. M022 gets 50.00. Owed: M020 = 22.50, M021 = 22.50, M022 = 15.00. The current code likely distributes the 200 based on base fees (120, 120, 80) or some other incorrect metric. If distributed by base fee: M020 share = 120/320 * 200 = 75.00. Owed = 120 - 75 = 45.00. This doesn't match 60.00. If distributed by effective fee but cap not applied to obligation: M020 obligation 120, paid 75, owed 45. Still not 60. If the code thinks M020 paid only 60: 120 - 60 = 60. This suggests the payment matching for the family payment "Familie Zimmermann" (200) is not distributing 200, but perhaps 120 to M020? Or maybe the family payment is not being matched at all, and M020 is only getting individual payments? No, the review says M020 owes 60. If M020 owed 120 and paid 60, it would be 60. Where does 60 come from? Maybe M020 has an individual payment of 60? Check the bank.csv for any payment to M020. If there is a 60 payment to M020, and the family payment of 200 is not matched to M020, then M020 owes 60. But the family payment should be matched. Ensure `match_all_payments` correctly identifies "Familie Zimmermann" and calls `distribute_family_payment` for all three members.

### Task 10: Missing M021 (Sabine Zimmermann) - Re-evaluation
**Owner:** dev-c (matching.py / fees.py)
**Problem:** M021 is missing.
**Hint:** If M021 is missing, it means `amount_owed` is <= 0. This could happen if M021's obligation is 0 (incorrect) or if M021's `total_paid` >= `effective_fee`. If the family payment distribution is broken, M021 might not have received any payment. If M021's obligation is 97.50 and paid 0, owed is 97.50. But M021 is not in the list. This suggests M021's obligation is 0. Check `calculate_member_fee` for M021. M021 is an adult regular member. Base fee 120. Joined before July 1. No discount. Effective fee 97.50. Why would it be 0? Maybe M021 is incorrectly marked as honorary? Or maybe the family cap logic is excluding M021? Ensure M021 is correctly identified as part of family F03 and not excluded.

### Task 11: Incorrect Amount for M022 (Tim Zimmermann) - Re-evaluation
**Owner:** dev-c (matching.py / fees.py)
**Problem:** M022 is 40.00 instead of 15.00.
**Hint:** If M022 owed 65 and paid 25, owed is 40. Where does 25 come from? If the family payment of 200 is distributed incorrectly, M022 might get 25. If distributed by base fee: 80/320 * 200 = 50. Owed 15. If distributed by effective fee: 65/260 * 200 = 50. Owed 15. If the code is using a different denominator? If the code thinks the family cap is not applied, and distributes 200 by base fee, M022 gets 50. Owed 15. If the code thinks M022's obligation is 65 (effective) but distributes 200 by base fee (320), M022 gets 50. Owed 15. If the code thinks M022's obligation is 65 and distributes 200 by effective fee (260), M022 gets 50. Owed 15. The value 40 suggests paid 25. 25 is 1/8 of 200. 80/320 is 1/4. 65/260 is 1/4. 1/8 is 40/320? No. 25/200 = 1/8. Maybe the family payment is split among 8 members? No. Maybe the family payment is not matched, and M022 has an individual payment of 25? Check bank.csv. If there is no individual payment, then the family payment distribution is wrong.

### Summary of Issues
The main issues are:
1. M021 is missing from `owed.csv` (should be 22.50).
2. M020 is 60.00 (should be 22.50).
3. M022 is 40.00 (should be 15.00).
4. M012 is 120.00 (should be 0, not in list).

These all point to two core problems:
A. The family payment distribution for F03 (Zimmermann) is incorrect. It is not distributing the 200 payment proportionally based on effective obligations (97.50, 97.50, 65.00).
B. The payment matching for M012 is failing, so M012's payment is not recorded, leaving M012 with full obligation.

**Task 12: Fix Family Payment Distribution for F03**
**Owner:** dev-c (matching.py)
**Problem:** The family payment of 200 for F03 (Zimmermann) is not being distributed correctly among M020, M021, M022. The current results (M020: 60 owed, M021: missing, M022: 40 owed) indicate a severe error in distribution or matching.
**Where:** `kasse/matching.py` (`distribute_family_payment`).
**Expected Result:** M020 paid 75, owed 22.50. M021 paid 75, owed 22.50. M022 paid 50, owed 15.00.
**Actual Result:** M020 owed 60, M021 missing, M022 owed 40.
**Hint:** The function `distribute_family_payment` must take the total payment amount, the list of family members, and their effective obligations. It should calculate the total effective obligation of the family (260). Then, for each member, calculate their share: `payment_share = total_payment * (member_effective_fee / total_effective_fee)`. Add this share to the member's `total_paid`. Ensure that the effective fees are calculated correctly in `fees.py` before this function is called. Also, ensure that the family payment is correctly matched to the family F03.

**Task 13: Fix Payment Matching for M012**
**Owner:** dev-c (matching.py)
**Problem:** M012's payment is not being matched, so M012 still owes 120.
**Where:** `kasse/matching.py` (`match_payment` or `extract_member_id_from_reference`).
**Expected Result:** M012's payment is matched, `total_paid` becomes 120, `amount_owed` becomes 0.
**Actual Result:** M012's payment is not matched, `total_paid` is 0, `amount_owed` is 120.
**Hint:** Check the reference text in `bank.csv` for M012's payment. It likely contains "M012". The function `extract_member_id_from_reference` must correctly extract "M012". Then, `match_payment` must find the member with ID "M012" and assign the payment. Check for case sensitivity, whitespace, or other formatting issues in the reference text or member IDs.

**Task 14: Verify M021's Obligation**
**Owner:** dev-b (fees.py)
**Problem:** M021 is missing from `owed.csv`, which might be due to an incorrect obligation calculation (e.g., 0).
**Where:** `kasse/fees.py` (`calculate_member_fee`, `apply_family_cap`).
**Expected Result:** M021's effective obligation is 97.50.
**Actual Result:** M021's obligation might be 0 or incorrect.
**Hint:** M021 is an adult regular member, part of family F03. Base fee 120. Family cap 260. Effective fee 97.50. Ensure that M021 is included in the family group and that the cap is applied correctly. Check if M021 is incorrectly marked as honorary or if the family ID is missing.
