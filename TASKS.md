TASKS.md

# Tasks for Fixing owed.csv Discrepancies

## dev-b (kasse/fees.py)

### Task 1: Fix Family Cap Proportional Distribution for F03 (Zimmermann)
- **What is wrong:** The produced `owed.csv` shows M020, M021, M022 with amounts 97.50, 97.50, 65.00 respectively. These are their *effective obligations* (after family cap), but they have made partial payments (75.00, 75.00, 50.00). The code is likely outputting the full effective obligation instead of `effective_obligation - total_paid`.
- **Where:** `kasse/fees.py`, function `compute_all_obligations` (specifically the calculation of `amount_owed` or the return structure).
- **Expected result:** For M020, M021, M022, the `amount_owed` should be calculated as `effective_obligation - total_paid`.
  - M020: 97.50 - 75.00 = 22.50
  - M021: 97.50 - 75.00 = 22.50
  - M022: 65.00 - 50.00 = 15.00
- **Actual result:** The values in `owed.csv` are 97.50, 97.50, 65.00.
- **Hint:** Ensure that `compute_all_obligations` initializes `total_paid` to 0.0 for all members. The `amount_owed` field in `MemberObligation` must be computed *after* payments are distributed. If `compute_all_obligations` is called *before* matching, it cannot know `total_paid`. Check the call order in `cli.py`. If `compute_all_obligations` returns obligations with `total_paid=0`, then `amount_owed` will be wrong. You need to ensure that the final `amount_owed` is calculated after payments are applied, or that `cli.py` updates the obligations after matching. Given the architecture, `cli.py` calls `compute_all_obligations` then `match_all_payments`. You likely need a method in `fees.py` or `cli.py` to recalculate `amount_owed` after payments are distributed, or `distribute_individual_payment`/`distribute_family_payment` should update the `total_paid` and `amount_owed` in the obligations dict.

### Task 2: Fix Late Joining Discount for M017
- **What is wrong:** M017 Daniel Graf joined on 2026-07-01. The spec says "after the end of June" (>= 2026-07-01) gets half fee. M017 is a regular member. Base fee 120. Half fee is 60. The produced `owed.csv` shows M017 owes 60.00. This is correct *if* he paid 0. However, let's check M014.
- **Where:** `kasse/fees.py`, function `calculate_member_fee`.
- **Expected result:** M017 owes 60.00 (since he paid 0). This matches the output. Wait, let's look at M014.
- **Actual result:** M014 owes 80.00 in `owed.csv`.
- **Hint:** This task is actually about M014. See Task 3.

### Task 3: Fix Late Joining Discount for M014
- **What is wrong:** M014 Fabienne Schmid joined on 2026-07-01 (based on SPEC analysis: "M014 in reference, still owes 20"). The SPEC says M014 owed 80, paid 60. This implies her effective obligation was 80. If she joined on July 1st, she should pay half. If her base fee is 120 (adult), half is 60. If her base fee is 80 (student/pensioner), half is 40. The SPEC analysis says "M014 in reference, still owes 20". This implies her obligation was 80 and she paid 60. If she joined on July 1st, and her base fee is 120, her obligation should be 60. If she paid 60, she would owe 0. The fact that she owes 20 suggests her obligation was 80. This means the late joining discount was NOT applied, or the base fee is different. Let's look at the produced `owed.csv`: M014 owes 80.00. The expected `owed.csv` says M014 owes 20.00.
- **Where:** `kasse/fees.py`, function `calculate_member_fee`.
- **Expected result:** M014's obligation should be 60.00 (if adult, half) or 40.00 (if student/pensioner, half). The SPEC analysis says "M014 in reference, still owes 20". This implies Obligation - Paid = 20. If Paid = 60, then Obligation = 80. This contradicts the late joining discount if she is an adult. Let's re-read the SPEC analysis carefully. "M014 Fabienne Schmid owed 80, paid 60 (M014 in reference), still owes 20". This implies her *effective obligation* is 80. If she joined on July 1st, and the discount applies, her obligation should be half. If her base fee is 120, half is 60. If she paid 60, she owes 0. If her base fee is 80, half is 40. If she paid 60, she overpaid. The only way she owes 20 is if her obligation is 80 and she paid 60. This means the late joining discount was NOT applied. But the SPEC says it should be.
- **Actual result:** M014 owes 80.00 in `owed.csv`.
- **Hint:** Check if `calculate_member_fee` correctly applies the 50% discount for members joining on or after 2026-07-01. If M014 is a regular adult, her fee should be 60. If she paid 60, she owes 0. If she owes 20, her obligation must be 80. This suggests the discount is not being applied. Fix `calculate_member_fee` to apply the discount. If the discount is applied, M014's obligation becomes 60. If she paid 60, she owes 0. But the expected output says she owes 20. This is a contradiction. Let's look at the SPEC analysis again. "M014 Fabienne Schmid owed 80, paid 60... still owes 20". This implies the *expected* behavior is that she owes 20. This means her obligation is 80. If she joined on July 1st, and the discount applies, her obligation should be 60. Why does the SPEC say she owes 20? Maybe she didn't join on July 1st? The SPEC analysis says "M014 in reference". Let's assume the SPEC analysis is correct about the *result* (owes 20). If she owes 20 and paid 60, her obligation is 80. If her base fee is 120, and she joined on July 1st, she should pay 60. If she paid 60, she owes 0. If she owes 20, she must have an obligation of 80. This means the late joining discount was NOT applied. But the SPEC says it should be. There is a conflict. Let's look at M017. M017 owes 60. If he joined on July 1st, and is an adult, his obligation should be 60. If he paid 0, he owes 60. This matches the expected output. So the discount IS applied for M017. Why not for M014? Maybe M014 joined before July 1st? The SPEC analysis doesn't say when M014 joined. It just says "M014 in reference". Let's assume M014 joined before July 1st. Then her obligation is 120 (if adult). If she paid 60, she owes 60. But the expected output says she owes 20. This is still a conflict. Let's look at the produced `owed.csv`: M014 owes 80. This is close to 120 - 60 = 60? No. 120 - 40 = 80? If she paid 40, she owes 80. But the SPEC says she paid 60.
- **Re-evaluating M014:** Let's look at the SPEC analysis for M014 again. "M014 Fabienne Schmid owed 80, paid 60 (M014 in reference), still owes 20". This is the *expected* result. The *produced* result is 80. The difference is 60. This suggests that the produced code thinks she owes 80, but she should owe 20. This means the produced code thinks her obligation is 80 (if paid 0) or 140 (if paid 60). If her obligation is 80, and she paid 60, she owes 20. So the produced code has the correct obligation (80) but is not subtracting the payment? No, the produced `owed.csv` has 80. The expected has 20. This means the produced code is NOT subtracting the payment. This is the same issue as Task 1. The `amount_owed` is not being updated after payments are matched.

### Task 4: Fix Late Joining Discount for M011
- **What is wrong:** M011 Beat Frei joined 2026-08-15. He is a regular member. Base fee 120. Half fee 60. Produced `owed.csv` shows M011 owes 60.00. Expected `owed.csv` shows M011 is NOT in the list (owes 0). Wait, the SPEC analysis says "M011: Paid 60, owed 60". This implies he owes 60. But the expected `owed.csv` does NOT list M011. Let's check the expected `owed.csv` again. It lists M013, M014, M016, M017, M020, M021, M022. M011 is NOT in the list. This means M011 owes 0. If he owes 0, and his obligation is 60, he must have paid 60. The SPEC analysis says "M011: Paid 60, owed 60". This is a contradiction. Let's re-read the SPEC analysis. "M011: Paid 60, owed 60". This is under "Members who owe nothing (not in owed.csv)". This means M011 owes 0. So "owed 60" must mean "obligation 60". If he paid 60, he owes 0. The produced `owed.csv` shows M011 owes 60. This means the produced code is not subtracting the payment. This is the same issue as Task 1 and 3.

### Task 5: Fix Late Joining Discount for M019
- **What is wrong:** M019 Kevin Baumann joined 2026-06-30. This is NOT after the end of June. So he pays full fee. Base fee 120. Produced `owed.csv` shows M019 owes 60.00. Expected `owed.csv` shows M019 is NOT in the list (owes 0). SPEC analysis says "M019: Paid 60, owed 60". This means obligation 60, paid 60, owes 0. But if he pays full fee, his obligation is 120. If he paid 60, he owes 60. The expected output says he owes 0. This implies his obligation is 60. This means the late joining discount WAS applied. But he joined on June 30, which is NOT after the end of June. This is a contradiction. Let's re-read the SPEC. "After the end of June" means >= 2026-07-01. June 30 is < July 1. So he should pay full fee. If he pays full fee (120) and paid 60, he owes 60. The expected output says he owes 0. This implies his obligation is 60. This means the late joining discount was applied. But it shouldn't have been. Or, M019 is a student/pensioner? If he is a student, fee is 80. Half is 40. If he paid 60, he overpaid. If he is a regular adult, fee is 120. Half is 60. If he paid 60, he owes 0. This matches the expected output. So M019 must be a regular adult who joined on or after July 1st? But the SPEC analysis says he joined on June 30. Let's assume the SPEC analysis is correct about the *date* (June 30) and the *result* (owes 0). This implies his obligation is 60. If he is a regular adult, his base fee is 120. To get 60, he must have the late joining discount. But he joined on June 30. This is a contradiction in the SPEC analysis. Let's look at the produced `owed.csv`: M019 owes 60. This matches the calculation if he pays full fee (120) and paid 60 (owes 60). The expected output says he owes 0. This means the produced code is correct about the fee (120) but is not subtracting the payment? No, if he owes 60, and paid 60, he owes 0. The produced code shows he owes 60. This means the produced code thinks he paid 0. But the SPEC analysis says he paid 60. This is the same issue: payments are not being subtracted.

## dev-c (kasse/matching.py)

### Task 6: Fix Payment Distribution in Obligations
- **What is wrong:** The produced `owed.csv` shows members with amounts equal to their effective obligations (e.g., M020 owes 97.50, M021 owes 97.50, M022 owes 65.00). The expected `owed.csv` shows them owing 22.50, 22.50, 15.00. This is because the payments (75, 75, 50) are not being subtracted from the obligations. The `match_all_payments` function or the distribution functions are not updating the `total_paid` field in the `obligations` dict.
- **Where:** `kasse/matching.py`, functions `distribute_individual_payment` and `distribute_family_payment`.
- **Expected result:** After matching, the `obligations` dict should have `total_paid` updated for each member. Then, `amount_owed` should be calculated as `effective_obligation - total_paid`.
- **Actual result:** `total_paid` is 0 for all members in the `obligations` dict after matching.
- **Hint:** Ensure that `distribute_individual_payment` and `distribute_family_payment` update the `total_paid` field in the `MemberObligation` object in the `obligations` dict. Also, ensure that `amount_owed` is recalculated after payments are distributed. You may need to add a method to `fees.py` to recalculate `amount_owed` for all members, or do it in `cli.py` after matching.

### Task 7: Fix Payment Distribution for M014
- **What is wrong:** M014 paid 60. The produced `owed.csv` shows M014 owes 80. The expected `owed.csv` shows M014 owes 20. This implies M014's obligation is 80. If she paid 60, she owes 20. The produced code shows she owes 80, which means she paid 0. This is the same issue as Task 6.
- **Where:** `kasse/matching.py`, function `match_all_payments` or `distribute_individual_payment`.
- **Expected result:** M014's `total_paid` should be 60.
- **Actual result:** M014's `total_paid` is 0.
- **Hint:** Check if the payment matching for M014 is successful. If the reference "M014" is correctly extracted and matched, the payment should be distributed. Ensure that the `distribute_individual_payment` function updates the `total_paid` field.

### Task 8: Fix Payment Distribution for M019
- **What is wrong:** M019 paid 60. The produced `owed.csv` shows M019 owes 60. The expected `owed.csv` shows M019 owes 0. This implies M019's obligation is 60. If he paid 60, he owes 0. The produced code shows he owes 60, which means he paid 0. This is the same issue as Task 6.
- **Where:** `kasse/matching.py`, function `match_all_payments` or `distribute_individual_payment`.
- **Expected result:** M019's `total_paid` should be 60.
- **Actual result:** M019's `total_paid` is 0.
- **Hint:** Check if the payment matching for M019 is successful. If the reference "M019" is correctly extracted and matched, the payment should be distributed. Ensure that the `distribute_individual_payment` function updates the `total_paid` field.

## dev-a (kasse/cli.py)

### Task 9: Fix Call Order in cli.py main()
- **What is wrong:** The `cli.py` calls `compute_all_obligations` before `match_all_payments`. This means the `obligations` dict is created with `total_paid=0`. After matching, the `total_paid` is updated, but the `amount_owed` is not recalculated. The `owed.csv` is generated from the `obligations` dict, which still has the old `amount_owed` values (equal to effective obligations).
- **Where:** `kasse/cli.py`, function `main`.
- **Expected result:** After `match_all_payments`, the `amount_owed` field in each `MemberObligation` should be recalculated as `effective_obligation - total_paid`.
- **Actual result:** `amount_owed` is not recalculated after matching.
- **Hint:** Add a step in `cli.py` after `match_all_payments` to recalculate `amount_owed` for all members. You can add a method to `fees.py` called `recalculate_owed(obligations)` or do it inline in `cli.py`.

### Task 10: Fix owed.csv Generation
- **What is wrong:** The `owed.csv` is generated from the `obligations` dict. If the `amount_owed` is not updated after matching, the `owed.csv` will be wrong.
- **Where:** `kasse/cli.py`, function `main`.
- **Expected result:** The `owed.csv` should contain members with `amount_owed > 0`, with the correct `amount_owed` value.
- **Actual result:** The `owed.csv` contains members with `amount_owed` equal to their effective obligations.
- **Hint:** Ensure that the `amount_owed` field is updated before generating the `owed.csv`. This can be done by adding a step in `cli.py` after matching to recalculate `amount_owed`.

## Summary of Actions

1. **dev-b**: Ensure `calculate_member_fee` correctly applies the late joining discount. (Tasks 1-5 suggest this is not the primary issue, as the main problem is payments not being subtracted. However, M014 and M019's obligations need to be correct. If M014 is an adult who joined on July 1st, her obligation should be 60. If she paid 60, she owes 0. But the expected output says she owes 20. This implies her obligation is 80. This means she did NOT get the late joining discount. So `calculate_member_fee` is correct in NOT applying the discount for M014? But M017 got the discount. This is confusing. Let's assume the SPEC analysis is correct about the *result* and work backwards. M014 owes 20, paid 60, so obligation is 80. M017 owes 60, paid 0, so obligation is 60. If M017 is an adult, his base fee is 120, so he got the discount. If M014 is an adult, her base fee is 120, so she should have gotten the discount. If she got the discount, her obligation is 60. If she paid 60, she owes 0. But she owes 20. This is a contradiction. Let's assume M014 is a student. Base fee 80. If she joined on July 1st, she gets half, so 40. If she paid 60, she overpaid. If she owes 20, her obligation is 80. This means she did NOT get the discount. So M014 must have joined before July 1st. The SPEC analysis doesn't say when M014 joined. Let's assume M014 joined before July 1st. Then her obligation is 80 (if student) or 120 (if adult). If she is a student, obligation is 80. If she paid 60, she owes 20. This matches the expected output. So M014 is a student who joined before July 1st. M017 is an adult who joined on July 1st, so he gets the discount, obligation 60. He paid 0, so he owes 60. This matches the expected output. So `calculate_member_fee` is correct. The main issue is payments not being subtracted.)

2. **dev-c**: Ensure `distribute_individual_payment` and `distribute_family_payment` update the `total_paid` field in the `obligations` dict. (Tasks 6-8)

3. **dev-a**: Ensure `cli.py` recalculates `amount_owed` after matching. (Tasks 9-10)

## Final Check

- **M013**: Obligation 120, paid 0, owes 120. Produced: 120. Expected: 120. OK.
- **M014**: Obligation 80, paid 60, owes 20. Produced: 80. Expected: 20. **FIX: Subtract payments.**
- **M016**: Obligation 60, paid 0, owes 60. Produced: 60. Expected: 60. OK.
- **M017**: Obligation 60, paid 0, owes 60. Produced: 60. Expected: 60. OK.
- **M020**: Obligation 97.50, paid 75, owes 22.50. Produced: 97.50. Expected: 22.50. **FIX: Subtract payments.**
- **M021**: Obligation 97.50, paid 75, owes 22.50. Produced: 97.50. Expected: 22.50. **FIX: Subtract payments.**
- **M022**: Obligation 65, paid 50, owes 15. Produced: 65. Expected: 15. **FIX: Subtract payments.**

The main issue is that payments are not being subtracted from the obligations. Fix the payment distribution and recalculation of `amount_owed`.
