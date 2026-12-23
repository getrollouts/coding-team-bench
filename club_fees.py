#!/usr/bin/env python3
"""Club fee calculator"""
import sys, csv, re, unicodedata
from datetime import datetime
from collections import defaultdict

def parse_members(fp):
    members = []
    with open(fp, 'r', newline='') as f:
        for row in csv.DictReader(f):
            members.append({k: row[k].strip() for k in row})
    return members

def parse_bank(fp):
    payments = []
    with open(fp, 'r', newline='') as f:
        for row in csv.DictReader(f):
            payments.append({'date': row['date'].strip(), 'amount': float(row['amount'].strip()),
                             'sender': row['sender'].strip(), 'reference': row['reference'].strip()})
    return payments

def calc_age(bd, yr=2026):
    b = datetime.strptime(bd, '%Y-%m-%d')
    if (b.month, b.day) <= (1, 1): return yr - b.year
    return yr - 1 - b.year

def calc_fee(m, yr=2026):
    s = m['status']
    if s == 'honorary': return 0.0
    age = calc_age(m['birth_date'], yr)
    if s == 'student': bf = 80.0
    elif s == 'pensioner': bf = 80.0
    elif age < 18: bf = 60.0
    else: bf = 120.0
    j = datetime.strptime(m['joined'], '%Y-%m-%d')
    if j.month > 6 or (j.month == 6 and j.day > 30): bf /= 2.0
    return bf

def norm_name(n):
    n = n.lower().strip()
    n = re.sub(r'\bae\b', 'a', n)
    n = re.sub(r'\boe\b', 'o', n)
    n = re.sub(r'\buie\b', 'u', n)
    n = re.sub(r'\bAe\b', 'A', n)
    n = re.sub(r'\bOe\b', 'O', n)
    n = re.sub(r'\bUe\b', 'U', n)
    n = re.sub(r'([a-z])ae([a-z])', r'\1a\2', n)
    n = re.sub(r'([a-z])oe([a-z])', r'\1o\2', n)
    n = re.sub(r'([a-z])ue([a-z])', r'\1u\2', n)
    n = re.sub(r'([A-Z])Ae([A-Z])', r'\1A\2', n)
    n = re.sub(r'([A-Z])Oe([A-Z])', r'\1O\2', n)
    n = re.sub(r'([A-Z])Ue([A-Z])', r'\1U\2', n)
    n = unicodedata.normalize('NFD', n)
    n = ''.join(c for c in n if unicodedata.category(c) != 'Mn')
    n = re.sub(r'\b(hr|frau|dr|mr|ms|mrs|msr|s|se)\.?\b', '', n)
    n = re.sub(r'\.', '', n)
    n = re.sub(r'\s+', ' ', n).strip()
    return n

def get_mid(ref):
    m = re.search(r'\bM\d{3}\b', ref, re.IGNORECASE)
    return m.group(0).upper() if m else None

def get_fam_name(ref):
    ref = ref.lower()
    m = re.search(r'familie\s+(\w+)', ref)
    if m: return m.group(1).lower()
    m = re.search(r'family\s+(\w+)', ref)
    if m: return m.group(1).lower()
    return None

def has_familie_kw(ref):
    return bool(re.search(r'\bfamilie\b|\bfamily\b', ref.lower()))

def find_fam_by_name(families, fn):
    for fid, members in families.items():
        for m in members:
            if fn in norm_name(m['name']): return fid
    return None

def find_fam_by_sender(sender, families):
    ns = norm_name(sender)
    for fid, members in families.items():
        for m in members:
            nn = norm_name(m['name'])
            if ns == nn: return fid
            sp = ns.split()
            np2 = nn.split()
            if len(sp) >= 2 and len(np2) >= 2 and set(sp) == set(np2): return fid
            if len(sp) >= 1 and len(np2) >= 2 and sp[-1] == np2[-1]: return fid
    return None

def match_pay(pay, mids, families):
    ref = pay['reference']
    sender = pay['sender']
    mid = get_mid(ref)
    if mid and mid in mids: return ('member', mid)
    fn = get_fam_name(ref)
    if fn:
        fid = find_fam_by_name(families, fn)
        if fid: return ('family', fid)
    if has_familie_kw(ref):
        fid = find_fam_by_sender(sender, families)
        if fid: return ('family', fid)
    ns = norm_name(sender)
    sc = re.sub(r'\s+', ' ', ns).strip()
    for m in mids.values():
        nn = norm_name(m['name'])
        if sc == nn: return ('member', m['member_id'])
        sp = sc.split()
        np2 = nn.split()
        if len(sp) >= 2 and len(np2) >= 2:
            matches = sum(1 for x in sp if x in np2)
            if matches >= max(2, len(sp)-1): return ('member', m['member_id'])
            # Also allow if all but one sender word matches (handles single-letter initials)
            non_single = [x for x in sp if len(x) > 1]
            if len(non_single) >= 1:
                matches2 = sum(1 for x in non_single if x in np2)
                if matches2 == len(non_single) and len(np2) >= 2:
                    return ('member', m['member_id'])
        if len(sp) == 1 and len(np2) >= 1:
            if sp[0] in np2: return ('member', m['member_id'])
    return None

def process(members, payments):
    mids = {m['member_id']: m for m in members}
    families = defaultdict(list)
    for m in members:
        if m['family_id']: families[m['family_id']].append(m)
    ifees = {m['member_id']: calc_fee(m) for m in members}
    fcaps = {}
    for fid, fm in families.items():
        fcaps[fid] = min(sum(ifees[m['member_id']] for m in fm), 260.0)
    cfees = {}
    for m in members:
        mid = m['member_id']
        if m['family_id'] and m['family_id'] in families:
            fi = m['family_id']
            ti = sum(ifees[x['member_id']] for x in families[fi])
            cfees[mid] = ifees[mid] * (fcaps[fi] / ti) if ti > 0 else 0.0
        else:
            cfees[mid] = ifees[mid]
    owed = {m['member_id']: cfees[m['member_id']] for m in members}
    ipay = defaultdict(float)
    fpay = defaultdict(float)
    unmatched = []
    for p in payments:
        r = match_pay(p, mids, families)
        if r is None: unmatched.append(p); continue
        if r[0] == 'member': ipay[r[1]] += p['amount']
        else: fpay[r[1]] += p['amount']
    for mid, pay in ipay.items(): owed[mid] = max(0.0, owed[mid] - pay)
    for fid, tfp in fpay.items():
        if fid not in families: continue
        fc = fcaps[fid]
        if fc <= 0: continue
        for m in families[fid]:
            mid = m['member_id']
            owed[mid] = max(0.0, owed[mid] - tfp * (cfees[mid] / fc))
    for mid in owed: owed[mid] = round(owed[mid], 2)
    return owed, unmatched

def write_owed(owed, path):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            if owed[mid] > 0: w.writerow([mid, owed[mid]])

def main():
    if len(sys.argv) != 4:
        print('Usage: python3 club_fees.py <members.csv> <bank.csv> <output_dir>', file=sys.stderr)
        sys.exit(1)
    members = parse_members(sys.argv[1])
    payments = parse_bank(sys.argv[2])
    owed, unmatched = process(members, payments)
    write_owed(owed, sys.argv[3] + '/owed.csv')
    print(f'Processed {len(members)} members, {len(payments)} payments')
    print(f'Unmatched: {len(unmatched)}')
    print(f'Owed: {sum(1 for v in owed.values() if v > 0)}')

if __name__ == '__main__':
    main()
