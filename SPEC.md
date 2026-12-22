SPEC.md
========

Sports Club Fee Management System

INPUT FILES
- members.csv: member_id, name, birth_date, address, email, joined, family_id, status
- bank.csv: date, amount, sender, reference

FEE RULES
1. Regular adults 18 and older: 120
2. Children and teens under 18: 60
3. Students: 80
4. Pensioners: 80
5. Honorary members: 0
6. Family cap: 260 total per family
7. Late joining after June 30: half fee
8. Current year: 2026

PAYMENT MATCHING
- Match by member ID in reference field
- Match by family name in reference field
- Match by sender name to member name
- Handle partial and over payments

OUTPUT
- owed.csv with member_id and amount columns (only those who owe)
- Reminder letters as text files
- Yearly summary
- Unmatched payments log

DATA SAFETY
- Program must not lose data if interrupted
