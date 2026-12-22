TASKS.md

# TASKS.md

## Owner: dev-c

### Task 1: Fix owed.csv content (Missing Members and Wrong Amounts)

**Problem:** The produced `owed.csv` is missing members M020, M021, and M022, and has incorrect amounts for M014, M016, M017, M022. The expected output requires specific calculations for the Zimmermann family (F03) and individual members based on the SPEC.md rules.

**Where:** `kasse/matching.py` (specifically `distribute_family_payment` and `distribute_individual_payment`) and/or `kasse/fees.py` (if the obligation calculation is wrong, but the review suggests the amounts are wrong, implying the matching/distribution logic is the primary suspect for the missing/wrong values). However, looking at the expected output:
- M020, M021, M022 are missing from `owed.csv` produced, but present in expected.
- M014 expected 20.00, produced 20.00 (Correct).
- M016 expected 60.00, produced 60.00 (Correct).
- M017 expected 60.00, produced 60.00 (Correct).
- M022 expected 15.00, produced 40.00 (Wrong).
- M020, M021 expected 22.50, produced 0 (Missing).

The fact that M020 and M021 are missing suggests their `amount_owed` is calculated as 0 or they are not being processed correctly. M022 has 40.00 instead of 15.00.

Let's analyze the Zimmermann family (F03) logic from SPEC.md:
- Base Fees: M020 (120), M021 (120), M022 (80 student). Sum = 320.
- Family Cap: 260.
- Effective Obligations:
  - M020: 120 * (260/320) = 97.50
  - M021: 120 * (260/320) = 97.50
  - M022: 80 * (260/320) = 65.00
- Total Paid: 200 (from bank.csv, likely two payments of 100 each, or similar, referenced to F03).
- Distribution of Paid Amount (Proportional to Effective Obligation):
  - M020 Share: 97.50 / 260 * 200 = 75.00
  - M021 Share: 97.50 / 260 * 200 = 75.00
  - M022 Share: 65.00 / 260 * 200 = 50.00
- Amount Owed:
  - M020: 97.50 - 75.00 = 22.50
  - M021: 97.50 - 75.00 = 22.50
  - M022: 65.00 - 50.00 = 15.00

The produced `owed.csv` has M022 at 40.00. This suggests that the payment distribution might be wrong, or the obligation calculation is wrong. If M022 owed 40.00, and paid 50.00 (if 65-40=25? No. If obligation was 90 and paid 50? No).
Let's look at M022's produced amount: 40.00.
If the system calculated M022's obligation as 80 (full student fee) and distributed the 200 payment equally among 3 members (66.67 each), then M022 would owe 80 - 66.67 = 13.33. Not 40.
If the system calculated M022's obligation as 65 (correct effective) but distributed the 200 payment based on *base* fees (120, 120, 80 -> sum 320), then:
M022 share of payment: 80/320 * 200 = 50.00.
Owed: 65 - 50 = 15.00. This matches the expected.
So why is the produced 40.00?
If the system failed to apply the family cap to the *payment distribution* but applied it to the obligation?
Or if the system didn't apply the family cap to the obligation at all?
If Obligation = 80. Paid = 40? (200/5 members? No).

Let's look at M020 and M021 being missing (0.00).
If the family payment was not matched to the family, but to individuals?
If the reference "Familie Zimmermann" was not recognized, the payments might be unmatched or matched incorrectly.
If unmatched, they don't reduce the owed amount.
If M020, M021, M022 all owe their full effective obligation:
M020: 97.50
M021: 97.50
M022: 65.00
None of these are 0 or 40.

Let's re-read the produced `owed.csv`:
M012: 120.00 (Expected: Not in owed.csv, paid 120, owed 120? No, SPEC says M012 paid 120, owed 120. Wait. SPEC says "M012: Paid 120, owed 120". This implies M012's obligation is 120 and they paid 120, so owed should be 0. But the SPEC "Detailed analysis" says "M012: Paid 120, owed 120". This is confusing. Let's look at the table in 8.3. M012 is NOT in the table. So M012 owes 0.
The produced `owed.csv` HAS M012 with 120.00. This is WRONG.
M013: 120.00 (Expected: 120.00). Correct.
M014: 20.00 (Expected: 20.00). Correct.
M016: 60.00 (Expected: 60.00). Correct.
M017: 60.00 (Expected: 60.00). Correct.
M020: Missing (Expected: 22.50). WRONG.
M021: Missing (Expected: 22.50). WRONG.
M022: 40.00 (Expected: 15.00). WRONG.

So the errors are:
1. M012 should not be in owed.csv (amount 0).
2. M020 should be 22.50.
3. M021 should be 22.50.
4. M022 should be 15.00.

This strongly suggests that the **Family Payment Matching** for F03 is failing or distributing incorrectly, AND M012's payment matching is failing (so M012 is not matched, thus owes full 120).

**Hint for dev-c:**
1. Check `match_payment` in `kasse/matching.py`. Ensure that "Familie Zimmermann" in the reference is correctly identified as a family payment and assigned to all members of F03. If it's not matched, the payments are unmatched, and M020/M021/M022 owe their full effective obligations (97.50, 97.50, 65.00). This doesn't match the 0 or 40.
2. Check `distribute_family_payment`. It must distribute the total family payment proportionally to the *effective* obligations (after cap).
   - For F03: Effective Obligations are 97.50, 97.50, 65.00. Sum 260.
   - Payment 200.
   - M020 gets 75.00. Owes 22.50.
   - M021 gets 75.00. Owes 22.50.
   - M022 gets 50.00. Owes 15.00.
3. Check M012. M012 paid 120. Reference likely "M012" or name. Ensure `match_payment` correctly identifies M012. If M012 is not matched, they owe 120. If matched, they owe 0. The produced output shows M012 owes 120, so M012 is likely NOT matched. Fix the matching logic for M012.
4. Check M022's produced value 40.00. If M022 was matched individually with a payment of 25.00? 65 - 25 = 40. Did a payment of 25 come in for M022? Or is the distribution logic completely broken?
   - If the family payment of 200 was distributed *equally* among 3 members: 66.67 each.
   - M022 owed: 65 - 66.67 = 0 (capped at 0).
   - This doesn't yield 40.
   - If the family payment was NOT applied to M022, but M022 had an individual payment of 25?
   - Let's assume the main issue is that the family payment for F03 is not being processed correctly in `distribute_family_payment` or `match_all_payments`.

**Specific Fix:**
- In `kasse/matching.py`, `match_all_payments`: Ensure that when a family reference is found, the payment is marked as a family payment and the `MatchedPayment` object reflects this.
- In `kasse/matching.py`, `distribute_family_payment`: Iterate through all members in the family. For each member, calculate their share of the payment based on `effective_obligation / total_family_effective_obligation * payment_amount`. Add this to `obligation[member_id].total_paid`.
- In `kasse/matching.py`, `match_payment`: Ensure M012 is matched correctly. Check the reference string for "M012".

### Task 2: Verify M012 Matching

**Problem:** M012 is in `owed.csv` with 120.00, but should not be there.

**Where:** `kasse/matching.py` (`match_payment` or `extract_member_id_from_reference`)

**Expected:** M012 is matched to the payment, `total_paid` becomes 120, `amount_owed` becomes 0.

**Actual:** M012 is not matched, `total_paid` is 0, `amount_owed` is 120.

**Hint:** Check if the reference for M012's payment contains "M012". If so, `extract_member_id_from_reference` should return "M012". If the reference is a name, ensure `normalize_name` and matching logic work for M012's name.

### Task 3: Verify M022 Amount

**Problem:** M022 owes 40.00 in produced output, should owe 15.00.

**Where:** `kasse/matching.py` (`distribute_family_payment`)

**Expected:** M022 owes 15.00.

**Actual:** M022 owes 40.00.

**Hint:** This discrepancy (40 vs 15) suggests that M022 received 25.00 less in payments than expected. If the family payment of 200 was distributed, M022 should get 50.00. If they got 25.00, they owe 40.00. Did the code distribute the payment only to M020 and M021? Or did it distribute based on base fees (120, 120, 80) but cap the obligation incorrectly?
Actually, if the code distributed the 200 payment based on *base* fees (120, 120, 80) but the *obligations* were calculated as effective (97.5, 97.5, 65), then:
M022 share of payment: 80/320 * 200 = 50.00.
Owed: 65 - 50 = 15.00.
So if the distribution is correct, M022 should be 15.00.
Why is it 40.00?
If the code distributed the payment based on *effective* obligations but the *obligations* were calculated as *base* fees (120, 120, 80)?
Then M022 share: 80/320 * 200 = 50.00.
Owed: 80 - 50 = 30.00. Not 40.
If the code distributed the payment based on *effective* obligations (97.5, 97.5, 65) but the *obligations* were calculated as *base* fees (120, 120, 80)?
Then M022 share: 65/260 * 200 = 50.00.
Owed: 80 - 50 = 30.00. Not 40.
If the code did NOT apply the family cap to the payment distribution, but DID apply it to the obligation?
Then M022 share: 65/260 * 200 = 50.00.
Owed: 65 - 50 = 15.00.
If the code applied the family cap to BOTH?
Then M022 share: 65/260 * 200 = 50.00.
Owed: 65 - 50 = 15.00.

The only way to get 40.00 is if M022 paid 25.00.
25.00 is half of 50.00.
Did the code only distribute half the payment? Or did it distribute to only one parent?
Check `distribute_family_payment`. Does it iterate over all family members? Or only the first one?

**Hint:** Ensure `distribute_family_payment` iterates over ALL members in the family and distributes the payment proportionally.

### Task 4: Verify M020 and M021 Missing

**Problem:** M020 and M021 are missing from `owed.csv` (amount 0), should be 22.50.

**Where:** `kasse/matching.py` (`distribute_family_payment`)

**Expected:** M020 owes 22.50, M021 owes 22.50.

**Actual:** M020 owes 0, M021 owes 0.

**Hint:** If M020 and M021 owe 0, it means they paid at least their effective obligation (97.50).
If the family payment of 200 was distributed entirely to M020 and M021?
If M020 got 97.50 and M021 got 97.50, sum is 195.00. M022 got 5.00.
Then M020 owes 0, M021 owes 0, M022 owes 60.00.
This doesn't match M022's 40.00.

If the family payment was distributed equally among 2 members (M020, M021)?
100 each.
M020 owes 97.50 - 100 = 0.
M021 owes 97.50 - 100 = 0.
M022 owes 65.00 - 0 = 65.00.
This doesn't match M022's 40.00.

The most likely scenario is that the family payment is NOT being matched to the family at all, but M022 has an individual payment of 25.00?
If M022 has an individual payment of 25.00, and M020/M021 have no payments:
M020 owes 97.50.
M021 owes 97.50.
M022 owes 40.00.
This matches M022's 40.00! But M020 and M021 should be in `owed.csv` with 97.50. They are missing.

So, M020 and M021 are missing from `owed.csv` because their `amount_owed` is 0.
This implies they paid 97.50 each.
If M020 paid 97.50 and M021 paid 97.50, that's 195.00.
M022 paid 25.00?
Total paid 220.00. But the family payment was 200.00.

Let's look at the bank.csv data again.
If there are two payments of 100.00 for "Familie Zimmermann".
If the code matches "Familie Zimmermann" to the family, it should distribute 200.00.
If the code fails to match "Familie Zimmermann", the payments are unmatched.
Then M020, M021, M022 owe their full effective obligations: 97.50, 97.50, 65.00.
None of these are 0.

There is a contradiction in my analysis of the produced output vs expected.
Produced:
M012: 120
M013: 120
M014: 20
M016: 60
M017: 60
M020: (missing, so 0)
M021: (missing, so 0)
M022: 40

Expected:
M012: 0
M013: 120
M014: 20
M016: 60
M017: 60
M020: 22.50
M021: 22.50
M022: 15.00

The fact that M020 and M021 are 0 suggests they paid their full effective obligation.
The fact that M022 is 40 suggests they paid 25.00 (65-40=25).
Total paid by family: 97.50 + 97.50 + 25.00 = 220.00.
But the family payment was 200.00.

This implies that the code might be using the *base* fees for payment distribution but the *effective* fees for obligation?
If base fees: 120, 120, 80. Sum 320.
Payment 200.
M020 share: 120/320 * 200 = 75.00.
M021 share: 120/320 * 200 = 75.00.
M022 share: 80/320 * 200 = 50.00.
Obligations (effective): 97.50, 97.50, 65.00.
M020 owed: 97.50 - 75.00 = 22.50.
M021 owed: 97.50 - 75.00 = 22.50.
M022 owed: 65.00 - 50.00 = 15.00.
This is the CORRECT expected output.

So why is the produced output different?
M020: 0. M021: 0. M022: 40.
This implies M020 paid 97.50, M021 paid 97.50, M022 paid 25.00.
This is a very specific distribution.
It looks like the code might be distributing the payment based on the *effective* obligations, but the *obligations* are calculated as *base* fees?
If obligations are base: 120, 120, 80.
Payment distributed based on effective: 97.5, 97.5, 65. Sum 260.
M020 share: 97.5/260 * 200 = 75.00.
M021 share: 97.5/260 * 200 = 75.00.
M022 share: 65/260 * 200 = 50.00.
Owed:
M020: 120 - 75 = 45.00.
M021: 120 - 75 = 45.00.
M022: 80 - 50 = 30.00.
Not matching.

It is most likely that the family payment is NOT being matched correctly, and there are individual payments for M020 and M021 that I am not aware of from the review.
However, the SPEC says "M020: 22.50 ... paid 75.00 (proportional share of 200)".
This confirms the 200 payment is the only payment for the family.

**Conclusion:** The family payment matching for F03 is broken. It is not distributing the 200 correctly.
The fact that M020 and M021 are 0 suggests they paid 97.50 each.
The fact that M022 is 40 suggests they paid 25.00.
This sums to 220.00.
There might be an extra 20.00 payment somewhere?
Or the code is adding the family cap to the payment?
No.

**Hint:** Debug `distribute_family_payment`. Print the amounts distributed to each member. Ensure the total distributed equals the payment amount. Ensure the distribution is proportional to the *effective* obligations.

### Task 5: Fix M012 Matching

**Problem:** M012 is in `owed.csv` with 120.00, should not be there.

**Where:** `kasse/matching.py` (`match_payment`)

**Expected:** M012 is matched.

**Actual:** M012 is not matched.

**Hint:** Check the reference string for M012's payment. If it is "M012", ensure `extract_member_id_from_reference` returns "M012". If it is a name, ensure `normalize_name` works.

### Task 6: Fix M022 Amount

**Problem:** M022 owes 40.00, should owe 15.00.

**Where:** `kasse/matching.py` (`distribute_family_payment`)

**Expected:** M022 owes 15.00.

**Actual:** M022 owes 40.00.

**Hint:** As per Task 4, the distribution is likely wrong. Fix the distribution logic to be proportional to effective obligations.

### Task 7: Fix M020 and M021 Amounts

**Problem:** M020 and M021 owe 0, should owe 22.50.

**Where:** `kasse/matching.py` (`distribute_family_payment`)

**Expected:** M020 owes 22.50, M021 owes 22.50.

**Actual:** M020 owes 0, M021 owes 0.

**Hint:** As per Task 4, the distribution is likely wrong. Fix the distribution logic.

### Task 8: Verify All Other Members

**Problem:** M013, M014, M016, M017 are correct. M012 is wrong. M020, M021, M022 are wrong.

**Where:** `kasse/matching.py` and `kasse/fees.py`

**Expected:** All members match the expected `owed.csv`.

**Actual:** Some members are wrong.

**Hint:** After fixing the family payment distribution and M012 matching, verify the entire `owed.csv` against the expected output.

## Owner: dev-b

### Task 9: Verify Fee Calculation

**Problem:** The fee calculation seems correct based on the expected output for M013, M014, M016, M017. M014 owes 20.00, which is 80 - 60. M014 is a student (80) who paid 60. M016 is an adult (120) who paid 60? No, M016 owes 60. If M016 paid 60, and owes 60, obligation is 120. M017 owes 60. M017 joined July 1, so half of 120 is 60. Paid 0. Owes 60.
The fee calculation for individual members seems correct.

**Where:** `kasse/fees.py`

**Expected:** Correct obligations for all members.

**Actual:** Correct for individuals, but family cap application might be wrong if the family payment distribution relies on it.

**Hint:** Ensure `apply_family_cap` returns the correct effective obligations. The effective obligations are used for payment distribution.

## Owner: dev-a

### Task 10: Verify Output Writing

**Problem:** The output files are written correctly in terms of format.

**Where:** `kasse/storage.py`

**Expected:** Correct CSV format.

**Actual:** Correct CSV format.

**Hint:** No changes needed if the data is correct.

## Summary of Tasks for dev-c

1. Fix `match_payment` to correctly identify M012.
2. Fix `match_payment` to correctly identify "Familie Zimmermann".
3. Fix `distribute_family_payment` to distribute payments proportionally to effective obligations.
4. Verify the total distributed amount equals the payment amount.
5. Verify the final `owed.csv` matches the expected output.

## Summary of Tasks for dev-b

1. Verify `apply_family_cap` returns correct effective obligations.

## Summary of Tasks for dev-a

1. No changes needed.
