import csv
import sys
import os
import re
import unicodedata
from collections import defaultdict

CURRENT_YEAR = 2026

def parse_members(path):
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            m = {
                'member_id': row['member_id'].strip(),
                'name': row['name'].strip(),
                'birth_date': row['birth_date'].strip(),
                'address': row['address'].strip(),
                'email': row['email'].strip(),
                'joined': row['joined'].strip(),
                'family_id': row['family_id'].strip() if row['family_id'] else None,
                'status': row['status'].strip(),
            }
            members.append(m)
    return members

def parse_bank(path):
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            p = {
                'date': row['date'].strip(),
                'amount': float(row['amount'].strip()),
                'sender': row['sender'].strip(),
                'reference': row['reference'].strip(),
            }
            payments.append(p)
    return payments

def calc_fee(member):
    status = member['status']
    if status == 'honorary':
        return 0.0
    birth_year = int(member['birth_date'][:4])
    age = CURRENT_YEAR - birth_year
    if status == 'student':
        base = 80.0
    elif status == 'pensioner':
        base = 80.0
    elif age < 18:
        base = 60.0
    else:
        base = 120.0
    # Half-fee: only if joined after June of CURRENT_YEAR
    joined_parts = member['joined'].split('-')
    joined_year = int(joined_parts[0])
    joined_month = int(joined_parts[1])
    if joined_year == CURRENT_YEAR and joined_month >= 7:
        base = base / 2.0
    return base

def norm(name):
    name = name.lower().strip()
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'ae').replace('Ö', 'oe').replace('Ü', 'ue')
    name = name.replace('ß', 'ss')
    name = unicodedata.normalize('NFD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    return name

def name_similarity(a, b):
    a, b = norm(a), norm(b)
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.8
    set_a = set(a)
    set_b = set(b)
    if len(set_a) > 0 and len(set_b) > 0:
        overlap = len(set_a & set_b) / len(set_a | set_b)
        if overlap > 0.7:
            return 0.7
    return 0.0

def find_member_by_id_in_ref(ref, members_by_id):
    m = re.search(r'M(\d+)', ref)
    if m:
        mid = 'M' + m.group(1).zfill(3)
        if mid in members_by_id:
            return mid
    return None

def find_family_by_name(family_name, families, members_by_id):
    for fid, member_ids in families.items():
        for mid in member_ids:
            m = members_by_id[mid]
            if m['status'] == 'honorary':
                continue
            for part in norm(m['name']).split():
                if len(part) >= 3 and part == family_name:
                    return fid
    return None

def match_sender_to_member(sender, members_list):
    norm_sender = norm(sender)
    sender_parts = norm_sender.split()
    best_match = None
    best_score = 0
    for m in members_list:
        if m['status'] == 'honorary':
            continue
        norm_name = norm(m['name'])
        name_parts = norm_name.split()
        if norm_name == norm_sender:
            return m['member_id']
        if len(sender_parts) >= 2 and len(name_parts) >= 2:
            if len(sender_parts[0]) == 1 and sender_parts[0] in norm_name:
                sim = name_similarity(name_parts[-1], sender_parts[-1])
                if sim > 0.5 and (best_match is None or sim > best_score):
                    best_match = m['member_id']
                    best_score = sim
        if len(name_parts) >= 2 and len(sender_parts) >= 1:
            last_name = name_parts[-1]
            if len(last_name) >= 3:
                for sp in sender_parts:
                    if name_similarity(last_name, sp) > 0.5 and len(sp) >= 3:
                        sim = name_similarity(last_name, sp)
                        if best_match is None or sim > best_score:
                            best_match = m['member_id']
                            best_score = sim
                        break
    return best_match

def match_reference_to_member(ref, members_list):
    norm_ref = norm(ref)
    best_match = None
    best_score = 0
    for m in members_list:
        if m['status'] == 'honorary':
            continue
        norm_name = norm(m['name'])
        name_parts = norm_name.split()
        for part in name_parts:
            if len(part) >= 3 and part in norm_ref:
                if len(name_parts) >= 2 and part == name_parts[-1]:
                    if best_match is None or len(part) > best_score:
                        best_match = m['member_id']
                        best_score = len(part)
                elif len(name_parts) == 1 and len(part) >= 5:
                    if best_match is None or len(part) > best_score:
                        best_match = m['member_id']
                        best_score = len(part)
    return best_match

def process_fees(members_path, bank_path, output_dir):
    members = parse_members(members_path)
    payments = parse_bank(bank_path)
    members_by_id = {m['member_id']: m for m in members}
    
    individual_fees = {}
    for m in members:
        individual_fees[m['member_id']] = calc_fee(m)
    
    families = defaultdict(list)
    for m in members:
        if m['family_id']:
            families[m['family_id']].append(m['member_id'])
    
    family_caps = {}
    for fid, mids in families.items():
        fees = [individual_fees[mid] for mid in mids]
        total = sum(fees)
        family_caps[fid] = (total, min(total, 260.0))
    
    member_shares = {}
    for m in members:
        mid = m['member_id']
        if m['family_id']:
            total, cap = family_caps[m['family_id']]
            member_shares[mid] = (individual_fees[mid] / total) * cap if total > 0 else 0.0
        else:
            member_shares[mid] = individual_fees[mid]
    
    member_payments = defaultdict(float)
    family_payments = defaultdict(float)
    
    for payment in payments:
        ref = payment['reference']
        sender = payment['sender']
        matched = False
        
        # Priority 1: Member ID in reference
        mid = find_member_by_id_in_ref(ref, members_by_id)
        if mid:
            member_payments[mid] += payment['amount']
            matched = True
        
        if not matched:
            # Priority 2: Family payment in reference
            fam_match = re.search(r'(?:familie|fam\.)\s+(\w+)', ref, re.IGNORECASE)
            if fam_match:
                fam_name = norm(fam_match.group(1))
                fid = find_family_by_name(fam_name, families, members_by_id)
                if fid:
                    family_payments[fid] += payment['amount']
                    matched = True
        
        if not matched:
            # Priority 3: Name matching (sender name -> member)
            matched_id = match_sender_to_member(sender, members)
            if matched_id:
                member_payments[matched_id] += payment['amount']
                matched = True
        
        if not matched:
            # Priority 4: Reference text matching
            matched_id = match_reference_to_member(ref, members)
            if matched_id:
                member_payments[matched_id] += payment['amount']
                matched = True
    
    owed = {}
    for m in members:
        mid = m['member_id']
        if m['status'] == 'honorary':
            continue
        share = member_shares.get(mid, 0.0)
        if m['family_id']:
            fid = m['family_id']
            total, cap = family_caps[fid]
            fam_paid = family_payments.get(fid, 0.0)
            fam_share = (individual_fees[mid] / total) * fam_paid if total > 0 else 0
            total_paid = fam_share + member_payments.get(mid, 0.0)
        else:
            total_paid = member_payments.get(mid, 0.0)
        remaining = share - total_paid
        if remaining > 0.005:
            owed[mid] = round(remaining, 2)
    
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, 'owed.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, f"{owed[mid]:.2f}"])
    
    print(f"Wrote {len(owed)} members to {os.path.join(output_dir, 'owed.csv')}")
    return owed

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    process_fees(sys.argv[1], sys.argv[2], sys.argv[3])
