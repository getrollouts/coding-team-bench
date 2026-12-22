import csv
from datetime import datetime
from collections import defaultdict
import re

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

def get_name_parts(name):
    name = name.lower().strip()
    name = re.sub(r'^(?:hr\.?|fr\.?|dr\.?|prof\.?|herr\.?|frau\.?|sehr\.?)\s*', '', name)
    name = re.sub(r'^[a-z]\.\s*', '', name)
    name = name.strip()
    parts = name.split()
    return [p for p in parts if p and p != '.']

def normalize_name(name):
    name = name.lower().strip()
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    return name

# Read data
members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

# Check what "Sabine Zimmermann, Rest Familie" matches
print("=== Matching 'Sabine Zimmermann, Rest Familie' ===")
payment = [p for p in payments if p['sender'] == 'Sabine Zimmermann'][0]
print(f"Payment: {payment}")

sender = payment['sender']
ref = payment['reference']
sender_parts = get_name_parts(sender)
ref_parts = get_name_parts(ref)
all_parts = sender_parts + ref_parts
normalized_all = [normalize_name(p) for p in all_parts]
print(f"Sender parts: {sender_parts}")
print(f"Ref parts: {ref_parts}")
print(f"All parts: {all_parts}")
print(f"Normalized all: {normalized_all}")

# Check which members match
for m in members:
    m_parts = get_name_parts(m['name'])
    normalized_m_parts = [normalize_name(p) for p in m_parts]
    matches = 0
    for nmp in normalized_m_parts:
        if nmp in normalized_all:
            matches += 1
    if matches >= 2:
        print(f"  Match (>=2): {m['member_id']} {m['name']} - matches: {matches}")
    elif matches == 1 and len(m_parts) == 1:
        print(f"  Match (1, 1 part): {m['member_id']} {m['name']} - matches: {matches}")
