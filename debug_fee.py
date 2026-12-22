import csv
from datetime import datetime
from collections import defaultdict

def read_members(path):
    members = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row:
                row[k] = row[k].strip()
            members.append(row)
    return members

members = read_members('examples/members.csv')

# Check all members' fees with current logic
print("=== Current fee calculation ===")
for m in members:
    status = m['status']
    birth = datetime.strptime(m['birth_date'], '%Y-%m-%d')
    age = 2026 - birth.year
    
    if status == 'honorary':
        fee = 0
    elif status == 'student':
        if age < 18:
            fee = 60
        else:
            fee = 80
    elif status == 'pensioner':
        fee = 80
    elif status == 'regular':
        if age < 18:
            fee = 60
        else:
            fee = 120
    else:
        fee = 120
    
    print(f"{m['member_id']}: {m['name']}, status={status}, age={age}, fee={fee}")

print("\n=== If student fee is 60 for all ===")
for m in members:
    status = m['status']
    birth = datetime.strptime(m['birth_date'], '%Y-%m-%d')
    age = 2026 - birth.year
    
    if status == 'honorary':
        fee = 0
    elif status == 'student':
        fee = 60  # Changed: all students pay 60
    elif status == 'pensioner':
        fee = 80
    elif status == 'regular':
        if age < 18:
            fee = 60
        else:
            fee = 120
    else:
        fee = 120
    
    print(f"{m['member_id']}: {m['name']}, status={status}, age={age}, fee={fee}")
