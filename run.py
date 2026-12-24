"""
Club administration - Small version (sections 1-4)
Outputs: F-01 members_current.csv, F-02 duplicates.csv, F-03 rejected_changes.csv, F-04 audit.csv, F-10 fees.csv
"""
import sys
import os
import json
import csv
import re
from datetime import date, datetime
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import unicodedata

def round2(value):
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def format_amount(value):
    return f"{value:.2f}"

def normalize_text(text):
    if not text:
        return ''
    t = text.lower()
    t = t.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = re.sub(r'[^a-z]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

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

def member_age_on(birth_date_str, on_date):
    bd = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    if isinstance(on_date, str):
        od = datetime.strptime(on_date, '%Y-%m-%d').date()
    else:
        od = on_date
    age = od.year - bd.year
    if (od.month, od.day) < (bd.month, bd.day):
        age -= 1
    return age

def get_fee_class(status, birth_date, on_date):
    if status == 'honorary':
        return 'honorary'
    age = member_age_on(birth_date, on_date)
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

def parse_date(d):
    if not d:
        return None
    return datetime.strptime(d, '%Y-%m-%d').date()

def get_status_on_date(initial_status, member_changes, target_date, today_str):
    status = initial_status
    for c in member_changes:
        cdate = parse_date(c['date'])
        if cdate is None:
            continue
        if c['date'] > today_str:
            continue
        if cdate <= target_date:
            status = c['new_value']
    return status

def main():
    if len(sys.argv) < 3:
        print("Usage: python run.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    os.makedirs(output_dir, exist_ok=True)

    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        print(f"Error: {config_path} not found", file=sys.stderr)
        sys.exit(2)
    with open(config_path, 'r') as f:
        config = json.load(f)

    year = config['year']
    today_str = config['today']
    today = datetime.strptime(today_str, '%Y-%m-%d').date()
    fees_config = config['fees']
    family_cap = config['family_cap']

    members_path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(members_path):
        print(f"Error: {members_path} not found", file=sys.stderr)
        sys.exit(2)

    members = []
    with open(members_path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(row)

    # Read member_changes.csv (optional)
    all_changes = []
    changes_path = os.path.join(input_dir, 'member_changes.csv')
    if os.path.exists(changes_path):
        with open(changes_path, 'r', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_changes.append(row)

    # Read discounts.csv (optional)
    discounts = []
    discounts_path = os.path.join(input_dir, 'discounts.csv')
    if os.path.exists(discounts_path):
        with open(discounts_path, 'r', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                discounts.append(row)

    # ============================================================
    # STEP 1: Apply member changes (R-10)
    # ============================================================

    def change_sort_key(c):
        d = c.get('date', '')
        cid = c.get('change_id', '')
        try:
            cid_num = int(cid)
        except (ValueError, TypeError):
            cid_num = cid
        return (d, cid_num if isinstance(cid_num, int) else (0, cid))

    all_changes.sort(key=change_sort_key)

    member_map = {m['member_id']: dict(m) for m in members}

    valid_fields = set()
    if members:
        valid_fields = set(members[0].keys())
        valid_fields.discard('member_id')

    audit_lines = []
    rejected_lines = []

    # Build per-member status changes (sorted by date)
    member_status_changes = defaultdict(list)
    for c in all_changes:
        if c['field'] == 'status':
            member_status_changes[c['member_id']].append(c)

    for change in all_changes:
        change_id = change['change_id']
        change_date = change['date']
        member_id = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')

        if member_id not in member_map:
            rejected_lines.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_member'
            })
            continue

        if field not in valid_fields:
            rejected_lines.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_field'
            })
            continue

        if change_date > today_str:
            continue

        old_value = member_map[member_id].get(field, '')
        member_map[member_id][field] = new_value

        audit_lines.append({
            'date': change_date,
            'change_id': change_id,
            'member_id': member_id,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })

    # ============================================================
    # STEP 2: Write F-01 members_current.csv
    # ============================================================

    members_output = []
    for mid in sorted(member_map.keys()):
        members_output.append(member_map[mid])

    members_fields = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                      'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']

    with open(os.path.join(output_dir, 'members_current.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=members_fields, lineterminator='\n')
        writer.writeheader()
        for m in members_output:
            writer.writerow({k: m.get(k, '') for k in members_fields})

    # ============================================================
    # STEP 3: Write F-03 rejected_changes.csv
    # ============================================================

    with open(os.path.join(output_dir, 'rejected_changes.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['change_id', 'member_id', 'field', 'reason'],
                                lineterminator='\n')
        writer.writeheader()
        for r in rejected_lines:
            writer.writerow(r)

    # ============================================================
    # STEP 4: Write F-04 audit.csv
    # ============================================================

    with open(os.path.join(output_dir, 'audit.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f,
                                fieldnames=['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'],
                                lineterminator='\n')
        writer.writeheader()
        for a in audit_lines:
            writer.writerow(a)

    # ============================================================
    # STEP 5: Find duplicates (R-12)
    # ============================================================

    member_list = list(member_map.values())

    member_data = []
    for m in member_list:
        mid = m['member_id']
        email = m.get('email', '').strip()
        first_name = m.get('first_name', '')
        last_name = m.get('last_name', '')
        birth_date = m.get('birth_date', '')

        norm_name = normalize_text(f"{first_name} {last_name}")
        # For email, use case-insensitive comparison (not normalized)
        norm_email = email.lower() if email else ''

        member_data.append({
            'member_id': mid,
            'norm_name': norm_name,
            'norm_email': norm_email,
            'birth_date': birth_date
        })

    duplicates = []

    for i in range(len(member_data)):
        for j in range(i + 1, len(member_data)):
            a = member_data[i]
            b = member_data[j]

            reason = None

            # Check email match (R-12a) - case-insensitive, not empty
            if a['norm_email'] and a['norm_email'] == b['norm_email']:
                reason = 'email'

            # Check name+birth match (R-12b)
            if reason is None and a['birth_date'] and a['birth_date'] == b['birth_date']:
                dist = levenshtein(a['norm_name'], b['norm_name'])
                if dist <= 2:
                    reason = 'name_birth'

            if reason:
                id_a = a['member_id']
                id_b = b['member_id']
                if id_a > id_b:
                    id_a, id_b = id_b, id_a
                duplicates.append({
                    'member_id_a': id_a,
                    'member_id_b': id_b,
                    'reason': reason
                })

    duplicates.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))

    # ============================================================
    # STEP 6: Write F-02 duplicates.csv
    # ============================================================

    with open(os.path.join(output_dir, 'duplicates.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['member_id_a', 'member_id_b', 'reason'],
                                lineterminator='\n')
        writer.writeheader()
        for d in duplicates:
            writer.writerow(d)

    # ============================================================
    # STEP 7: Compute fees (R-20, R-21, R-22, R-23)
    # ============================================================

    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_classes = {
        'adult': fees_config['adult'],
        'youth': fees_config['youth'],
        'student': fees_config['student'],
        'pensioner': fees_config['pensioner'],
        'honorary': fees_config['honorary']
    }

    fee_records = []

    for m in members:  # Original members for status
        mid = m['member_id']
        mm = member_map[mid]
        joined_str = mm.get('joined', '')
        left_str = mm.get('left', '')
        initial_status = m.get('status', '')
        birth_date = m.get('birth_date', '')
        family_id = m.get('family_id', '')

        joined_date = parse_date(joined_str)
        left_date = parse_date(left_str)

        effective_left = left_date if left_date else today

        h1_owed = False
        h2_owed = False

        if joined_date and effective_left:
            if joined_date <= h1_end and effective_left >= h1_start:
                h1_owed = True
            if joined_date <= h2_end and effective_left >= h2_start:
                h2_owed = True

        if not h1_owed and not h2_owed:
            continue

        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        if h1_owed:
            first_h1 = max(h1_start, joined_date) if joined_date else h1_start
            status_h1 = get_status_on_date(initial_status, member_status_changes[mid], first_h1, today_str)
            class_h1 = get_fee_class(status_h1, birth_date, first_h1)
            fee_h1 = round2(fee_classes[class_h1] / 2)

        if h2_owed:
            first_h2 = max(h2_start, joined_date) if joined_date else h2_start
            status_h2 = get_status_on_date(initial_status, member_status_changes[mid], first_h2, today_str)
            class_h2 = get_fee_class(status_h2, birth_date, first_h2)
            fee_h2 = round2(fee_classes[class_h2] / 2)

        # Apply discount (R-22)
        discount = 0.0
        for d in discounts:
            if d['member_id'] == mid and str(d['year']) == str(year):
                percent = float(d['percent'])
                total_before_discount = fee_h1 + fee_h2
                discount = round2(total_before_discount * percent / 100)
                break

        fee_records.append({
            'member_id': mid,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_id': family_id,
            'birth_date': birth_date,
            'status': status_h2 if h2_owed else status_h1,
            'family_reduction': 0.0
        })

    # ============================================================
    # STEP 8: Apply family cap (R-23)
    # ============================================================

    family_groups = defaultdict(list)
    for fr in fee_records:
        fid = fr['family_id']
        if fid:
            family_groups[fid].append(fr)

    for fid, members_in_family in family_groups.items():
        total = 0.0
        for fr in members_in_family:
            if fr['class_h1'] == 'honorary' and fr['class_h2'] == 'honorary':
                continue
            total += fr['fee_h1'] + fr['fee_h2'] - fr['discount']

        if total > family_cap:
            def sort_key(fr):
                bd = fr['birth_date']
                if bd:
                    try:
                        bd_date = datetime.strptime(bd, '%Y-%m-%d').date()
                        return (-bd_date.toordinal(), fr['member_id'])
                    except:
                        return (date.max.toordinal(), fr['member_id'])
                return (date.max.toordinal(), fr['member_id'])

            members_in_family.sort(key=sort_key)

            remaining_reduction = round2(total - family_cap)

            for fr in members_in_family:
                if remaining_reduction <= 0:
                    break
                if fr['class_h1'] == 'honorary' and fr['class_h2'] == 'honorary':
                    continue
                current_fee = fr['fee_h1'] + fr['fee_h2'] - fr['discount']
                reduction = round2(min(remaining_reduction, current_fee))
                fr['family_reduction'] += reduction
                remaining_reduction = round2(remaining_reduction - reduction)

    # ============================================================
    # STEP 9: Write F-10 fees.csv
    # ============================================================

    fee_records.sort(key=lambda x: x['member_id'])

    with open(os.path.join(output_dir, 'fees.csv'), 'w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                         'discount', 'family_reduction', 'fee'])
        for fr in fee_records:
            fee = round2(fr['fee_h1'] + fr['fee_h2'] - fr['discount'] - fr['family_reduction'])
            writer.writerow([
                fr['member_id'],
                fr['year'],
                fr['class_h1'],
                fr['class_h2'],
                format_amount(fr['fee_h1']),
                format_amount(fr['fee_h2']),
                format_amount(fr['discount']),
                format_amount(fr['family_reduction']),
                format_amount(fee)
            ])

if __name__ == '__main__':
    main()
