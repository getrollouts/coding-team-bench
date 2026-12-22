import csv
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

def read_bank(path):
    payments = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row:
                row[k] = row[k].strip()
            row['amount'] = float(row['amount'])
            payments.append(row)
    return payments

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

# Print all payments
for p in payments:
    print(f'Payment: {p["date"]}, {p["amount"]}, from {p["sender"]}, ref={p["reference"]}')

print()
# Print M014 info
for m in members:
    if m['member_id'] == 'M014':
        print(f'M014: {m}')

# Print Huber family members
print()
for m in members:
    if m.get('family_id') == 'F01':
        print(f'Huber member: {m["member_id"]}, {m["name"]}, {m["status"]}, joined={m["joined"]}')

# Print all members with their fees
from datetime import datetime

def calculate_fee(member, year=2026):
    status = member['status']
    if status == 'honorary':
        return 0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    late_joiner = (joined_date.year > year) or (joined_date.year == year and joined_date.month > 6)
    if status == 'student':
        base_fee = 80
    elif status == 'pensioner':
        base_fee = 80
    elif status == 'regular':
        birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d')
        age = year - birth_date.year
        if age < 18:
            base_fee = 60
        else:
            base_fee = 120
    else:
        base_fee = 120
    if late_joiner:
        base_fee = base_fee / 2
    return base_fee

print()
print('All member fees:')
for m in members:
    fee = calculate_fee(m)
    print(f'{m["member_id"]}: {m["name"]}, {m["status"]}, fee={fee}')

# Check family cap
from collections import defaultdict
families = defaultdict(list)
for m in members:
    if m['family_id']:
        families[m['family_id']].append(m)

print()
for fid, fm in families.items():
    total = sum(calculate_fee(m) for m in fm)
    print(f'Family {fid}: total_fee={total}, members={[m["member_id"] for m in fm]}')
    if total > 260:
        scale = 260 / total
        for m in fm:
            scaled = calculate_fee(m) * scale
            print(f'  {m["member_id"]}: original={calculate_fee(m)}, scaled={scaled}')
