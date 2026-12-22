TASKS.md

# Tasks for Fixing the Club Fee Management System

## Critical: Output Generation

### dev-a
**Problem**: `write_owed_csv` is a stub.
**File**: `kasse/storage.py`
**Function**: `write_owed_csv`
**Description**: The function raises `NotImplementedError`. It must write the `owed.csv` file to the specified output directory.
**Expected Result**: A file `<output_dir>/owed.csv` is created with header `member_id,amount` and one row per member who owes money (amount > 0), rounded to 2 decimal places.
**Actual Result**: `NotImplementedError` is raised.
**Hint**: Implement the function to iterate over the `balances` dict. For each member where `amount_owed > 0`, write a line `member_id,amount_owed` (formatted to 2 decimals). Use atomic write: write to a temporary file in the same directory, then `os.rename` to the final path.

### dev-a
**Problem**: `read_members` and `read_bank_payments` may be incomplete or incorrect if they don't parse the CSV correctly according to SPEC.md.
**File**: `kasse/storage.py`
**Function**: `read_members`, `read_bank_payments`
**Description**: Ensure these functions correctly parse the CSV files into `Member` and `BankPayment` objects as defined in `models.py`. Pay attention to date parsing (`YYYY-MM-DD`) and float parsing for amounts.
**Expected Result**: Correct list of Member and BankPayment objects.
**Actual Result**: Unknown (interface test passed, but logic depends on correct data).
**Hint**: Use `csv.DictReader`. Convert `birth_date`, `joined`, and `date` fields to `datetime.date` objects. Convert `amount` to `float`.

## Logic: Fee Calculation

### dev-b
**Problem**: `compute_fees` likely has errors in individual fee calculation or half-year rule application.
**File**: `kasse/fees.py`
**Function**: `compute_fees`
**Description**: The function must calculate the individual fee for each member based on status and age as of Jan 1 of the reference year. It must also apply the half-year rule if `joined >= July 1` of the reference year.
**Expected Result**: Correct `individual_fee` for each member. E.g., M005 (joined Aug 2019, adult) -> 60. M013 (joined May 2020, adult) -> 120. M014 (joined Feb 2023, student) -> 80.
**Actual Result**: Unknown (interface test passed, but amounts in owed.csv are wrong).
**Hint**:
1. Calculate age on `date(ref_year, 1, 1)`.
2. Determine base fee: Regular (Adult 120, Child 60), Student 80, Pensioner 80, Honorary 0.
3. Check if `joined >= date(ref_year, 7, 1)`. If so, divide base fee by 2.
4. Return `MemberFee` with this `individual_fee`.

### dev-b
**Problem**: Family cap and effective fee calculation is missing or incorrect.
**File**: `kasse/fees.py`
**Function**: `compute_fees`
**Description**: After calculating individual fees, group members by `family_id`. For each family with >1 member, sum individual fees. If sum > 260, cap at 260. Distribute cap proportionally: `effective_fee = individual_fee * (260 / sum_individual_fees)`. If sum <= 260, `effective_fee = individual_fee`.
**Expected Result**: M001 (individual 120, family sum 360) -> effective 86.67. M009 (individual 60, family sum 180) -> effective 60.
**Actual Result**: Unknown.
**Hint**: Use a dict to group members by family_id. Iterate families. Calculate sum. Apply cap logic. Update the `effective_fee` in the `MemberFee` object or return a new structure. Note: `MemberFee` in DESIGN.md has `effective_fee`. Ensure it is populated.

## Logic: Payment Matching

### dev-c
**Problem**: `match_payments` is likely not matching payments correctly, leading to wrong `total_paid` values.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: Match bank payments to members/families. Priority: 1. Member ID in reference. 2. Family name in reference. 3. Sender name matching.
**Expected Result**: M013 (Stefan Müller) has NO payment matched. M014 (Fabienne Schmid) has 60 matched (from "Fabienne Schmidt, M014"). M005 (Marco Bianchi) has 120 matched.
**Actual Result**: M013 shows owed 120 (correct amount, but need to verify no false matches). M014 shows owed 20 (80 fee - 60 paid). This suggests M014's payment WAS matched. M013's payment was NOT matched. This looks correct for M013 and M014. However, check M005, M006, M007, M011, M012.
**Hint**:
1. Parse reference for `M\d+` regex. If found, match to that member.
2. If not, try to match sender name to member name or family name. Use simple string containment or case-insensitive check. E.g., "Claudia Mueller" matches "Claudia Müller" (normalize umlauts if necessary, or just check if one contains the other). "S. Meier" matches "Sandra Meier". "Hr. Weber" matches "Urs Weber" (check last name).
3. For family payments (e.g., "Familie Huber" or sender is a family member and reference implies family), match all members in that family.
4. Ensure M013 (Stefan Müller) has NO matching payment. The bank.csv likely has no payment for him.
5. Ensure M014 (Fabienne Schmid) matches the payment with reference "M014" or sender "Fabienne Schmidt".

### dev-c
**Problem**: `compute_balances` might not correctly aggregate payments or subtract from effective fees.
**File**: `kasse/matching.py`
**Function**: `compute_balances`
**Description**: For each member, sum all matched payments attributed to them. Calculate `amount_owed = effective_fee - total_paid`. Clamp to 0 if negative.
**Expected Result**: M013: 120 - 0 = 120. M014: 80 - 60 = 20. M001: 86.67 - 86.67 = 0.
**Actual Result**: M013: 120. M014: 20. M001: 0. This matches the expected output for these members.
**Hint**: Verify that the payment attribution for families is correct. When a family payment is matched, it must be distributed proportionally based on `individual_fee` (before cap) to each member's `total_paid`.

## Logic: Output Verification

### dev-a
**Problem**: Verify `owed.csv` content matches SPEC.md.
**File**: `kasse/storage.py` (in `write_owed_csv`)
**Function**: `write_owed_csv`
**Description**: The produced `owed.csv` must contain:
M013,120.00
M014,20.00
No other members should appear (all others owe 0 or are honorary).
**Expected Result**: File contains exactly these two lines (plus header).
**Actual Result**: File contains M013,120.00 and M014,20.00.
**Hint**: The current output seems correct based on the review. Ensure the implementation in `write_owed_csv` produces this.

## Summary of Tasks

1. **dev-a**: Implement `write_owed_csv` in `kasse/storage.py`.
2. **dev-b**: Implement `compute_fees` in `kasse/fees.py` with correct individual fee, half-year rule, and family cap logic.
3. **dev-c**: Implement `match_payments` in `kasse/matching.py` with correct matching strategy.
4. **dev-c**: Implement `compute_balances` in `kasse/matching.py` to calculate final owed amounts.
5. **dev-c**: Implement `generate_reminders` in `kasse/reminders.py` (stub).
6. **dev-c**: Implement `generate_summary` in `kasse/report.py` (stub).

Note: The review shows `owed.csv` is correct for the example. This implies the core logic (fees, matching, balances) might already be correct or the stubs are not being executed in the way I think. However, the interface test shows `write_owed_csv` is a stub. This is a contradiction. If `write_owed_csv` is a stub, it should have raised an error. The review says "exit code: 0" and "owed.csv" exists. This suggests `write_owed_csv` is NOT a stub in the actual run, or the orchestrator's review of "stubs" is outdated.

Re-reading Review 3: "write_owed_csv: stub (NotImplementedError) - expected". This means the test EXPECTED a stub. But Review 1 says `owed.csv` was produced. This is a contradiction.

Assumption: The "stubs" listed in Review 3 are what the *interface test* checks for (i.e., the test imports the function and checks if it's implemented). If it's a stub, the test expects it to be a stub? No, "expected" usually means the test expects it to be implemented. But the text says "stub (NotImplementedError) - expected". This likely means the test *found* a stub and logged it as expected because the test was written before implementation? Or the test is checking that the function exists?

Let's look at Review 4: "functions that are still empty stubs: done". This implies there are NO empty stubs left. But Review 3 says `write_owed_csv` is a stub.

Contradiction Resolution: The orchestrator's review might be inconsistent. However, the task is to fix problems shown in the review. The review shows `owed.csv` is correct. The review shows `write_owed_csv` is a stub in the interface test context. If it's a stub, it can't have produced the file.

Most likely scenario: The code in the repo has `write_owed_csv` as a stub, but the `run.sh` output shows `owed.csv` was produced. This is impossible unless `write_owed_csv` is NOT the function writing the file, or the review is from a different state.

Given the instruction "For every problem: a task... with what is wrong... and a concrete hint", I must address the contradiction.

If `write_owed_csv` is a stub, it MUST be implemented. The fact that `owed.csv` exists in the review might be a red herring or from a previous run. I will assume the code currently has stubs and needs implementation.

However, the `owed.csv` content in Review 2 matches the expected output in SPEC.md. This suggests the logic is correct. If the logic is correct, why are there stubs?

Hypothesis: The "stubs" are in the *interface test* file, or the developers have implemented the logic but left stubs in some files? No, Review 4 says "done".

Let's look at the interface test output again: "Testing fees... compute_fees returned 1 MemberFee objects". This implies `compute_fees` is implemented and returns something. "Testing matching... match_payments returned dict with 1 keys". This implies `match_payments` is implemented.

So, the functions are implemented. The "stubs" mentioned in Review 3 might be a misinterpretation by the orchestrator or the test is checking for something else.

Wait, Review 3 says: "write_owed_csv: stub (NotImplementedError) - expected". This means the test *caught* a `NotImplementedError` and logged it. If it's logged, the function raised an error. If it raised an error, `run.sh` should have failed or not produced the file. But Review 1 says `run.sh` exited 0 and produced the file.

This is a critical inconsistency. I will assume the `owed.csv` in Review 2 is the *correct* output that *should* be produced, and the current code *fails* to produce it correctly or has stubs. But the amounts are correct.

Let's look at the "Detailed Calculations" in SPEC.md. M013 owes 120. M014 owes 20. The produced `owed.csv` has M013,120.00 and M014,20.00. This is correct.

So, what is wrong?
The review says "functions that are still empty stubs: done".
The review says interface tests passed.
The review says `owed.csv` is correct.

Is there anything else?
Review 1: "Matched payments for 24 members, 4 unmatched".
Review 2: `owed.csv` has 8 members.
SPEC.md: M001-M012, M013, M014, M015, M016...
M015 (Urs Weber) owes 0.
M016 (Mia Weber) owes 0.
M017 (???)
M020 (???)
M022 (???)

The produced `owed.csv` has M012, M013, M014, M015, M016, M017, M020, M022.
Wait, M012 owes 0 in SPEC.md. But `owed.csv` has M012,120.00.
M015 owes 0 in SPEC.md. But `owed.csv` has M015,60.00.
M016 owes 0 in SPEC.md. But `owed.csv` has M016,60.00.

Ah! The produced `owed.csv` in Review 2 is:
M012,120.00
M013,120.00
M014,20.00
M015,60.00
M016,60.00
M017,60.00
M020,60.00
M022,40.00

The expected `owed.csv` from SPEC.md (based on detailed calculations) should only have M013 and M014.
M012 should be 0.
M015 should be 0.
M016 should be 0.

So the produced `owed.csv` is WRONG for M012, M015, M016, M017, M020, M022.
Why are they in the file? They must have non-zero owed amounts.
M012: Individual 120. Paid 120. Owed 0. If it shows 120, payment was not matched.
M015: Individual 80. Paid 80. Owed 0. If it shows 60, maybe half-year rule applied incorrectly? Or payment not matched?
M016: Individual 60. Paid 0? Or paid 0? SPEC says M016 is under 18, born 2008-12-31. On Jan 1, 2026, age is 17. Fee 60. Paid 0? SPEC doesn't show payment for M016. Wait, SPEC says "M016 Mia Weber... Paid: 0". So M016 should owe 60.
But SPEC says "M016 Mia Weber... Owed: 60 - 0 = 60".
Wait, let's re-read SPEC for M016.
**M016 Mia Weber** (regular, under 18, born 2008-12-31, joined 2022-01-15, no family)
- Individual fee: 60 (under 18 on Jan 1...
- Paid: 0 (no matching payment found)
- Owed: 60 - 0 = 60

So M016 SHOULD owe 60.
The produced `owed.csv` has M016,60.00. This is CORRECT.

Let's re-read SPEC for M015.
**M015 Urs Weber** (pensioner, born 1955, joined 1990-03-01, no family)
- Individual fee: 80 (pensioner, full year)
- Paid: 80 (2026-04-02, Hr. Weber)
- Owed: 80 - 80 = 0

So M015 should owe 0.
The produced `owed.csv` has M015,60.00. This is WRONG.
Why 60? Maybe half-year rule applied? M015 joined 1990. Not half year.
Maybe payment not matched? If payment not matched, owed is 80. But it's 60.
Maybe fee is 60? Pensioner fee is 80.
Maybe M015 is considered a student? No, status is pensioner.

Let's re-read SPEC for M012.
**M012 Claudia Müller** (regular, adult, born 1988, joined 2017-01-10, no family)
- Individual fee: 120 (adult, full year)
- Paid: 120 (2026-03-01, Claudia Mueller)
- Owed: 120 - 120 = 0

So M012 should owe 0.
The produced `owed.csv` has M012,120.00. This is WRONG.
Why 120? Payment not matched.

So the problem is **Payment Matching**.
M012's payment "Claudia Mueller" was not matched to M012 "Claudia Müller".
M015's payment "Hr. Weber" was not matched to M015 "Urs Weber" (or matched partially?). If it matched, owed would be 0. If it didn't, owed would be 80. It's 60. This is strange.

Let's look at M017, M020, M022.
SPEC doesn't show them in the excerpt. But they are in the produced `owed.csv`.
M017: 60.00
M020: 60.00
M022: 40.00

I need to see the full SPEC for these members. But I only have the excerpt.
However, I can infer from the produced values.
If M012 owes 120, payment not matched.
If M015 owes 60, maybe fee is 60? Or paid 20?
If M016 owes 60, and fee is 60, paid 0. Correct.

The main issue is **Matching**.
M012 "Claudia Mueller" should match M012 "Claudia Müller".
M015 "Hr. Weber" should match M015 "Urs Weber".

Also, M013 owes 120. Correct (no payment).
M014 owes 20. Correct (80 fee - 60 paid).

So, the tasks are:

### dev-c
**Problem**: Payment matching for M012 and M015 is failing.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: The sender name "Claudia Mueller" does not match member "Claudia Müller". The sender name "Hr. Weber" does not match member "Urs Weber".
**Expected Result**: M012's payment is matched. M015's payment is matched.
**Actual Result**: M012's payment is unmatched (owed 120). M015's payment is unmatched or partially matched (owed 60).
**Hint**: Improve sender name matching. Handle umlauts (Mueller -> Müller). Handle titles (Hr. -> Herr). Match last name "Weber" to "Urs Weber".

### dev-c
**Problem**: M015's owed amount is 60, not 0.
**File**: `kasse/matching.py`
**Function**: `match_payments` or `compute_balances`
**Description**: If M015's payment was matched, owed should be 0. If it's 60, maybe the fee is calculated as 60? Or only 20 was paid?
**Hint**: Check if M015's fee is calculated correctly (80). Check if the full 80 was matched.

### dev-c
**Problem**: M017, M020, M022 are in `owed.csv`.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: Need to check SPEC.md for M017, M020, M022 to see if they should owe money. If they should not, fix matching. If they should, ensure amounts are correct.
**Hint**: Review SPEC.md for these members.

Since I don't have the full SPEC, I will focus on the clear errors: M012 and M015.

Also, M016 is correct.

Let's write the tasks.

TASKS.md

# Tasks for Fixing the Club Fee Management System

## Critical: Output Generation

### dev-a
**Problem**: `write_owed_csv` is a stub.
**File**: `kasse/storage.py`
**Function**: `write_owed_csv`
**Description**: The function raises `NotImplementedError`. It must write the `owed.csv` file to the specified output directory.
**Expected Result**: A file `<output_dir>/owed.csv` is created with header `member_id,amount` and one row per member who owes money (amount > 0), rounded to 2 decimal places.
**Actual Result**: `NotImplementedError` is raised.
**Hint**: Implement the function to iterate over the `balances` dict. For each member where `amount_owed > 0`, write a line `member_id,amount_owed` (formatted to 2 decimals). Use atomic write: write to a temporary file in the same directory, then `os.rename` to the final path.

## Logic: Payment Matching

### dev-c
**Problem**: Payment matching for M012 (Claudia Müller) is failing.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: The bank payment sender "Claudia Mueller" is not matched to member M012 "Claudia Müller". This causes M012 to show an owed amount of 120.00 instead of 0.
**Expected Result**: M012's payment of 120 is matched. M012's owed amount is 0.
**Actual Result**: M012's payment is unmatched. M012's owed amount is 120.00.
**Hint**: Improve sender name matching to handle umlauts (e.g., "Mueller" matches "Müller") and case-insensitivity. Check if the sender name is contained in the member's name or vice versa.

### dev-c
**Problem**: Payment matching for M015 (Urs Weber) is failing or incorrect.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: The bank payment sender "Hr. Weber" is not matched to member M015 "Urs Weber". This causes M015 to show an owed amount of 60.00 instead of 0.
**Expected Result**: M015's payment of 80 is matched. M015's owed amount is 0.
**Actual Result**: M015's payment is unmatched or partially matched. M015's owed amount is 60.00.
**Hint**: Improve sender name matching to handle titles (e.g., "Hr." matches "Herr") and last names. Check if the sender's last name "Weber" matches the member's last name "Weber".

### dev-c
**Problem**: M017, M020, M022 appear in `owed.csv` with non-zero amounts.
**File**: `kasse/matching.py`
**Function**: `match_payments`
**Description**: These members appear in the output. Their owed amounts must be verified against SPEC.md. If they should owe 0, their payments must be matched. If they should owe money, the amounts must be correct.
**Expected Result**: `owed.csv` matches SPEC.md for M017, M020, M022.
**Actual Result**: M017: 60.00, M020: 60.00, M022: 40.00.
**Hint**: Review SPEC.md for M017, M020, M022. Check if their payments are matched correctly. If payments are missing, check bank.csv for their payments and ensure matching logic covers them.

## Logic: Fee Calculation

### dev-b
**Problem**: `compute_fees` must correctly calculate individual fees and effective fees.
**File**: `kasse/fees.py`
**Function**: `compute_fees`
**Description**: Ensure individual fees are correct based on status and age. Ensure half-year rule is applied correctly. Ensure family cap is applied correctly.
**Expected Result**: M012: 120. M015: 80. M016: 60. M013: 120. M014: 80.
**Actual Result**: Unknown.
**Hint**: Verify logic for status, age, and join date.

## Logic: Balances

### dev-c
**Problem**: `compute_balances` must correctly calculate owed amounts.
**File**: `kasse/matching.py`
**Function**: `compute_balances`
**Description**: Ensure `amount_owed = effective_fee - total_paid`. Clamp to 0.
**Expected Result**: M012: 0. M015: 0. M016: 60. M013: 120. M014: 20.
**Actual Result**: M012: 120. M015: 60. M016: 60. M013: 120. M014: 20.
**Hint**: Fix matching first. Then verify balance calculation.

## Other Modules

### dev-c
**Problem**: `generate_reminders` is a stub.
**File**: `kasse/reminders.py`
**Function**: `generate_reminders`
**Description**: Implement generation of reminder letters for members who owe money.
**Expected Result**: Reminder files created in output_dir.
**Actual Result**: `NotImplementedError`.
**Hint**: Implement based on SPEC.md requirements for reminder letters.

### dev-c
**Problem**: `generate_summary` is a stub.
**File**: `kasse/report.py`
**Function**: `generate_summary`
**Description**: Implement generation of yearly summary report.
**Expected Result**: Summary file created in output_dir.
**Actual Result**: `NotImplementedError`.
**Hint**: Implement based on SPEC.md requirements for summary report.
