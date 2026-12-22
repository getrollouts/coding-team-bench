import csv
from datetime import datetime
from collections import defaultdict

def calculate_age(birth_date_str, year=2026):
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
    jan1 = datetime(year, 1, 1)
    age = jan1.year - birth_date.year
    if (jan1.month, jan1.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

members = []
with open('examples/members.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        members.append(row)

print("=== Individual Fees ===")
families = defaultdict(list)
for m in members:
    status = m.get('status', 'regular').strip().lower()
    age = calculate_age(m['birth_date'])
    
    if status == 'honorary':
        fee = 0.0
    elif status == 'student':
        fee = 80.0
    elif status == 'pensioner':
        fee = 80.0
    elif status == 'regular' and age < 18:
        fee = 60.0
    else:
        fee = 120.0
    
    joined_date = datetime.strptime(m['joined'], '%Y-%m-%d')
    half = False
    if joined_date.year == 2026 and joined_date.month > 6:
        fee = fee / 2.0
        half = True
    
    print(f"{m['member_id']} {m['name']:20s} status={status:10s} age={age:3d} fee={fee:6.2f} joined={m['joined']} half={half} family={m.get('family_id', '')}")
    
    if m.get('family_id'):
        families[m['family_id']].append(m['member_id'])

print("\n=== Family Caps ===")
for fid, mids in families.items():
    total = 0
    for m in members:
        if m['member_id'] in mids:
            status = m.get('status', 'regular').strip().lower()
            age = calculate_age(m['birth_date'])
            if status == 'honorary':
                fee = 0.0
            elif status == 'student':
                fee = 80.0
            elif status == 'pensioner':
                fee = 80.0
            elif status == 'regular' and age < 18:
                fee = 60.0
            else:
                fee = 120.0
            joined_date = datetime.strptime(m['joined'], '%Y-%m-%d')
            if joined_date.year == 2026 and joined_date.month > 6:
                fee = fee / 2.0
            total += fee
    
    print(f"Family {fid}: members={mids}, total_fee={total:.2f}, cap=260, {'REDUCED' if total > 260 else 'OK'}")

print("\n=== Payments ===")
payments = []
with open('examples/bank.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        payments.append(row)

for p in payments:
    print(f"  {p['date']} {p['amount']:8.2f} from {p['sender']:30s} ref={p['reference']}")
