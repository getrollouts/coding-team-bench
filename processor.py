#!/usr/bin/env python3
"""Club Administration - Small Version (sections 1-4)"""
import csv
import json
import os
import sys
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


def round2(val):
    """Round a value to 2 decimal places, half up (R-01)."""
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def normalize_name(name):
    """R-11: Normalize a name for comparison."""
    import unicodedata
    s = name.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue')
    s = s.replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def levenshtein(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]


def parse_date(s):
    """Parse a date string YYYY-MM-DD."""
    if not s or s.strip() == '':
        return None
    parts = s.strip().split('-')
    return date(int(parts[0]), int(parts[1]), int(parts[2]))


def load_config(input_dir):
    """Load config.json."""
    path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(path):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_members(input_dir):
    """Load members.csv. Returns list of dicts."""
    path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(path):
        print("Error: members.csv not found", file=sys.stderr)
        sys.exit(2)
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_member_changes(input_dir):
    """Load member_changes.csv. Returns list of dicts, or empty list."""
    path = os.path.join(input_dir, 'member_changes.csv')
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_discounts(input_dir):
    """Load discounts.csv. Returns dict member_id -> {year: percent}."""
    path = os.path.join(input_dir, 'discounts.csv')
    if not os.path.exists(path):
        return {}
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id']
            if mid not in result:
                result[mid] = {}
            result[mid][int(row['year'])] = float(row['percent'])
    return result


VALID_FIELDS = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                'email', 'iban', 'family_id', 'status', 'joined', 'left'}


def apply_changes(members, changes, today):
    """R-10: Apply member changes. Returns (members, audit_records, rejected).
    
    For status changes, we keep a list of (change_date, new_status) tuples
    so we can determine the effective status on any given day.
    The final status (after all changes) is stored in the member's 'status' field.
    """
    members_lookup = {m['member_id']: m for m in members}
    
    # Filter changes: date <= today
    valid_changes = []
    for c in changes:
        cdate = parse_date(c['date'])
        if cdate is not None and cdate <= today:
            valid_changes.append(c)
    
    # Sort by date, then change_id
    valid_changes.sort(key=lambda c: (c['date'], c['change_id']))
    
    audit_records = []
    rejected = []
    
    for c in valid_changes:
        mid = c['member_id']
        field = c['field']
        new_value = c['new_value']
        change_id = c['change_id']
        cdate = c['date']
        
        if mid not in members_lookup:
            rejected.append({'change_id': change_id, 'member_id': mid, 'field': field, 'reason': 'unknown_member'})
            continue
        
        member = members_lookup[mid]
        old_value = member.get(field, '')
        
        if field == 'member_id':
            rejected.append({'change_id': change_id, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue
        
        if field not in VALID_FIELDS:
            rejected.append({'change_id': change_id, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue
        
        # Apply the change
        if field == 'status':
            # Store original status for fee computation
            if '_original_status' not in member:
                member['_original_status'] = old_value
            # Keep track of status changes for fee computation
            member.setdefault('_status_changes', [])
            member['_status_changes'].append((parse_date(cdate), new_value))
            # Also update the status field to the latest value
            member['status'] = new_value
        else:
            member[field] = new_value
        
        audit_records.append({
            'date': cdate,
            'change_id': change_id,
            'member_id': mid,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })
    
    return members, audit_records, rejected


def get_effective_status(member, d):
    """Get the effective status of a member on a given date.
    
    Uses the original status and applies status changes chronologically.
    A change on date X means the new status applies from date X onwards.
    """
    original_status = member.get('_original_status', member.get('status', ''))
    status_changes = member.get('_status_changes', [])
    effective_status = original_status
    for change_date, new_status in sorted(status_changes):
        if change_date <= d:
            effective_status = new_status
    return effective_status


def compute_fee_class_on_date(member, d):
    """R-20: Compute fee class for a member on a given date."""
    effective_status = get_effective_status(member, d)
    
    # Honorary
    if effective_status == 'honorary':
        return 'honorary'
    
    # Youth: younger than 18 on that day
    birth_date = parse_date(member.get('birth_date', ''))
    if birth_date:
        birthday_this_year = date(d.year, birth_date.month, birth_date.day)
        if birthday_this_year <= d:
            age = d.year - birth_date.year
        else:
            age = d.year - birth_date.year - 1
        if age < 18:
            return 'youth'
    
    # Student
    if effective_status == 'student':
        return 'student'
    
    # Pensioner
    if effective_status == 'pensioner':
        return 'pensioner'
    
    if birth_date:
        birthday_this_year = date(d.year, birth_date.month, birth_date.day)
        if birthday_this_year <= d:
            age = d.year - birth_date.year
        else:
            age = d.year - birth_date.year - 1
        if age >= 65:
            return 'pensioner'
    
    return 'adult'


def compute_fees(members, config, discounts):
    """R-20, R-21, R-22, R-23: Compute fees."""
    year = config['year']
    fee_rates = config['fees']
    family_cap = config['family_cap']
    
    member_fees = []
    for m in members:
        mid = m['member_id']
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        
        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)
        
        # Check H1
        fee_h1 = 0.0
        class_h1 = ''
        if joined is not None and joined <= h1_end:
            if left is None or left >= h1_start:
                # Find the first day of H1 on which the member is a member
                first_day_h1 = max(h1_start, joined)
                class_h1 = compute_fee_class_on_date(m, first_day_h1)
                if class_h1:
                    fee_h1 = fee_rates.get(class_h1, 0) / 2.0
        
        # Check H2
        fee_h2 = 0.0
        class_h2 = ''
        if joined is not None and joined <= h2_end:
            if left is None or left >= h2_start:
                first_day_h2 = max(h2_start, joined)
                class_h2 = compute_fee_class_on_date(m, first_day_h2)
                if class_h2:
                    fee_h2 = fee_rates.get(class_h2, 0) / 2.0
        
        # Skip members who owe nothing (unless honorary)
        eff_status = get_effective_status(m, date(year, 12, 31))
        if fee_h1 == 0.0 and fee_h2 == 0.0 and eff_status != 'honorary':
            continue
        
        # Apply discount (R-22)
        discount = 0.0
        if mid in discounts and year in discounts[mid]:
            pct = discounts[mid][year]
            total_fee = fee_h1 + fee_h2
            discount = round2(total_fee * pct / 100.0)
        
        member_fees.append({
            'member_id': mid,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': round2(fee_h1),
            'fee_h2': round2(fee_h2),
            'discount': discount,
            'family_reduction': 0.0,
            'fee': 0.0,
            '_birth_date': m.get('birth_date', ''),
            '_family_id': m.get('family_id', '')
        })
    
    # Family cap (R-23)
    families = defaultdict(list)
    single_members = []
    for mf in member_fees:
        fid = mf['_family_id']
        if fid:
            families[fid].append(mf)
        else:
            single_members.append(mf)
    
    for fid, members_in_family in families.items():
        total = sum(mf['fee_h1'] + mf['fee_h2'] - mf['discount'] for mf in members_in_family)
        
        if total > family_cap:
            # Sort: youngest first (latest birth date), then higher member_id first
            members_in_family.sort(key=lambda x: (x['_birth_date'], x['member_id']), reverse=True)
            
            remaining_reduction = round2(total - family_cap)
            
            for mf in members_in_family:
                if remaining_reduction <= 0:
                    break
                raw_fee = mf['fee_h1'] + mf['fee_h2'] - mf['discount']
                actual_reduction = round2(min(remaining_reduction, round2(raw_fee)))
                mf['family_reduction'] = round2(mf['family_reduction'] + actual_reduction)
                remaining_reduction = round2(remaining_reduction - actual_reduction)
        
        for mf in members_in_family:
            mf['fee'] = round2(mf['fee_h1'] + mf['fee_h2'] - mf['discount'] - mf['family_reduction'])
    
    for mf in single_members:
        mf['fee'] = round2(mf['fee_h1'] + mf['fee_h2'] - mf['discount'] - mf['family_reduction'])
    
    return member_fees


def write_members_current(members, output_dir):
    """F-01: Write members_current.csv."""
    path = os.path.join(output_dir, 'members_current.csv')
    fieldnames = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                  'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    
    sorted_members = sorted(members, key=lambda m: m['member_id'])
    
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fieldnames)
        for m in sorted_members:
            row = [m.get(field, '') for field in fieldnames]
            writer.writerow(row)


def find_duplicates(members):
    """R-12: Find probable duplicates."""
    duplicates = []
    n = len(members)
    
    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]
            
            id1 = m1['member_id']
            id2 = m2['member_id']
            if id1 > id2:
                id1, id2 = id2, id1
                m1, m2 = m2, m1
            
            reason = None
            
            # Check email (R-12a)
            email1 = (m1.get('email', '') or '').strip().lower()
            email2 = (m2.get('email', '') or '').strip().lower()
            if email1 and email1 == email2:
                reason = 'email'
            
            # Check name + birth date (R-12b)
            if reason is None:
                bd1 = m1.get('birth_date', '')
                bd2 = m2.get('birth_date', '')
                if bd1 and bd1 == bd2:
                    name1 = normalize_name(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                    name2 = normalize_name(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                    if levenshtein(name1, name2) <= 2:
                        reason = 'name_birth'
            
            if reason:
                duplicates.append((id1, id2, reason))
    
    duplicates.sort(key=lambda x: (x[0], x[1]))
    return duplicates


def write_duplicates(duplicates, output_dir):
    """F-02: Write duplicates.csv."""
    path = os.path.join(output_dir, 'duplicates.csv')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id_a', 'member_id_b', 'reason'])
        for d in duplicates:
            writer.writerow(d)


def write_rejected_changes(rejected, output_dir):
    """F-03: Write rejected_changes.csv."""
    path = os.path.join(output_dir, 'rejected_changes.csv')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['change_id', 'member_id', 'field', 'reason'])
        for r in rejected:
            writer.writerow([r['change_id'], r['member_id'], r['field'], r['reason']])


def write_audit(audit_records, output_dir):
    """F-04: Write audit.csv."""
    path = os.path.join(output_dir, 'audit.csv')
    fieldnames = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fieldnames)
        for a in audit_records:
            writer.writerow([a['date'], a['change_id'], a['member_id'], a['field'], a['old_value'], a['new_value']])


def write_fees(fees, output_dir):
    """F-10: Write fees.csv."""
    path = os.path.join(output_dir, 'fees.csv')
    fieldnames = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee']
    
    sorted_fees = sorted(fees, key=lambda x: x['member_id'])
    
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fieldnames)
        for fee in sorted_fees:
            row = [
                fee['member_id'],
                fee['year'],
                fee['class_h1'],
                fee['class_h2'],
                f"{fee['fee_h1']:.2f}",
                f"{fee['fee_h2']:.2f}",
                f"{fee['discount']:.2f}",
                f"{fee['family_reduction']:.2f}",
                f"{fee['fee']:.2f}"
            ]
            writer.writerow(row)


def process(input_dir, output_dir):
    """Main processing function."""
    os.makedirs(output_dir, exist_ok=True)
    
    config = load_config(input_dir)
    members = load_members(input_dir)
    changes = load_member_changes(input_dir)
    discounts = load_discounts(input_dir)
    
    today = parse_date(config['today'])
    year = config['year']
    
    # Apply changes (R-10)
    members, audit_records, rejected = apply_changes(members, changes, today)
    
    # Write F-01
    write_members_current(members, output_dir)
    
    # Write F-02
    duplicates = find_duplicates(members)
    write_duplicates(duplicates, output_dir)
    
    # Write F-03
    write_rejected_changes(rejected, output_dir)
    
    # Write F-04
    write_audit(audit_records, output_dir)
    
    # Compute and write F-10
    fees = compute_fees(members, config, discounts)
    write_fees(fees, output_dir)


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 processor.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    process(input_dir, output_dir)


if __name__ == '__main__':
    main()
