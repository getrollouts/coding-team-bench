
import csv
from datetime import datetime, date

CURRENT_YEAR = 2026

# Load members
members = []
with open('examples/members.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        members.append(row)

# Load bank
payments = []
with open('examples/bank.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        payments.append(row)

# Let's print out each member's details and expected fee
print("=== MEMBER DETAILS ===")
for m in members:
    birth = datetime.strptime(m['birth_date'], '%Y-%m-%d').date()
    joined = datetime.strptime(m['joined'], '%Y-%m-%d').date()
    
    # Age
    if date(CURRENT_YEAR, birth.month, birth.day) > date(CURRENT_YEAR, 1, 1):
        age = CURRENT_YEAR - birth.year - 1
    else:
        age = CURRENT_YEAR - birth.year
    
    # Fee calculation
    status = m['status'].strip()
    if status == 'honorary':
        fee = 0
    elif status == 'student':
        base = 80
    elif status == 'pensioner':
        base = 80
    elif age < 18:
        base = 60
    else:
        base = 120
    
    # Half fee if joined after June 30
    joined_after_june = joined.month > 6 or (joined.month == 6 and joined.day > 20)
    if joined_after_june:
        fee = base / 2
    else:
        fee = base
    
    print(f"{m['member_id']}: {m['name']}, age={age}, status={status}, joined={m['joined']}, family={m['family_id']}, fee={fee}")

print("\n=== BANK PAYMENTS ===")
for p in payments:
    print(f"{p['date']}: {p['amount']} from {p['sender']} - {p['reference']}")
