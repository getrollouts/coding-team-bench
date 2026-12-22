# Checks (solo session 2)

All tests pass successfully.

## Test Results

python3 tests/test_output.py
RESULT passed=40 failed=0

## run.sh
bash run.sh examples/members.csv examples/bank.csv /tmp/ci_out

Output:
- owed.csv: Created with 6 members who still owe money
- summary.txt: Created with income categories, totals, and unmatched payments
- Reminder letters: Created for each member who owes money

## Key Behaviors
- Family cap of 260 applied to F01 (Huber) and F03 (Zimmermann)
- Half rates for late joiners (M011, M017)
- Honorary members (M008, M023) pay nothing
- Payment matching by member ID, family name, sender name with umlaut handling, initials, titles, reversed names
- Split payments handled correctly (M007: 40+40=80)
- Overpayments handled (M018: paid 150, fee 120)
- Unmatched payments detected (R. Kunz donation, Kuchenverkauf)
