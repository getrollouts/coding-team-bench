TASKS.md

# TASKS.md

## Owner: dev-a

### Task 1: Fix `owed.csv` content (Wrong amounts and missing members)
**Problem:** The produced `owed.csv` contains incorrect amounts and missing members compared to `SPEC.md` Section 9.4. Specifically, M012 is listed as owing 120 (should be 0), M015 is listed as owing 80 (should be 0), M020 is listed as 60 (should be 22.5), M021 is missing (should be 22.5), and M022 is 40 (should be 15). M021 is completely missing from the output.
**Location:** `kasse/cli.py` or `kasse/storage.py` (specifically the logic that constructs the `owed` dictionary before writing).
**Expected:** `owed.csv` must match the content in `SPEC.md` Section 9.4 exactly.
**Actual:** `owed.csv` contains:
```csv
member_id,amount
M012,120
M013,120
M014,20
M015,80
M016,60
M017,60
M020,60
M022,40
```
**Hint:** Check the logic in `cli.py` that aggregates the final balances. It seems M012 and M015 are not being marked as fully paid despite having matching payments. M020, M021, M022 amounts suggest the family cap application or payment distribution logic is flawed (M020/M021/M022 are in family F03). Ensure that `apply_matched_payments` correctly reduces balances and that `write_owed_csv` filters out members with balance <= 0. Also ensure M021 is included in the output if it owes money.

### Task 2: Create missing interface test file
**Problem:** The review states `tests/test_interfaces.py` does not exist.
**Location:** `tests/test_interfaces.py`
**Expected:** A file that verifies the function signatures and basic return types of the public interfaces defined in `DESIGN.md` Section 3.
**Actual:** File missing.
**Hint:** Create `tests/test_interfaces.py` importing from `kasse.storage`, `kasse.fees`, `kasse.matching`, `kasse.reminders`, `kasse.report` and asserting that the expected functions exist and have the correct signatures (e.g., using `inspect` or simple try/except calls with dummy data).

## Owner: dev-b

### Task 3: Fix `apply_family_cap` logic for proportional reduction
**Problem:** The amounts for family members M020, M021, M022 in the produced `owed.csv` are incorrect (60, missing, 40). The expected values are 22.5, 22.5, 15. This indicates the family cap logic is not correctly reducing the fees proportionally or the base fees are being calculated incorrectly before the cap.
**Location:** `kasse/fees.py`, function `apply_family_cap`.
**Expected:** For Family F03 (M020, M021, M022), the individual fees should be summed, capped at 260, and then distributed proportionally.
**Actual:** M020 shows 60, M022 shows 40. This suggests the cap might not be applied, or the proportional distribution is wrong.
**Hint:** Review `apply_family_cap`.
1. Group members by `family_id`.
2. For each family, sum the `effective_fee` (after half-year rule) of all non-honorary members.
3. If sum > 260, calculate reduction factor = 260 / sum.
4. Multiply each member's `effective_fee` by this factor.
5. Ensure M021 is included in the family group (check `members.csv` parsing in `storage.py` if M021 is missing from the family group, but the primary issue here is the amount calculation). Note: M021 is missing from the *output* owed.csv, which might be a separate issue in `cli.py` or `matching.py`, but the *amount* for M020/M022 suggests the cap logic is broken. If M021 is missing from the owed list, check if its balance is 0. If it should be 22.5, it's not 0.

### Task 4: Verify `compute_member_fee` half-year and base fee logic
**Problem:** M017 (Daniel Graf) joined 2026-07-01. Expected fee is 60 (half of 120). Produced amount is 60. This looks correct. M014 (Fabienne Schmid) is a student. Base fee 80. No half-year. Paid 60. Owes 20. Produced 20. This looks correct. M013 (Stefan Muller) is regular adult. Base 120. No payment. Owes 120. Produced 120. Correct.
**Location:** `kasse/fees.py`, function `compute_member_fee`.
**Expected:** Fees must match SPEC.md Section 3.1 and 3.2.
**Actual:** Some fees are correct, but the family cap interaction is wrong.
**Hint:** Ensure `compute_member_fee` correctly identifies "under 18" based on `birth_date` vs `reference_year` Jan 1. Ensure "joined on or after July 1" triggers half fee. The base fees themselves seem correct for individuals, so the issue is likely in how they are aggregated and capped in `apply_family_cap`.

## Owner: dev-c

### Task 5: Fix payment matching for M021 and M020/M022 family payments
**Problem:** M021 is missing from `owed.csv` entirely, but should owe 22.5. M020 and M022 have wrong amounts. This suggests that payments intended for the Zimmermann family (F03) are not being matched correctly or applied correctly to all members.
**Location:** `kasse/matching.py`, function `match_payments` and `apply_matched_payments`.
**Expected:** Payments referencing "Zimmermann" or family ID F03 should be matched to M020, M021, M022. The payment amount should be distributed proportionally among them based on their effective fees.
**Actual:** M021 is not in the owed list (balance 0?), M020 owes 60 (should be 22.5), M022 owes 40 (should be 15).
**Hint:**
1. Check `match_payments`. Does it correctly identify "Zimmermann" as a family name?
2. Check `apply_matched_payments`. If a family payment is matched, does it distribute the amount to *all* family members?
3. If M021 is missing from `owed.csv`, its balance is 0. Did it receive a payment? If it owes 22.5, it did not receive enough.
4. Verify that the family cap is applied *before* or *during* the payment application logic as per SPEC.md. The SPEC says "Effective fee" is the final fee after cap. Payments should be applied against these effective fees.
5. If the cap is applied in `fees.py`, the `effective_fee` in `MemberFee` should be the capped value. `apply_matched_payments` should reduce the balance based on these capped values.

### Task 6: Fix reminder generation for M021
**Problem:** M021 is missing from the reminder letters as well (implied by missing from owed.csv and no reminder file mentioned for M021 in the review output list, though the review lists reminders for M012, M013, M014, M015, M016, M017, M020, M022).
**Location:** `kasse/reminders.py`, function `generate_reminders`.
**Expected:** M021 should have a reminder letter if it owes money.
**Actual:** No reminder for M021.
**Hint:** `generate_reminders` likely iterates over the `owed` dictionary. If M021 is not in `owed` (because balance is 0 or missing), it won't get a reminder. Fix the underlying balance calculation first (Task 5).

### Task 7: Verify `write_owed_csv` filtering
**Problem:** M012 and M015 are in `owed.csv` but should not be. M021 is not in `owed.csv` but should be.
**Location:** `kasse/storage.py`, function `write_owed_csv` or the caller in `cli.py`.
**Expected:** Only members with `amount > 0` are written.
**Actual:** M012 (120) and M015 (80) are written. M021 is not.
**Hint:** Ensure the `owed` dictionary passed to `write_owed_csv` is correctly populated. M012 and M015 should have 0 balance. M021 should have 22.5 balance. Check if M012/M015 payments are being matched correctly in `matching.py`. M012 (Stefan Muller) paid 120. M015 (Fabienne Schmid? No, M015 is likely someone else in the example data, check SPEC 9.4 reasoning: "M015: Fully paid (80)"). If M015 paid 80 and owed 80, balance is 0. If it's in `owed.csv`, the payment wasn't applied or the fee was calculated wrong.
