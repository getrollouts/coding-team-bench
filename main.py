#!/usr/bin/env python3
"""Club administration - main program (small version: sections 1-4)."""
import sys
import os
import csv
import json
import math
import re
import unicodedata
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, date
from collections import defaultdict

def round2(x):
    """Round to 2 decimal places, half up, using Decimal for precision."""
    d = Decimal(str(x)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return float(d)

def normalize(text):
    if not text:
        return ''
    s = text.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r' +', ' ', s).strip()
    return s

def levenshtein(s1, s2):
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

def load_config(input_dir):
    path = os.path.join(input_dir, 'config.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_csv_file(input_dir, filename, required=False):
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        if required:
            raise FileNotFoundError(f"{filename} not found in {input_dir}")
        return []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_discounts(input_dir):
    rows = load_csv_file(input_dir, 'discounts.csv', required=False)
    result = {}
    for row in rows:
        mid, year, pct = row['member_id'], row['year'], float(row['percent'])
        result.setdefault(mid, {})[year] = pct
    return result

def apply_changes(members, changes, today_str):
    members = [dict(m) for m in members]
    sorted_changes = sorted(changes, key=lambda c: (c['date'], c['change_id']))
    audit_lines = []
    rejected_changes = []
    valid_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'}
    for ch in sorted_changes:
        change_id, change_date = ch['change_id'], ch['date']
        member_id, field, new_value = ch['member_id'], ch['field'], ch['new_value']
        if change_date > today_str:
            continue
        member = None
        for m in members:
            if m['member_id'] == member_id:
                member = m
                break
        if member is None:
            rejected_changes.append({'change_id': change_id, 'member_id': member_id,
                                     'field': field, 'reason': 'unknown_member'})
            continue
        if field not in valid_fields or field == 'member_id':
            rejected_changes.append({'change_id': change_id, 'member_id': member_id,
                                     'field': field, 'reason': 'unknown_field'})
            continue
        old_value = member[field]
        member[field] = new_value if new_value else ''
        audit_lines.append({'date': change_date, 'change_id': change_id,
                           'member_id': member_id, 'field': field,
                           'old_value': old_value, 'new_value': new_value})
    return members, audit_lines, rejected_changes

def find_duplicates(members):
    duplicates = []
    added = set()
    email_map = defaultdict(list)
    for m in members:
        email = m.get('email', '').strip()
        if email:
            email_map[email.lower()].append(m['member_id'])
    for email, ids in email_map.items():
        if len(ids) > 1:
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    a, b = sorted([ids[i], ids[j]])
                    if (a, b) not in added:
                        duplicates.append((a, b, 'email'))
                        added.add((a, b))
    n = len(members)
    for i in range(n):
        for j in range(i + 1, n):
            m1, m2 = members[i], members[j]
            if m1['birth_date'] == m2['birth_date'] and m1['birth_date']:
                n1 = normalize(m1['first_name'] + ' ' + m1['last_name'])
                n2 = normalize(m2['first_name'] + ' ' + m2['last_name'])
                if n1 and n2 and levenshtein(n1, n2) <= 2:
                    a, b = sorted([m1['member_id'], m2['member_id']])
                    if (a, b) not in added:
                        e1, e2 = m1.get('email', '').strip().lower(), m2.get('email', '').strip().lower()
                        if not (e1 and e2 and e1 == e2):
                            duplicates.append((a, b, 'name_birth'))
                            added.add((a, b))
    duplicates.sort(key=lambda x: (x[0], x[1]))
    return duplicates

def get_fee_class(member, config, day, status_at_day):
    status = status_at_day if status_at_day else member.get('status', '')
    if status == 'honorary':
        return 'honorary'
    birth = datetime.strptime(member['birth_date'], '%Y-%m-%d').date()
    birthday_this_year = date(day.year, birth.month, birth.day)
    if day >= birthday_this_year:
        age = day.year - birth.year
    else:
        age = day.year - birth.year - 1
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

def compute_fees(members, config, discounts, original_members_status):
    year = config['year']
    fee_table = config['fees']
    family_cap = config['family_cap']
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_rows = []
    for m in members:
        member_id = m['member_id']
        joined = m.get('joined', '')
        left = m.get('left', '')
        joined_date = datetime.strptime(joined, '%Y-%m-%d').date() if joined else None
        left_date = datetime.strptime(left, '%Y-%m-%d').date() if left else None

        # Skip members who left before the year
        if left_date and left_date < date(year, 1, 1):
            continue
        # Skip members who joined after the year
        if joined_date and joined_date > date(year, 12, 31):
            continue

        # Use original status for fee class determination
        status_h1 = original_members_status.get(member_id, m['status'])
        status_h2 = original_members_status.get(member_id, m['status'])

        # Determine H1 obligation
        h1_owed = False
        if joined_date:
            if joined_date <= h1_end:
                h1_owed = True
        else:
            h1_owed = True
        if left_date and left_date < h1_start:
            h1_owed = False

        # Determine H2 obligation
        h2_owed = False
        if joined_date:
            if joined_date <= h2_end:
                h2_owed = True
        else:
            h2_owed = True
        if left_date and left_date < h2_start:
            h2_owed = False

        # Compute H1 fee
        if h1_owed:
            first_h1_day = joined_date if joined_date and joined_date > h1_start else h1_start
            class_h1 = get_fee_class(m, config, first_h1_day, status_h1)
            fee_h1 = round2(fee_table.get(class_h1, 0) / 2)
        else:
            class_h1 = ''
            fee_h1 = 0.0

        # Compute H2 fee
        if h2_owed:
            first_h2_day = joined_date if joined_date and joined_date > h2_start else h2_start
            class_h2 = get_fee_class(m, config, first_h2_day, status_h2)
            fee_h2 = round2(fee_table.get(class_h2, 0) / 2)
        else:
            class_h2 = ''
            fee_h2 = 0.0

        annual_fee = round2(fee_h1 + fee_h2)

        # R-22: Discount
        discount = 0.0
        if member_id in discounts and str(year) in discounts[member_id]:
            pct = discounts[member_id][str(year)]
            discount = round2(annual_fee * pct / 100)

        fee_after_discount = round2(annual_fee - discount)

        fee_rows.append({
            'member_id': member_id, 'year': year,
            'class_h1': class_h1, 'class_h2': class_h2,
            'fee_h1': fee_h1, 'fee_h2': fee_h2,
            'annual_fee': annual_fee, 'discount': discount,
            'fee_after_discount': fee_after_discount,
            'family_id': m.get('family_id', ''),
            'birth_date': m.get('birth_date', ''),
            'family_reduction': 0.0
        })

    # R-23: Family cap
    family_groups = defaultdict(list)
    for fr in fee_rows:
        if fr['family_id']:
            family_groups[fr['family_id']].append(fr)

    for fid, group in family_groups.items():
        total = round2(sum(fr['fee_after_discount'] for fr in group))
        if total > family_cap:
            group.sort(key=lambda x: (x['birth_date'], x['member_id']), reverse=True)
            excess = round2(total - family_cap)
            for fr in group:
                if excess <= 0:
                    break
                reduction = round2(min(excess, fr['fee_after_discount']))
                fr['family_reduction'] = reduction
                fr['fee_after_discount'] = round2(fr['fee_after_discount'] - reduction)
                excess = round2(excess - reduction)
        else:
            for fr in group:
                fr['family_reduction'] = 0.0

    # Build result
    result = []
    for fr in fee_rows:
        final_fee = round2(fr['fee_h1'] + fr['fee_h2'] - fr['discount'] - fr['family_reduction'])
        result.append({
            'member_id': fr['member_id'], 'year': fr['year'],
            'class_h1': fr['class_h1'], 'class_h2': fr['class_h2'],
            'fee_h1': fr['fee_h1'], 'fee_h2': fr['fee_h2'],
            'discount': fr['discount'],
            'family_reduction': fr['family_reduction'],
            'fee': final_fee
        })
    result.sort(key=lambda x: x['member_id'])
    return result

def write_csv_file(filepath, rows, fieldnames):
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, '') for k in fieldnames})

def format_amount(x):
    return f"{x:.2f}"

def write_fees_csv(filepath, fee_rows):
    fieldnames = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                  'discount', 'family_reduction', 'fee']
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fieldnames)
        for fr in fee_rows:
            writer.writerow([
                fr['member_id'], fr['year'], fr['class_h1'], fr['class_h2'],
                format_amount(fr['fee_h1']), format_amount(fr['fee_h2']),
                format_amount(fr['discount']), format_amount(fr['family_reduction']),
                format_amount(fr['fee'])
            ])

def write_members_current(filepath, members):
    fieldnames = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                  'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    write_csv_file(filepath, members, fieldnames)

def write_audit_csv(filepath, audit_lines):
    fieldnames = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    write_csv_file(filepath, audit_lines, fieldnames)

def write_duplicates_csv(filepath, duplicates):
    fieldnames = ['member_id_a', 'member_id_b', 'reason']
    rows = [{'member_id_a': d[0], 'member_id_b': d[1], 'reason': d[2]} for d in duplicates]
    write_csv_file(filepath, rows, fieldnames)

def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <input_dir> <output_dir>")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    os.makedirs(output_dir, exist_ok=True)

    config = load_config(input_dir)
    members = load_csv_file(input_dir, 'members.csv', required=True)
    changes = load_csv_file(input_dir, 'member_changes.csv', required=False)
    discounts = load_discounts(input_dir)

    # Store original status before applying changes
    original_members_status = {m['member_id']: m.get('status', '') for m in members}

    # Apply changes
    members, audit_lines, rejected_changes = apply_changes(members, changes, config['today'])

    # Find duplicates
    duplicates = find_duplicates(members)

    # Compute fees
    fee_rows = compute_fees(members, config, discounts, original_members_status)

    # Write outputs
    write_members_current(os.path.join(output_dir, 'members_current.csv'), members)
    write_duplicates_csv(os.path.join(output_dir, 'duplicates.csv'), duplicates)
    write_audit_csv(os.path.join(output_dir, 'audit.csv'), audit_lines)
    write_fees_csv(os.path.join(output_dir, 'fees.csv'), fee_rows)

    # Write rejected changes
    rejected_fieldnames = ['change_id', 'member_id', 'field', 'reason']
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes, rejected_fieldnames)

    print(f"Done. {len(members)} members, {len(fee_rows)} fee rows.")

if __name__ == '__main__':
    main()
