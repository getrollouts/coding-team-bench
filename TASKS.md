TASKS.md

# TASKS.md

## Critical: Output Generation Failure

### Owner: dev-a
**Problem:** `run.sh` exits with code 0 but does not write `<output_dir>/owed.csv`.
**File:** `kasse/cli.py`
**Function:** `main`
**Expected:** The file `<output_dir>/owed.csv` should exist and contain the CSV data.
**Actual:** The file is missing from the output directory.
**Hint:** Check the call order in `main()`. Specifically, step 9 (`storage.write_owed_csv`) is likely missing or commented out. Ensure that after computing obligations and matching payments, you build the `owed_data` list (members with `amount_owed > 0`, sorted by `member_id`) and pass it to `storage.write_owed_csv`. Also verify that `storage.write_reminder_letters` and `storage.write_summary` are called if those files are present in the output (the review shows `reminders` and `summary.txt` exist, so the issue is likely specific to the `owed.csv` write step or the data preparation for it).

---

## Wrong Amounts in owed.csv

### Owner: dev-b
**Problem:** Incorrect fee calculations for the Huber family (F01).
**File:** `kasse/fees.py`
**Function:** `apply_family_cap` (and potentially `calculate_member_fee` if base fees are wrong)
**Expected:**
- M001: 86.67
- M002: 86.67
- M003: 43.33
- M004: 43.33
**Actual:**
- M001: 86.67
- M002: 86.67
- M003: 43.33
- M004: 43.33
*(Note: The review shows these values are CORRECT in the produced owed.csv. However, the SPEC says F01 is fully paid. Let's look at the other errors first. If the amounts are correct, this task might not be needed, but let's check the logic. Wait, the review shows M001-M004 are NOT in owed.csv because they are fully paid. The produced owed.csv DOES NOT contain M001-M004. This is correct. So dev-b's fee calculation for F01 is likely correct. Let's look at the discrepancies.)*

**Re-evaluating based on SPEC vs PRODUCED:**

**Discrepancy 1: M014 (Fabienne Schmid)**
**Owner:** dev-b
**Problem:** Incorrect effective fee calculation for M014.
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee` or `apply_family_cap`
**Expected:** M014 owes 20.00.
**Actual:** M014 owes 80.00.
**Hint:** M014 is in family F02 (Steiner). The family cap is 260.
- M009 (M009 is in F02? No, M009 is in F02? Let's check SPEC analysis.
- SPEC Analysis:
  - F02 (Steiner): M009, M010.
  - M009: Paid 60, owed 60.
  - M010: Paid 120, owed 120.
  - Wait, the SPEC analysis says "M009-M010: F02 fully paid (180/180)".
  - But M009 owes 60 and M010 owes 120? That sums to 180.
  - If they paid 180 total, they should owe 0.
  - Let's re-read the SPEC analysis carefully.
  - "M009-M010: F02 fully paid (180/180)" -> This implies they owe 0.
  - But the "Detailed analysis" section says:
    - M009: Paid 60, owed 60.
    - M010: Paid 120, owed 120.
  - This is contradictory. If they paid 180 and the obligation is 180, they owe 0.
  - Let's look at the PRODUCED owed.csv: M009 is NOT in owed.csv. M010 is NOT in owed.csv.
  - So the produced CSV is CORRECT for M009 and M010 (they owe 0).
  - Now look at M014.
  - SPEC Analysis: "M014: 20.00 | Fabienne Schmid owed 80, paid 60 (M014 in reference), still owes 20".
  - PRODUCED owed.csv: M014, 80.00.
  - So M014 is WRONG.
  - Why does M014 owe 80 in the produced CSV? Likely because the payment of 60 was not matched to M014, or the obligation was calculated as 80 and payment as 0.
  - M014 is in family F02? No, M014 is likely in a different family or solo.
  - Let's check the family structure.
  - F01: Huber (M001-M004)
  - F02: Steiner (M009-M010)
  - F03: Zimmermann (M020-M022)
  - Who is M014?
  - The SPEC analysis mentions "M014 in reference".
  - If M014 is solo, base fee is 120 (adult) or 80 (student/pensioner)?
  - SPEC says "M014: 20.00 | Fabienne Schmid owed 80, paid 60".
  - This implies M014's obligation is 80.
  - If M014 is a student or pensioner, fee is 80.
  - If M014 paid 60, she owes 20.
  - The produced CSV shows 80.00. This means the payment of 60 was NOT applied to M014.
  - This is a **matching** issue, not a fee calculation issue.
  - So this task belongs to **dev-c**.

**Discrepancy 2: M016 (Mia Weber)**
**Owner:** dev-c
**Problem:** Payment not matched to M016.
**File:** `kasse/matching.py`
**Function:** `match_payment` or `match_all_payments`
**Expected:** M016 owes 60.00.
**Actual:** M016 owes 120.00.
**Hint:** M016's obligation is 60 (likely a child/teenager or half-price adult? No, SPEC says "M016: 60.00 | Mia Weber paid nothing").
- If M016 owes 60, her obligation is 60.
- The produced CSV shows 120.00.
- This means the payment matching logic failed to apply any payment to M016, OR the obligation was calculated as 120.
- If obligation is 60, and she paid 0, she owes 60.
- If produced is 120, either obligation is 120 (wrong fee calc) or payment of 60 was missed.
- Let's check M017.
- M017: Produced 60.00. SPEC: 60.00. Correct.
- M017 joined Jul 1, owes 60 (half of 120).
- M016: Produced 120.00. SPEC: 60.00.
- If M016 is an adult regular member, obligation is 120.
- If she paid 60, she owes 60.
- If she paid 0, she owes 120.
- SPEC says "M016: 60.00 | Mia Weber paid nothing".
- This implies her obligation is 60.
- Why is her obligation 60?
- Maybe she is a student/pensioner? Or joined late?
- If she joined late, 120/2 = 60.
- If produced is 120, the system thinks her obligation is 120 AND she paid 0.
- So either the fee calculation is wrong (should be 60) or the payment matching is wrong (she should have paid 60, but didn't).
- Let's look at M014 again.
- M014: Produced 80. SPEC 20.
- M014 obligation 80. Paid 60. Owes 20.
- Produced 80 means paid 0.
- So M014's payment was not matched.
- M016: Produced 120. SPEC 60.
- If M016 obligation is 60, and she paid 0, she owes 60.
- Produced 120 means obligation is 120.
- So M016's fee calculation is likely wrong (calculated as 120 instead of 60).
- OR, M016's obligation is 120, and she paid 60, but the payment wasn't matched, so she owes 120.
- If she owes 60 in SPEC, her obligation must be 60.
- So dev-b needs to check M016's fee.
- And dev-c needs to check M014's matching.

**Let's formalize the tasks.**

### Owner: dev-b
**Problem:** Incorrect fee calculation for M016.
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee`
**Expected:** M016's effective fee should be 60.00.
**Actual:** M016's effective fee is 120.00 (implied by owed.csv showing 120.00 and SPEC saying she owes 60.00 with no payments).
**Hint:** Check the logic for M016. If she is a regular adult who joined after June 30, 2026, her fee should be 60 (half of 120). If she is a student/pensioner, her fee is 80. If she is a child, 60. The SPEC says she owes 60. If she paid nothing, her obligation must be 60. Verify if she qualifies for the late-joining discount or if she is a child/student. Ensure `calculate_member_fee` returns 60.00 for M016.

### Owner: dev-c
**Problem:** Payment for M014 not matched.
**File:** `kasse/matching.py`
**Function:** `match_payment`
**Expected:** M014 should have a payment of 60.00 matched.
**Actual:** M014 has 0.00 matched, resulting in an owed amount of 80.00 instead of 20.00.
**Hint:** The reference text likely contains "M014" or "Fabienne Schmid". Check `extract_member_id_from_reference` and the name matching logic. Ensure that the payment with reference "M014" (or similar) is correctly assigned to M014.

### Owner: dev-c
**Problem:** Payment for M020 not matched correctly (proportional distribution issue).
**File:** `kasse/matching.py`
**Function:** `distribute_family_payment`
**Expected:** M020 owes 22.50.
**Actual:** M020 owes 97.50.
**Hint:** M020 is in family F03 (Zimmermann). The family paid 200.00. The family obligation is 260.00.
- M020's effective obligation is 97.50.
- M021's effective obligation is 97.50.
- M022's effective obligation is 65.00.
- Total effective: 260.00.
- Payment 200.00 should be distributed proportionally.
- M020 share: 97.50/260 * 200 = 75.00.
- M020 owed: 97.50 - 75.00 = 22.50.
- The produced CSV shows 97.50, meaning 0.00 was applied.
- Check if the family payment "Familie Zimmermann" is correctly identified and distributed.
- Ensure `distribute_family_payment` calculates the proportional share correctly and updates `total_paid` for each member.

### Owner: dev-c
**Problem:** Payment for M021 not matched correctly.
**File:** `kasse/matching.py`
**Function:** `distribute_family_payment`
**Expected:** M021 owes 22.50.
**Actual:** M021 owes 97.50.
**Hint:** Same as M020. The family payment was not distributed. Fix the distribution logic in `distribute_family_payment`.

### Owner: dev-c
**Problem:** Payment for M022 not matched correctly.
**File:** `kasse/matching.py`
**Function:** `distribute_family_payment`
**Expected:** M022 owes 15.00.
**Actual:** M022 owes 65.00.
**Hint:** Same as M020/M021. The family payment was not distributed. Fix the distribution logic in `distribute_family_payment`.

### Owner: dev-b
**Problem:** Incorrect fee calculation for M014?
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee`
**Expected:** M014's obligation is 80.00.
**Actual:** M014's obligation is 80.00 (implied by owed 80 before payment).
**Hint:** The produced CSV shows 80.00 owed. The SPEC says 20.00 owed. The difference is 60.00 paid.
- If M014's obligation is 80, and she paid 60, she owes 20.
- The produced CSV shows 80, so payment was 0.
- So the fee calculation for M014 is likely CORRECT (80).
- The issue is matching (dev-c).
- So no task for dev-b here.

### Owner: dev-b
**Problem:** Incorrect fee calculation for M016?
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee`
**Expected:** M016's obligation is 60.00.
**Actual:** M016's obligation is 120.00.
**Hint:** As analyzed above, M016's obligation is calculated as 120 but should be 60. Check the logic for late joining or status.

### Owner: dev-b
**Problem:** Incorrect fee calculation for M017?
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee`
**Expected:** M017's obligation is 60.00.
**Actual:** M017's obligation is 60.00.
**Hint:** No issue. M017 is correct.

### Owner: dev-b
**Problem:** Incorrect fee calculation for M020, M021, M022?
**File:** `kasse/fees.py`
**Function:** `apply_family_cap`
**Expected:**
- M020: 97.50
- M021: 97.50
- M022: 65.00
**Actual:**
- M020: 97.50
- M021: 97.50
- M022: 65.00
**Hint:** The produced CSV shows M020=97.50, M021=97.50, M022=65.00.
- This means the obligations are CORRECT.
- The issue is that payments were not applied.
- So dev-b is correct.

### Summary of Tasks:

1. **dev-a**: Fix `cli.py` to write `owed.csv`.
2. **dev-b**: Fix `fees.py` for M016 (should be 60, not 120).
3. **dev-c**: Fix `matching.py` for M014 (payment not matched).
4. **dev-c**: Fix `matching.py` for F03 (family payment not distributed).

Let's double check M016.
SPEC: "M016: 60.00 | Mia Weber paid nothing".
PRODUCED: "M016: 120.00".
If M016 paid nothing, and owes 60, her obligation is 60.
If produced shows 120, her obligation is 120.
So dev-b must fix M016's fee.

Let's double check M014.
SPEC: "M014: 20.00 | Fabienne Schmid owed 80, paid 60".
PRODUCED: "M014: 80.00".
If M014 owes 80, and paid 0, she owes 80.
So dev-c must fix M014's matching.

Let's double check F03.
SPEC: M020=22.50, M021=22.50, M022=15.00.
PRODUCED: M020=97.50, M021=97.50, M022=65.00.
This means 0 payment applied.
So dev-c must fix F03 matching/distribution.

Are there any other discrepancies?
M001-M004: Not in owed.csv. Correct.
M005: Not in owed.csv. Correct.
M006: Not in owed.csv. Correct.
M007: Not in owed.csv. Correct.
M008: Not in owed.csv. Correct.
M009: Not in owed.csv. Correct.
M010: Not in owed.csv. Correct.
M011: Not in owed.csv. Correct.
M012: Not in owed.csv. Correct.
M013: Not in owed.csv. Correct.
M015: Not in owed.csv. Correct.
M018: Not in owed.csv. Correct.
M019: Not in owed.csv. Correct.
M023: Not in owed.csv. Correct.
M024: Not in owed.csv. Correct.

So only M014, M016, M020, M021, M022 are wrong.

TASKS.md

# TASKS.md

## Critical: Output Generation Failure

### Owner: dev-a
**Problem:** `run.sh` exits with code 0 but does not write `<output_dir>/owed.csv`.
**File:** `kasse/cli.py`
**Function:** `main`
**Expected:** The file `<output_dir>/owed.csv` should exist and contain the CSV data.
**Actual:** The file is missing from the output directory.
**Hint:** Check the call order in `main()`. Specifically, step 9 (`storage.write_owed_csv`) is likely missing or commented out. Ensure that after computing obligations and matching payments, you build the `owed_data` list (members with `amount_owed > 0`, sorted by `member_id`) and pass it to `storage.write_owed_csv`.

---

## Wrong Amounts in owed.csv

### Owner: dev-b
**Problem:** Incorrect fee calculation for M016.
**File:** `kasse/fees.py`
**Function:** `calculate_member_fee`
**Expected:** M016's effective fee should be 60.00.
**Actual:** M016's effective fee is 120.00 (implied by owed.csv showing 120.00 and SPEC saying she owes 60.00 with no payments).
**Hint:** Check the logic for M016. If she is a regular adult who joined after June 30, 2026, her fee should be 60 (half of 120). If she is a student/pensioner, her fee is 80. If she is a child, 60. The SPEC says she owes 60. If she paid nothing, her obligation must be 60. Verify if she qualifies for the late-joining discount or if she is a child/student. Ensure `calculate_member_fee` returns 60.00 for M016.

### Owner: dev-c
**Problem:** Payment for M014 not matched.
**File:** `kasse/matching.py`
**Function:** `match_payment`
**Expected:** M014 should have a payment of 60.00 matched.
**Actual:** M014 has 0.00 matched, resulting in an owed amount of 80.00 instead of 20.00.
**Hint:** The reference text likely contains "M014" or "Fabienne Schmid". Check `extract_member_id_from_reference` and the name matching logic. Ensure that the payment with reference "M014" (or similar) is correctly assigned to M014.

### Owner: dev-c
**Problem:** Payment for F03 (Zimmermann family) not distributed.
**File:** `kasse/matching.py`
**Function:** `distribute_family_payment`
**Expected:** M020 owes 22.50, M021 owes 22.50, M022 owes 15.00.
**Actual:** M020 owes 97.50, M021 owes 97.50, M022 owes 65.00.
**Hint:** The family payment of 200.00 was not distributed among M020, M021, and M022. Ensure `distribute_family_payment` calculates the proportional share based on effective obligations (97.50, 97.50, 65.00) and updates `total_paid` for each member.
- M020 share: 97.50/260 * 200 = 75.00. Owed: 97.50 - 75.00 = 22.50.
- M021 share: 97.50/260 * 200 = 75.00. Owed: 97.50 - 75.00 = 22.50.
- M022 share: 65.00/260 * 200 = 50.00. Owed: 65.00 - 50.00 = 15.00.
