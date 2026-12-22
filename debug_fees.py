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

member_fees = {}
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
    if joined_date.year == 2026 and joined_date.month > 6:
        fee = fee / 2.0
    
    member_fees[m['member_id']] = {
        'fee': fee,
        'family_id': m.get('family_id'),
        'name': m['name'],
        'status': status
    }
    
    if m.get('family_id'):
        families[m['family_id']].append(m['member_id'])

# Apply family cap
for fid, mids in families.items():
    total_fee = sum(member_fees[mid]['fee'] for mid in mids)
    if total_fee > 260:
        ratio = 260.0 / total_fee
        for mid in mids:
            member_fees[mid]['fee'] = member_fees[mid]['fee'] * ratio

print("=== All Fees ===")
for mid in sorted(member_fees.keys()):
    info = member_fees[mid]
    print(f"  {mid}: fee={info['fee']:.2f} family={info['family_id']} status={info['status']}")

print("\n=== Families ===")
for fid, mids in families.items():
    total = sum(member_fees[mid]['fee'] for mid in mids)
    print(f"  {fid}: {mids} total={total:.2f}")
