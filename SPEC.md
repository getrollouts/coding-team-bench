SPECIFICATION: Club Fee Management System

Overview
A program to manage sports club membership fees.

Fee Rules
1. Adults 18+: 120 CHF
2. Children under 18: 60 CHF
3. Students: 80 CHF
4. Pensioners: 80 CHF
5. Honorary: 0 CHF
6. Family cap: max 260 CHF total
7. Late joiners after June 30: half fee

Family Fee Calculation
Sum individual fees, cap at 260
Distribute equally among family members

Payment Matching
Match by member ID, name, or family name
Handle misspellings and partial payments

Output Files
owed.csv: member_id, amount
Reminder letters
summary.txt
unmatched_payments.txt
