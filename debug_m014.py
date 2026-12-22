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

def calculate_fee(member, year=2026):
    status = member['status']
    if status == 'honorary':
        return 0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    late_joiner = (joined_date.year == year and joined_date.month > 6)
    birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d')
    age = year - birth_date.year
    if status == 'student':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 80
    elif status == 'pensioner':
        base_fee = 80
    elif status == 'regular':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 120
    else:
        base_fee = 120
    if late_joiner:
        base_fee = base_fee / 2
    return base_fee

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

print("=== MEMBERS ===")
for m in members:
    fee = calculate_fee(m)
    print(f"{m['member_id']}: {m['name']}, status={m['status']}, birth={m['birth_date']}, joined={m['joined']}, family={m['family_id']}, fee={fee}")

print("\n=== PAYMENTS ===")
for p in payments:
    print(f"{p['date']}: {p['amount']} from {p['sender']} - {p['reference']}")

# Check M014 specifically
m014 = [m for m in members if m['member_id'] == 'M014'][0]
print(f"\n=== M014 ANALYSIS ===")
print(f"Name: {m014['name']}")
print(f"Status: {m014['status']}")
birth = datetime.strptime(m014['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
joined = datetime.strptime(m014['joined'], '%Y-%m-%d')
print(f"Late joiner (joined after June 30, 2026): {joined.year == 2026 and joined.month > 6}")
print(f"Fee: {calculate_fee(m014)}")

# Check M007
m007 = [m for m in members if m['member_id'] == 'M007'][0]
print(f"\n=== M007 ANALYSIS ===")
print(f"Name: {m007['name']}")
print(f"Status: {m007['status']}")
birth = datetime.strptime(m007['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
joined = datetime.strptime(m007['joined'], '%Y-%m-%d')
print(f"Late joiner: {joined.year == 2026 and joined.month > 6}")
print(f"Fee: {calculate_fee(m007)}")

# Check M019 (Kevin Baumann)
m019 = [m for m in members if m['member_id'] == 'M019'][0]
print(f"\n=== M019 ANALYSIS ===")
print(f"Name: {m019['name']}")
print(f"Status: {m019['status']}")
birth = datetime.strptime(m019['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
joined = datetime.strptime(m019['joined'], '%Y-%m-%d')
print(f"Joined date: {m019['joined']}")
print(f"Late joiner (joined after June 30, 2026): {joined.year == 2026 and joined.month > 6}")
print(f"Fee: {calculate_fee(m019)}")

# Check M017 (Daniel Graf)
m017 = [m for m in members if m['member_id'] == 'M017'][0]
print(f"\n=== M017 ANALYSIS ===")
print(f"Name: {m017['name']}")
print(f"Status: {m017['status']}")
birth = datetime.strptime(m017['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
joined = datetime.strptime(m017['joined'], '%Y-%m-%d')
print(f"Joined date: {m017['joined']}")
print(f"Late joiner: {joined.year == 2026 and joined.month > 6}")
print(f"Fee: {calculate_fee(m017)}")

# Check M011 (Beat Frei)
m011 = [m for m in members if m['member_id'] == 'M011'][0]
print(f"\n=== M011 ANALYSIS ===")
print(f"Name: {m011['name']}")
print(f"Status: {m011['status']}")
birth = datetime.strptime(m011['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
joined = datetime.strptime(m011['joined'], '%Y-%m-%d')
print(f"Joined date: {m011['joined']}")
print(f"Late joiner: {joined.year == 2026 and joined.month > 6}")
print(f"Fee: {calculate_fee(m011)}")

# Check M016 (Mia Weber)
m016 = [m for m in members if m['member_id'] == 'M016'][0]
print(f"\n=== M016 ANALYSIS ===")
print(f"Name: {m016['name']}")
print(f"Status: {m016['status']}")
birth = datetime.strptime(m016['birth_date'], '%Y-%m-%d')
print(f"Age in 2026: {2026 - birth.year}")
print(f"Late joiner: False (joined in 2022)")
print(f"Fee: {calculate_fee(m016)}")

# Check family cap for Huber
print("\n=== HUBER FAMILY ===")
huber_members = [m for m in members if m['family_id'] == 'F01']
for m in huber_members:
    print(f"  {m['member_id']}: {m['name']}, fee={calculate_fee(m)}")
total_fee = sum(calculate_fee(m) for m in huber_members)
print(f"  Total fee: {total_fee}")
print(f"  Family cap: 260")
print(f"  Scale: {260/total_fee if total_fee > 260 else 1}")

# Check Zimmermann family
print("\n=== ZIMMERMANN FAMILY ===")
zimmermann_members = [m for m in members if m['family_id'] == 'F03']
for m in zimmermann_members:
    print(f"  {m['member_id']}: {m['name']}, status={m['status']}, fee={calculate_fee(m)}")
total_fee = sum(calculate_fee(m) for m in zimmermann_members)
print(f"  Total fee: {total_fee}")
print(f"  Family cap: 260")
print(f"  Scale: {260/total_fee if total_fee > 260 else 1}")

# Check Steiner family
print("\n=== STEINER FAMILY ===")
steiner_members = [m for m in members if m['family_id'] == 'F02']
for m in steiner_members:
    print(f"  {m['member_id']}: {m['name']}, status={m['status']}, fee={calculate_fee(m)}")
total_fee = sum(calculate_fee(m) for m in steiner_members)
print(f"  Total fee: {total_fee}")
print(f"  Family cap: 260")
print(f"  Scale: {260/total_fee if total_fee > 260 else 1}")
