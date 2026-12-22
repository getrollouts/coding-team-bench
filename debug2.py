import csv
import re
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

def find_member_by_id(reference, members):
    match = re.search(r'M(\d+)', reference)
    if match:
        member_id = 'M' + match.group(1).zfill(3)
        for m in members:
            if m['member_id'] == member_id:
                return [m]
    return []

def find_member_by_family(reference, members):
    match = re.search(r'familie\s+(\w+)', reference, re.IGNORECASE)
    if match:
        family_name = match.group(1).lower()
        family_members = []
        for m in members:
            if m['family_id']:
                m_parts = get_name_parts(m['name'])
                for part in m_parts:
                    if normalize_name(part) == normalize_name(family_name):
                        family_members.append(m)
                        break
        return family_members
    return []

def find_member_by_name(sender, reference, members):
    sender_parts = get_name_parts(sender)
    ref_parts = get_name_parts(reference)
    all_parts = sender_parts + ref_parts
    sender_has_initial = len(sender_parts) >= 1 and re.match(r'^[a-z]\.\s*$', sender_parts[0].lower()) is not None
    initial_char = None
    if sender_has_initial:
        for part in sender_parts:
            if re.match(r'^[a-z]\.\s*$', part.lower()):
                initial_char = part.lower().rstrip('.')
                break
    normalized_all = [normalize_name(p) for p in all_parts]
    candidates = []

    if sender_has_initial and initial_char:
        if len(sender_parts) >= 1:
            last_name_normalized = normalize_name(sender_parts[-1])
            for m in members:
                m_parts = get_name_parts(m['name'])
                if len(m_parts) >= 2:
                    if normalize_name(m_parts[-1]) == last_name_normalized:
                        if m_parts[0] and m_parts[0][0].lower() == initial_char.lower():
                            candidates.append(m)
                            break

    if not candidates:
        for m in members:
            m_parts = get_name_parts(m['name'])
            normalized_m_parts = [normalize_name(p) for p in m_parts]
            matches = 0
            for nmp in normalized_m_parts:
                if nmp in normalized_all:
                    matches += 1
            if matches >= 2:
                candidates.append(m)
            elif matches == 1 and len(m_parts) == 1:
                candidates.append(m)
            elif sender_has_initial and initial_char and matches == 1:
                for mp in m_parts:
                    if normalize_name(mp) in normalized_all:
                        if mp and mp[0].lower() == initial_char.lower():
                            candidates.append(m)
                            break
    return candidates

def match_payment(payment, members):
    ref = payment['reference']
    sender = payment['sender']
    by_id = find_member_by_id(ref, members)
    if by_id:
        return by_id
    by_family = find_member_by_family(ref, members)
    if by_family and len(by_family) > 1:
        return by_family
    by_name = find_member_by_name(sender, ref, members)
    if by_name:
        return by_name
    ref_lower = ref.lower()
    for m in members:
        m_parts = get_name_parts(m['name'])
        for part in m_parts:
            part_lower = part.lower()
            if len(part_lower) >= 3 and part_lower in ref_lower:
                candidates = []
                for mm in members:
                    mm_parts = get_name_parts(mm['name'])
                    for mm_part in mm_parts:
                        if normalize_name(mm_part) == normalize_name(part):
                            candidates.append(mm)
                            break
                if candidates:
                    return candidates
    return []

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

print("=== Matching each payment ===")
for p in payments:
    matched = match_payment(p, members)
    if matched:
        ids = [m['member_id'] for m in matched]
        print(f'Payment {p["amount"]} from {p["sender"]}, ref={p["reference"]} -> matched: {ids}')
    else:
        print(f'Payment {p["amount"]} from {p["sender"]}, ref={p["reference"]} -> NO MATCH')

print()
print("=== Checking M014 specifically ===")
payment_m014 = None
for p in payments:
    if 'M014' in p['reference']:
        payment_m014 = p
        break

if payment_m014:
    print(f'Payment: {payment_m014}')
    # Check find_member_by_id
    ref = payment_m014['reference']
    print(f'Reference: {ref}')
    match = re.search(r'M(\d+)', ref)
    if match:
        member_id = 'M' + match.group(1).zfill(3)
        print(f'Found member_id in reference: {member_id}')
    by_id = find_member_by_id(ref, members)
    print(f'find_member_by_id result: {by_id}')
