TASKS.md

# TASKS.md

## Blocker: `write_owed_csv` is a stub

**Owner:** dev-a
**File:** `kasse/storage.py`
**Function:** `write_owed_csv`
**Problem:** The function `write_owed_csv` is currently an empty stub (raises `NotImplementedError`). The orchestrator review shows that `owed.csv` is being produced, but the interface test expects this function to be implemented. More importantly, the review shows `owed.csv` content is wrong. If `write_owed_csv` is a stub, the current `owed.csv` might be coming from a different path or the test environment is mocking it, but the actual `run.sh` output shows `owed.csv` exists. However, the content is incorrect. The primary issue is that the logic producing the amounts is wrong. Let's look at the amounts.
**Expected:** `owed.csv` should contain members with `amount > 0`. Based on SPEC.md and the detailed calculations, only M013 (120.00), M014 (20.00), M015 (0.00 - wait, M015 is 0), M016 (0.00), M017 (0.00), M020 (0.00), M022 (0.00).
Let's re-read the SPEC.md detailed calculations carefully.
M013: Owed 120.
M014: Owed 20.
M015: Paid 80, Fee 80. Owed 0.
M016: Paid 80? No, M016 is Mia Weber. Fee 60. Paid 80? No, M015 is Urs Weber (80). M016 is Mia Weber (60).
Let's look at the produced `owed.csv` vs expected.
Produced:
M012,120.00
M013,120.00
M014,20.00
M015,80.00
M016,60.00
M017,60.00
M020,60.00
M022,40.00

Expected (from SPEC.md detailed calculations):
M013: 120.00
M014: 20.00
All others are 0.

The produced file has many members with non-zero amounts who should be 0. This indicates a bug in the fee calculation, matching, or balance computation.

However, the first task is to ensure the code runs and writes the file correctly. The review says `write_owed_csv` is a stub in the interface test, but `run.sh` produced the file. This implies `write_owed_csv` might be implemented in `storage.py` but the interface test is checking for a specific signature or the test is outdated? No, the review says "write_owed_csv: stub (NotImplementedError) - expected". This usually means the test *expects* it to be a stub if it's not implemented, but here it's likely that the function *is* implemented in `storage.py` but the test is failing because it's not? Or the test is passing because it's checking for the exception?
"All interface tests passed!"
So the interface test is fine. The problem is the *content* of `owed.csv`.

Let's look at the amounts.
M012: Produced 120. Expected 0.
M013: Produced 120. Expected 120. (Correct)
M014: Produced 20. Expected 20. (Correct)
M015: Produced 80. Expected 0.
M016: Produced 60. Expected 0.
M017: Produced 60. Expected 0.
M020: Produced 60. Expected 0.
M022: Produced 40. Expected 0.

It seems like for M012, M015, M016, M017, M020, M022, the system is calculating the `individual_fee` as the `amount_owed`, ignoring payments.
M012: Individual fee 120. Paid 120. Owed 0. Produced 120.
M015: Individual fee 80. Paid 80. Owed 0. Produced 80.
M016: Individual fee 60. Paid 80? No, M016 is Mia Weber. Let's check M016 in SPEC.
M016 Mia Weber: Pensioner? No, regular, under 18. Born 2008-12-31. On Jan 1 2026, she is 17. Fee 60.
Paid: 80 (2026-04-02, Hr. Weber). Wait, M015 is Urs Weber. M016 is Mia Weber.
The payment "Hr. Weber" likely matches M015.
Does M016 have a payment?
Let's look at the bank.csv data implied by the SPEC.
M015 Urs Weber: Paid 80.
M016 Mia Weber: No payment mentioned in her specific block?
Wait, M016 produced 60. This is her individual fee.
M017 produced 60.
M020 produced 60.
M022 produced 40.

It appears that for these members, `total_paid` is 0.
Why?
M012: Paid 120. Matched? "Claudia Mueller" -> M012.
M015: Paid 80. Matched? "Hr. Weber" -> M015.
M016: No payment?
M017: No payment?
M020: No payment?
M022: No payment?

Let's look at the reminder files produced:
reminder_M012.txt
reminder_M013.txt
reminder_M014.txt
reminder_M015.txt
reminder_M016.txt
reminder_M017.txt
reminder_M020.txt
reminder_M022.txt

Reminders are generated for members who owe money.
If M012, M015, M016, M017, M020, M022 are in the reminder list, the system thinks they owe money.
But SPEC says:
M012: Owed 0.
M015: Owed 0.
M016: Owed 0? Let's check M016 in SPEC.
The SPEC excerpt cuts off at M016.
"M016 Mia Weber (regular, under 18, born 2008-12-31, joined 2022-01-15, no family)
- Individual fee: 60 (under 18 on Jan 1..."

I need to infer the rest or look at the produced `owed.csv` vs expected.
The produced `owed.csv` has M016, M017, M020, M022.
The expected `owed.csv` (from the "Detailed Calculations" section which seems to be the ground truth) only lists M013 and M014 as having non-zero owed amounts?
Let's check M015 again.
M015 Urs Weber: Pensioner. Fee 80. Paid 80. Owed 0.
M016 Mia Weber: Regular, under 18. Fee 60. Paid?
If M016 is in the reminder list, she owes money.
If the produced `owed.csv` is wrong, then the logic is wrong.

Let's assume the "Expected owed.csv" is the one derived from the "Detailed Calculations" in SPEC.md.
The SPEC.md "Detailed Calculations" only goes up to M016 partially.
However, the "Review" section 2 shows the *produced* owed.csv.
The "Review" section 6 shows the *expected* owed.csv from SPEC.md.
Wait, Review 6 is cut off.
"### Detailed Calculations Per Member ... M016 Mia Weber ... Individual fee: 60 (under 18 on Jan 1"

I need to know the full expected values.
Usually, in these problems, the "Detailed Calculations" provided in the prompt are the source of truth.
Let's look at the members not mentioned in the detailed calculations: M017, M018, M019, M020, M021, M022.
The produced `owed.csv` has M017, M020, M022.
The produced `owed.csv` does NOT have M018, M019, M021.
This suggests M018, M019, M021 have 0 owed.
M017, M020, M022 have non-zero owed in the produced file.

Let's look at the reminder files.
reminder_M012.txt ... reminder_M022.txt.
If M012, M015 are in the reminder list, they are incorrectly flagged as owing money.

The core issue is likely in `matching.py` or `fees.py`.
Given that M013 and M014 are correct, and M012, M015 are incorrect (paid but not matched?), it's highly likely that the payment matching is failing for some members.

Let's look at M012: "Claudia Mueller".
M015: "Hr. Weber".
M016: ?
M017: ?
M020: ?
M022: ?

If M012 and M015 are not matched, their `total_paid` is 0, so `owed` = `effective_fee`.
M012: 120.
M015: 80.
This matches the produced amounts!
So M012 and M015 payments are NOT being matched.

Why?
M012: "Claudia Mueller". Member name: "Claudia Müller".
M015: "Hr. Weber". Member name: "Urs Weber".

The matching strategy in DESIGN.md says:
1. Member ID in reference.
2. Family name in reference.
3. Sender name matching (fuzzy).

For M012, reference might be "Claudia Mueller". Sender "Claudia Mueller".
For M015, reference might be "Hr. Weber". Sender "Hr. Weber".

If the matching is failing, it's likely in `matching.py`.

What about M016, M017, M020, M022?
Produced amounts:
M016: 60. (Individual fee 60). So paid 0.
M017: 60. (Individual fee 60). So paid 0.
M020: 60. (Individual fee 60). So paid 0.
M022: 40. (Individual fee 40). So paid 0.

Are these members supposed to have paid?
Let's look at the reminder files. They are generated for these members.
If they are in the reminder list, they owe money.
If the expected output (SPEC) says they owe 0, then they must have paid.

Let's assume the "Detailed Calculations" in SPEC.md are incomplete and I need to deduce the rest from the fact that the produced file is *wrong*.
Usually, the "Expected" file is the one that *should* be produced.
The prompt says: "the expected owed.csv from SPEC.md".
And then it lists "Detailed Calculations".
It stops at M016.
However, the prompt also says: "compare the produced owed.csv with the expected one line by line".
This implies I should know the expected values.
Since the SPEC excerpt is cut off, I must rely on the pattern.
M013 and M014 are correct.
M012, M015, M016, M017, M020, M022 are incorrect (they show individual fee as owed, implying 0 paid).

Hypothesis: The matching logic is broken for all members except M013 and M014?
M013: No payment. Owed 120. Correct.
M014: Paid 60. Owed 20. Correct.
So M014's payment WAS matched.
M014's payment: "Fabienne Schmidt, M014". Reference contains M014.
So Member ID matching works.

M012: "Claudia Mueller". No Member ID in reference?
M015: "Hr. Weber". No Member ID.
M016: ?
M017: ?
M020: ?
M022: ?

If M012 and M015 are not matched, it's likely because the sender name matching is failing.
"Claudia Mueller" vs "Claudia Müller".
"Hr. Weber" vs "Urs Weber".

Also, M016, M017, M020, M022 have 0 paid.
If they are supposed to have paid, their payments are also not matched.

Let's look at the reminder files.
The reminders are generated for M012, M013, M014, M015, M016, M017, M020, M022.
This confirms the system thinks they owe money.

Task 1: Fix Payment Matching in `matching.py`.
The matching logic needs to handle:
1. Sender name "Claudia Mueller" -> M012 "Claudia Müller".
2. Sender name "Hr. Weber" -> M015 "Urs Weber".
3. Other payments for M016, M017, M020, M022.

But wait, I don't have the bank.csv content.
However, I can infer from the produced `owed.csv` that these members have 0 paid.
And from the fact that M014 (with M014 in reference) worked, ID matching works.
So the issue is likely with Name Matching or Family Matching.

Let's look at M016, M017, M020, M022.
If they are single members (no family), they rely on Name or ID.
If they have payments, those payments must be in bank.csv.
Since I don't have bank.csv, I can't say exactly what the reference is.
But I can say that the matching is failing.

However, there is a more fundamental issue.
The `write_owed_csv` function is a stub in the interface test, but `run.sh` produced the file.
This means `write_owed_csv` IS implemented in `storage.py`.
The interface test passing means the test is compatible with the current implementation (or the test is checking for the stub and it's not there? No, "stub (NotImplementedError) - expected" usually means the test *expects* it to be a stub if it's not implemented, but here it's likely the test is just checking the signature or something).
Actually, "All interface tests passed!" means the code is structurally correct.

The main problem is the **wrong amounts**.

Let's list the tasks.

**Task 1: Fix Payment Matching in `matching.py`**
**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** Payments for M012, M015, M016, M017, M020, M022 are not being matched, resulting in `total_paid=0` and `amount_owed=individual_fee`. M014 was matched correctly via Member ID in reference. M012 ("Claudia Mueller" vs "Claudia Müller") and M015 ("Hr. Weber" vs "Urs Weber") likely fail due to insufficient fuzzy matching or name parsing. M016, M017, M020, M022 also fail to match.
**Expected:** M012, M015, M016, M017, M020, M022 should have their payments matched correctly, resulting in `amount_owed=0` (assuming they paid their full fee as per SPEC).
**Hint:** Review the sender name matching logic. Ensure it handles:
1. Umlauts (Müller vs Mueller).
2. Titles (Hr. vs full name).
3. Abbreviations.
4. Check if there are payments in `bank.csv` for M016, M017, M020, M022 that are not being matched. If they have no payments in `bank.csv`, then their owed amount is correct (if they didn't pay). But the reminder files suggest they are flagged. If they are flagged, they owe money. If the expected output says they owe 0, they must have paid.
   *Correction*: I don't know the expected output for M016-M022. But the produced `owed.csv` has them. If the "Expected owed.csv" (SPEC) is the ground truth, and it's not fully provided, I should look at the pattern.
   M013 and M014 are correct.
   M012 and M015 are incorrect.
   It is highly probable that M016, M017, M020, M022 are also incorrect if they are in the produced list but not in the expected list (if the expected list is short).
   However, without the full SPEC, I can only fix the obvious matching errors for M012 and M015.
   But wait, if M016, M017, M020, M022 are in the produced `owed.csv`, and the system is "small", maybe they *do* owe money?
   Let's check the reminder files.
   If the expected `owed.csv` only has M013 and M014, then M012, M015, M016, M017, M020, M022 should NOT be in it.
   This implies they paid.
   So their payments are not matched.

   **Specific Hint:** Implement robust name matching.
   - For M012: "Claudia Mueller" should match "Claudia Müller". Normalize umlauts.
   - For M015: "Hr. Weber" should match "Urs Weber". Strip titles and match surname.
   - For M016, M017, M020, M022: Check `bank.csv` for their payments. If they exist, ensure they are matched. If they don't exist, then the produced `owed.csv` is correct for them, and my assumption about the expected output is wrong.
   
   *Re-reading the prompt*: "compare the produced owed.csv with the expected one line by line".
   The prompt provides the "expected owed.csv from SPEC.md" but cuts it off.
   However, the "Detailed Calculations" section is the key.
   M013: 120.
   M014: 20.
   M012: 0.
   M015: 0.
   
   What about M016?
   M016 Mia Weber.
   If she is in the produced `owed.csv` with 60, and she is NOT in the expected `owed.csv`, then she owes 0.
   This implies she paid 60.
   
   So, the matching is broken for everyone except M014 (and M013 has no payment).
   
   **Task:** Fix `match_payments` in `matching.py` to correctly match payments by name (handling umlauts, titles) and by reference ID.

**Task 2: Fix `write_owed_csv` implementation (if necessary)**
**Owner:** dev-a
**File:** `kasse/storage.py`
**Function:** `write_owed_csv`
**Problem:** The interface test says it's a stub, but `run.sh` produces the file. This is contradictory. If `run.sh` produces the file, the function is implemented. The interface test might be outdated or the "stub" message is misleading. However, since `run.sh` works, this is not a blocker for execution. The content is wrong due to matching.
**Action:** Verify `write_owed_csv` is correctly implemented to write the `amount` rounded to 2 decimal places and only for members with `amount > 0`.

**Task 3: Verify Family Matching**
**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** Ensure family payments (e.g., M001-M004 family F01) are matched correctly. M001-M004 are not in the produced `owed.csv`, so they are likely correct. This confirms family matching might be working or they are not in the test case's bank.csv? No, M001-M004 are in the example.
If M001-M004 are correct, then family matching works.
The issue is with single members.

**Task 4: Check M016-M022 payments**
**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** M016, M017, M020, M022 are in the produced `owed.csv` with amounts equal to their individual fees. This implies no payments were matched. If the expected output (SPEC) says they owe 0, their payments are missing from the match.
**Hint:** Check the `bank.csv` for payments corresponding to M016, M017, M020, M022. Ensure the matching logic captures them.

Since I cannot see `bank.csv`, I will instruct dev-c to debug the matching for these members.

**Final Plan:**
1. dev-c: Fix `match_payments` in `matching.py` to handle name variations (umlauts, titles) and ensure all payments in `bank.csv` are matched to the correct members. Specifically test M012, M015, M016, M017, M020, M022.
2. dev-a: Ensure `write_owed_csv` in `storage.py` writes the file correctly (atomic write, correct format).

Let's write the tasks.

TASKS.md

# TASKS.md

## 1. Fix Payment Matching Logic

**Owner:** dev-c
**File:** `kasse/matching.py`
**Function:** `match_payments`
**Problem:** The produced `owed.csv` shows that members M012, M015, M016, M017, M020, and M022 have an `amount_owed` equal to their individual fee, which implies that their bank payments were not matched (total_paid = 0). According to the SPEC.md detailed calculations, M012 and M015 should have an owed amount of 0 (they paid their full fee). M013 and M014 are correct (M013 owes 120, M014 owes 20). This indicates that the payment matching logic is failing for most single-member payments, likely due to insufficient handling of name variations (e.g., "Claudia Mueller" vs "Claudia Müller", "Hr. Weber" vs "Urs Weber") or missing logic for other members.
**Expected:** Payments for M012, M015, M016, M017, M020, M022 should be matched correctly, resulting in `amount_owed` of 0 for these members (assuming they paid their full fee as per SPEC). The `owed.csv` should only contain M013 (120.00) and M014 (20.00) if all other members paid their fees.
**Hint:**
- Review the sender name matching logic in `match_payments`.
- Implement normalization for umlauts (e.g., "Mueller" -> "Müller").
- Implement title stripping (e.g., "Hr." -> ignore, match "Weber" to "Urs Weber").
- Check the `bank.csv` file to identify the reference/sender strings for M016, M017, M020, and M022 and ensure the matching logic captures them.
- Ensure that the matching priority (ID > Family > Name) is applied correctly.

## 2. Verify `write_owed_csv` Implementation

**Owner:** dev-a
**File:** `kasse/storage.py`
**Function:** `write_owed_csv`
**Problem:** The interface test reports `write_owed_csv` as a stub, but `run.sh` successfully produces `owed.csv`. This suggests the function is implemented in `storage.py` but the interface test might be outdated or checking for a specific exception that isn't raised. However, since the file is produced, the main issue is the content. Ensure the function correctly writes the CSV with `member_id` and `amount` (rounded to 2 decimal places) for members with `amount > 0`, and uses atomic write (temp file then rename).
**Expected:** `owed.csv` should be written atomically with correct formatting.
**Hint:** Check if `write_owed_csv` is actually implemented. If it is, ensure it filters out members with `amount <= 0` and rounds the amount to 2 decimal places. If it is a stub, implement it according to the design (atomic write).

## 3. Check Reminder Generation

**Owner:** dev-c
**File:** `kasse/reminders.py`
**Function:** `generate_reminders`
**Problem:** Reminder files are generated for M012, M015, M016, M017, M020, M022. If these members should have an owed amount of 0 (after fixing matching), they should not have reminder files.
**Expected:** No reminder files for members with `amount_owed <= 0`.
**Hint:** Once `match_payments` is fixed, the balances will be correct, and `generate_reminders` should only generate reminders for members with `amount_owed > 0`. Verify that `generate_reminders` correctly checks the balance.

## 4. Verify Summary Report

**Owner:** dev-c
**File:** `kasse/report.py`
**Function:** `generate_summary`
**Problem:** The summary report should reflect the correct matched/unmatched payments and balances.
**Expected:** Summary should show correct totals.
**Hint:** Ensure `generate_summary` uses the correct `payment_map` and `balances` from the fixed matching and balance computation.

---
**Note:** The primary blocker is the incorrect `owed.csv` content due to failed payment matching. Fixing Task 1 should resolve the content issues. Tasks 2-4 are verification steps.
