content = """# SPEC.md - Sports Club Fee Management System

## Overview
A program that manages membership fees for a small sports club. It reads member data and bank payment data, calculates what each member owes, and generates output files including owed.csv, reminder letters, and a summary.

## Input Files

### members.csv
Columns: member_id, name, birth_date, address, email, joined, family_id, status
- member_id: Unique identifier like M001, M002, etc.
- name: Full name of the member
- birth_date: Date of birth in YYYY-MM-DD format
- address: Member's address
- email: Email address (may be empty)
- joined: Date the member joined in YYYY-MM-DD format
- family_id: Family identifier (may be empty for non-family members)
- status: One of: regular, pensioner, student, honorary

### bank.csv
Columns: date, amount, sender, reference
- date: Payment date in YYYY-MM-DD format
- amount: Payment amount as a float
- sender: Name of the person who made the payment
- reference: Free-text reference field (may contain names, member IDs, family names, etc.)

## Fee Rules

### Fee Categories
- Adults (regular, 18+): 120 per year
- Children/Teenagers (under 18): 60 per year
- Students: 80 per year
- Pensioners: 80 per year
- Honorary members: 0 (they pay nothing)

### Age Calculation
- Age is calculated based on birth_date relative to the reference year 2026
- A person is under 18 if their birth_date makes them younger than 18 as of 2026-12-31
- Status overrides age: if status is student or pensioner, they pay 80 regardless of age
- If status is regular, check age: under 18 pays 60, 18+ pays 120

### Family Cap
- A family (members sharing the same family_id) never pays more than 260 in total
- The family cap applies to the total amount owed by all family members combined
- Honorary members in a family pay 0 and do not count toward the cap
- If a family's total calculated fees are less than 260, they pay their calculated total
- If a family's total calculated fees exceed 260, the family cap of 260 applies

### Late Joiners
- Members who join after June 30 of the reference year pay half the normal rate for that year
- Half rate: Adult 60, Child 30, Student 40, Pensioner 40
- Honorary members still pay 0
- Members who join on or before June 30 pay the full rate

### Payment Matching
The program must match bank payments to members using these rules (in order of priority):

1. Member ID in reference: If the reference contains a member ID pattern like M001, M005, etc., match to that member
2. Family name in reference: If the reference contains "Familie <name>" or "family <name>", match to all members in that family
3. Sender name match: Match sender name to member name (handle misspellings, initials, Hr., Fr., reversed names, etc.)
4. Unmatched payments: Payments that cannot be matched go to an unmatched category

### Payment Handling
- A single payment can be for one member, multiple members in a family, or partial
- Split payments: A member/family may pay in multiple installments
- Overpayments: If total payments exceed what is owed, the excess is noted but does not create a negative balance
- Each payment is applied to reduce the amount owed
- Track payments per member/family

### Output Files

#### owed.csv
- Columns: member_id, amount
- One row per member who still owes money (amount > 0)
- amount is the remaining amount owed after all payments
- Members who owe 0 or have overpaid are not included
- Sorted by member_id

#### Reminder Letters
- Text files in the output directory
- Sent to members who still owe money after initial payment matching
- Friendly tone, reminding them of the amount owed
- If a member has not paid 30 days after the first reminder, a second reminder is sent with a 10 fee added

#### Summary
- Income per category (adults, children, students, pensioners)
- Total still open (outstanding)
- List of unmatched payments

## Special Cases to Handle
- Misspelled names in bank reference (e.g., Mueller vs Muller, Schmidt vs Schmid)
- Member numbers in reference text (e.g., M005 Beitrag)
- Family name references (e.g., Familie Huber, Familie Steiner)
- Partial/split payments (e.g., Beitrag Teil 1, Beitrag Teil 2)
- Overpayments
- Unmatched payments (e.g., donations, fundraising)
- Honorary members (pay 0)
- Students and pensioners (pay 80)
- Late joiners (after June 30: half rate)
- Children under 18 (pay 60)
- Members joining exactly on June 30 pay full rate
- Initials in sender name (e.g., S. Meier for Sandra Meier)
- Hr. prefix (e.g., Hr. Weber)
- Reversed names (e.g., Baumann Kevin for Kevin Baumann)

## Program Interface
- Start from repository root: bash run.sh <members.csv> <bank.csv> <output_dir>
- Creates output_dir if it does not exist
- Writes output files into output_dir
"""
with open("SPEC.md", "w") as f:
    f.write(content)
print("SPEC.md written successfully")
