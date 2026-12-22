import csv
from datetime import datetime
from collections import defaultdict
import re

def calculate_age(birth_date_str, year=2026):
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
    jan1 = datetime(year, 1, 1)
    age = jan1.year - birth_date.year
    if (jan1.month, jan1.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def normalize_name(name):
    if not name:
        return ''
    name = name.lower().strip()
    name = re.sub(r'^(hr|fr|fra|mr|mrs|ms|miss|dr|prof|herr|frau|sir)\.?\s*', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name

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

print("=== F03 members ===")
for mid in families.get('F03', []):
    print(f"  {mid}: fee={member_fees[mid]['fee']:.2f}")

# Load payments
payments = []
with open('examples/bank.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        row['amount'] = float(row['amount'])
        payments.append(row)

member_payments = defaultdict(float)

def extract_member_id(reference):
    if not reference:
        return None
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None

def extract_family_name(reference):
    if not reference:
        return None
    ref_lower = reference.lower()
    match = re.search(r'(?:familie|family)\s+([a-z\u00e0-\u00ff]+)', ref_lower)
    if match:
        return normalize_name(match.group(1))
    return None

for p in payments:
    ref = p.get('reference', '')
    sender = p.get('sender', '')
    
    member_id = extract_member_id(ref)
    if member_id and member_id in member_fees:
        member_payments[member_id] += p['amount']
        print(f"MATCH by ID: {p['amount']:.2f} -> {member_id} (ref={ref})")
        continue
    
    family_name = extract_family_name(ref)
    if family_name:
        for m in members:
            if m.get('family_id'):
                name_norm = normalize_name(m['name'])
                if name_norm.startswith(family_name) or family_name in name_norm:
                    fid = m['family_id']
                    if fid == 'F03':
                        print(f"MATCH by family F03: {p['amount']:.2f} (ref={ref})")
                        total_fee = sum(member_fees[mid]['fee'] for mid in families[fid])
                        for mid in families[fid]:
                            proportion = member_fees[mid]['fee'] / total_fee
                            member_payments[mid] += p['amount'] * proportion
                    break
        continue
    
    sender_normalized = normalize_name(sender)
    matched = False
    for m in members:
        member_name_normalized = normalize_name(m['name'])
        member_parts = member_name_normalized.split()
        sender_parts = sender_normalized.split()
        for sp in sender_parts:
            for mp in member_parts:
                if len(sp) > 2 and sp in mp:
                    member_payments[m['member_id']] += p['amount']
                    if m['member_id'] in ['M020', 'M021', 'M022']:
                        print(f"MATCH by name: {p['amount']:.2f} -> {m['member_id']} (sender={sender})")
                    matched = True
                    break
            if matched:
                break
        if matched:
            break
    
    if not matched:
        print(f"NO MATCH: {p['amount']:.2f} from {sender} (ref={ref})")

print("\n=== F03 Results ===")
for mid in ['M020', 'M021', 'M022']:
    paid = member_payments.get(mid, 0)
    owed = member_fees[mid]['fee'] - paid
    print(f"  {mid}: fee={member_fees[mid]['fee']:.2f}, paid={paid:.2f}, owed={owed:.2f}")
