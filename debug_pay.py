import csv
import re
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

def normalize_name(name):
    name = name.lower().strip()
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    return name

def get_name_parts(name):
    name = name.lower().strip()
    name = re.sub(r'^(?:hr\.?|fr\.?|dr\.?|prof\.?|herr\.?|frau\.?|sehr\.?)\s*', '', name)
    name = re.sub(r'^[a-z]\.\s*', '', name)
    name = name.strip()
    parts = name.split()
    return [p for p in parts if p and p != '.']

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

# Check each payment
for p in payments:
    ref = p['reference']
    sender = p['sender']
    print(f"\nPayment: {p['amount']} from '{sender}' - '{ref}'")
    
    # Check for M016 - Mia Weber (regular, fee 120)
    # Check for M014 - Fabienne Schmid (student, fee 80)
    
    # Check if reference contains member IDs
    match = re.search(r'M(\d+)', ref)
    if match:
        mid = 'M' + match.group(1).zfill(3)
        print(f"  -> Contains member ID: {mid}")
    
    # Check for family names
    m = re.search(r'\bfamilie\s+(\w+)', ref, re.IGNORECASE)
    if m:
        print(f"  -> Contains family name: {m.group(1)}")
    
    # Check for family IDs
    m = re.search(r'(F\d+)', ref)
    if m:
        print(f"  -> Contains family ID: {m.group(1)}")
    
    # Check sender parts
    sender_parts = get_name_parts(sender)
    print(f"  -> Sender parts: {sender_parts}")
    
    # Check for name matches
    for member in members:
        m_parts = get_name_parts(member['name'])
        normalized_sender = [normalize_name(p) for p in sender_parts]
        normalized_m = [normalize_name(p) for p in m_parts]
        
        # Check last name match
        if len(sender_parts) >= 1 and len(m_parts) >= 1:
            if normalized_sender[-1] == normalized_m[-1]:
                print(f"  -> Last name match: {member['member_id']} ({member['name']})")
