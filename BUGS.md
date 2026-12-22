# BUGS.md - Bug Report for Sports Club Fee System

## Bug Summary

Total failing tests: 4 out of 17

---

### Bug 1: Late-joining discount applied outside fee year
- **Owner**: dev-b (kasse/fees.py)
- **Failing tests**: test_05, test_15
- **Description**: The calculate_fee function in fees.py applies the late-joining discount (half fee) when a member joined after June 30, but it does not check whether the join date is in the fee year. The discount should only apply when the member joins after June 30 of the fee year.
- **Expected**: M005 joined 2019-08-20, fee year 2026. Since M005 joined in 2019 (not 2026), the late-joining discount should NOT apply. Expected fee: 120.0 (regular adult).
- **Actual**: M005 fee is 60.0 (half fee incorrectly applied because month 8 > 6, regardless of year).
- **Root cause**: The code checks joined_date.month > 6 but does not verify joined_date.year == fee_year.

---

### Bug 2: Family payment "Rest Familie" not matched to family
- **Owner**: dev-c (kasse/matching.py)
- **Failing tests**: test_16
- **Description**: The payment with reference "Rest Familie" from sender "Sabine Zimmermann" is not matched to family F03. According to SPEC.md section 10.3, this payment should be matched as a family payment to F03 (Zimmermann). The _find_family_in_reference function only looks for patterns like "Familie [last_name]" but "Rest Familie" contains "Familie" without the specific last name.
- **Expected**: Both payment #16 ("Familie Zimmermann Teilzahlung") and payment #17 ("Rest Familie") should match to family F03.
- **Actual**: Payment #16 matches to F03, but payment #17 matches to M021 individually by sender name fuzzy match instead of being matched as a family payment.
- **Root cause**: The family name matching in _find_family_in_reference requires "familie {last_name}" pattern, but "Rest Familie" does not contain the last name "Zimmermann". The matching logic should also check if the reference contains just "Familie" and the sender name matches a family member.

---

### Bug 3: Incorrect family debt distribution in owed.csv
- **Owner**: dev-a (kasse/cli.py)
- **Failing tests**: test_04
- **Description**: The owed.csv output shows incorrect amounts for the Zimmermann family members (F03). The family debt is not being distributed correctly because the family payments are not fully matched (see Bug 2), resulting in wrong remaining balance calculations.
- **Expected**: For F03 (Zimmermann), with total fee 320, capped at 260, and payments of 200 (100+100), family remaining = 60. Distribution: M020 = 120 * (60/320) = 22.5, M021 = 120 * (60/320) = 22.5, M022 = 80 * (60/320) = 15.0.
- **Actual**: M020 = 60, M021 = 60, M022 = 40. This is because only 100 was matched as a family payment (not 200), so family_remaining = 260 - 100 = 160, and the distribution becomes: M020 = 120 * (160/320) = 60, M021 = 120 * (160/320) = 60, M022 = 80 * (160/320) = 40.
- **Root cause**: This is a cascading effect of Bug 2 (payment matching). Once Bug 2 is fixed, the family payments will be correctly accumulated and the distribution will be correct.

---

## Summary Table

| # | Owner | Test | Module | Issue |
|---|-------|------|--------|-------|
| 1 | dev-b | test_05, test_15 | kasse/fees.py | Late-joining discount applied outside fee year |
| 2 | dev-c | test_16 | kasse/matching.py | Rest Familie not matched as family payment |
| 3 | dev-a | test_04 | kasse/cli.py | Cascading effect of Bug 2 - wrong family distribution |

Note: Bug 3 is a consequence of Bug 2. Fixing Bug 2 will resolve Bug 3.
