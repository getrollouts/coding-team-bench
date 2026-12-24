"""Club administration - small version (sections 1-4)"""
import csv
import json
import os
import sys
import re
import unicodedata
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def normalize_text(text):
    if not text:
        return ''
    s = text.lower()
    s = s.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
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


def parse_date(s):
    if not s:
        return None
    parts = s.split('-')
    return date(int(parts[0]), int(parts[1]), int(parts[2]))


def fmt_amount(val):
    return f"{val:.2f}"


def main():
    if len(sys.argv) < 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        print("Missing required file: config.json", file=sys.stderr)
        sys.exit(2)
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    year = config['year']
    today_str = config['today']
    today = parse_date(today_str)
    fees_config = config['fees']
    family_cap = config['family_cap']

    members_path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(members_path):
        print("Missing required file: members.csv", file=sys.stderr)
        sys.exit(2)
    with open(members_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        members = list(reader)

    changes_path = os.path.join(input_dir, 'member_changes.csv')
    changes = []
    if os.path.exists(changes_path):
        with open(changes_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            changes = list(reader)

    discounts_path = os.path.join(input_dir, 'discounts.csv')
    discounts = {}
    if os.path.exists(discounts_path):
        with open(discounts_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                mid = row['member_id']
                if mid not in discounts:
                    discounts[mid] = []
                discounts[mid].append({
                    'year': int(row['year']),
                    'percent': float(row['percent'])
                })

    # === Apply changes ===
    def change_sort_key(c):
        cid = c['change_id']
        try:
            return (c['date'], 0, int(cid))
        except ValueError:
            return (c['date'], 1, cid)

    changes.sort(key=change_sort_key)

    members_data = {}
    for m in members:
        members_data[m['member_id']] = dict(m)

    audit_entries = []
    rejected_changes = []

    for change in changes:
        cid = change['change_id']
        cdate = change['date']
        mid = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')

        if parse_date(cdate) > today:
            continue

        if mid not in members_data:
            rejected_changes.append((cid, mid, field, 'unknown_member'))
            continue

        valid_fields = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                        'email', 'iban', 'family_id', 'status', 'joined', 'left']

        if field not in valid_fields:
            rejected_changes.append((cid, mid, field, 'unknown_field'))
            continue

        old_value = members_data[mid].get(field, '')
        members_data[mid][field] = new_value if new_value else ''
        audit_entries.append((cdate, cid, mid, field, old_value, new_value))

    # === Build members_current (F-01) ===
    deleted_members = set()
    members_current = []
    for mid in sorted(members_data.keys()):
        m = dict(members_data[mid])
        if mid in deleted_members:
            m['first_name'] = 'deleted'
            for k in ['last_name', 'street', 'zip', 'city', 'email', 'iban']:
                m[k] = ''
        members_current.append(m)

    os.makedirs(output_dir, exist_ok=True)
    fieldnames = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                  'email', 'iban', 'family_id', 'status', 'joined', 'left']
    with open(os.path.join(output_dir, 'members_current.csv'), 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for m in members_current:
            writer.writerow({k: m.get(k, '') for k in fieldnames})

    # === Duplicates (F-02) ===
    duplicates = []
    email_map = {}
    for m in members_data.values():
        email = m.get('email', '')
        if email:
            email_lower = email.lower()
            if email_lower not in email_map:
                email_map[email_lower] = []
            email_map[email_lower].append(m['member_id'])

    for email_lower, mids in email_map.items():
        if len(mids) > 1:
            mids_sorted = sorted(mids)
            for i in range(len(mids_sorted)):
                for j in range(i + 1, len(mids_sorted)):
                    duplicates.append((mids_sorted[i], mids_sorted[j], 'email'))

    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            m1 = members[i]
            m2 = members[j]
            mid1 = m1['member_id']
            mid2 = m2['member_id']
            bd1 = m1.get('birth_date', '')
            bd2 = m2.get('birth_date', '')
            if bd1 and bd2 and bd1 == bd2:
                norm1 = normalize_text(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                norm2 = normalize_text(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                if norm1 and norm2 and levenshtein(norm1, norm2) <= 2:
                    already = False
                    for d in duplicates:
                        if (d[0] == mid1 and d[1] == mid2) or (d[0] == mid2 and d[1] == mid1):
                            if d[2] == 'email':
                                already = True
                                break
                    if not already:
                        a, b = sorted([mid1, mid2])
                        duplicates.append((a, b, 'name_birth'))

    duplicates.sort(key=lambda x: (x[0], x[1]))
    seen_dup = set()
    unique_dups = []
    for d in duplicates:
        if d not in seen_dup:
            seen_dup.add(d)
            unique_dups.append(d)
    duplicates = unique_dups

    with open(os.path.join(output_dir, 'duplicates.csv'), 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id_a', 'member_id_b', 'reason'])
        for a, b, reason in duplicates:
            writer.writerow([a, b, reason])

    # === Rejected changes (F-03) ===
    with open(os.path.join(output_dir, 'rejected_changes.csv'), 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['change_id', 'member_id', 'field', 'reason'])
        for cid, mid, field, reason in rejected_changes:
            writer.writerow([cid, mid, field, reason])

    # === Audit (F-04) ===
    with open(os.path.join(output_dir, 'audit.csv'), 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
        for date_str, cid, mid, field, old_val, new_val in audit_entries:
            writer.writerow([date_str, cid, mid, field, old_val, new_val])
        for mid in sorted(deleted_members):
            writer.writerow([today_str, mid, mid, '*', '', 'deleted'])

    # === Fees (F-10) ===
    # Build status change timeline per member
    status_changes = {}
    for change in changes:
        cdate = change['date']
        mid = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')
        if field == 'status' and parse_date(cdate) <= today:
            if mid not in status_changes:
                status_changes[mid] = []
            status_changes[mid].append((parse_date(cdate), new_value))
    for mid in status_changes:
        status_changes[mid].sort()

    def get_status_at_date(member_id, d):
        # Find the original status (before any changes)
        original_status = None
        for m in members:
            if m['member_id'] == member_id:
                original_status = m.get('status', 'regular')
                break
        if original_status is None:
            original_status = 'regular'
        
        if member_id in status_changes:
            # Find the latest status change on or before d
            latest_status = original_status
            for change_date, new_status in status_changes[member_id]:
                if change_date <= d:
                    latest_status = new_status
                else:
                    break
            return latest_status
        return original_status

    def get_fee_class(member_id, d):
        status = get_status_at_date(member_id, d)
        birth_date_str = members_data[member_id].get('birth_date', '')
        if status == 'honorary':
            return 'honorary'
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d < date(birth.year + 18, birth.month, birth.day):
                return 'youth'
        if status == 'student':
            return 'student'
        if status == 'pensioner':
            return 'pensioner'
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d >= date(birth.year + 65, birth.month, birth.day):
                return 'pensioner'
        return 'adult'

    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_amounts = {
        'adult': fees_config['adult'],
        'youth': fees_config['youth'],
        'student': fees_config['student'],
        'pensioner': fees_config['pensioner'],
        'honorary': fees_config['honorary'],
    }

    member_fees = []
    for m in members_data.values():
        mid = m['member_id']
        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        joined = parse_date(m['joined'])
        left_str = m.get('left', '')
        left = parse_date(left_str) if left_str else None

        # Check if member owes H1: must be a member on at least one day of H1
        if joined <= h1_end:
            if left is None or left >= h1_start:
                first_h1 = max(h1_start, joined)
                class_h1 = get_fee_class(mid, first_h1)
                fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check if member owes H2: must be a member on at least one day of H2
        if joined <= h2_end:
            if left is None or left >= h2_start:
                first_h2 = max(h2_start, joined)
                class_h2 = get_fee_class(mid, first_h2)
                fee_h2 = round2(fee_amounts[class_h2] / 2)

        if class_h1 == '' and class_h2 == '':
            continue

        total_fee = round2(fee_h1 + fee_h2)

        discount = 0.0
        if mid in discounts:
            for disc in discounts[mid]:
                if disc['year'] == year:
                    discount = round2(total_fee * disc['percent'] / 100)
                    break

        member_fees.append({
            'member_id': mid,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.0,
            'raw_fee': total_fee,
            '_member': m,
        })

    # Family cap
    family_groups = {}
    for mf in member_fees:
        fid = mf['_member'].get('family_id', '')
        if fid:
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(mf)

    for fid, members_in_family in family_groups.items():
        total = sum(mf['raw_fee'] for mf in members_in_family)
        if total > family_cap:
            # Sort by birth date descending (youngest first), then member_id descending
            members_in_family.sort(
                key=lambda x: (x['_member'].get('birth_date', '9999-99-99') or '9999-99-99', x['member_id']),
                reverse=True
            )
            remaining = total - family_cap
            for mf in members_in_family:
                if remaining <= 0:
                    break
                reduc = min(remaining, mf['raw_fee'])
                mf['family_reduction'] = round2(reduc)
                remaining -= reduc

    fee_rows = []
    for mf in member_fees:
        fee = round2(mf['fee_h1'] + mf['fee_h2'] - mf['discount'] - mf['family_reduction'])
        fee_rows.append({
            'member_id': mf['member_id'],
            'year': mf['year'],
            'class_h1': mf['class_h1'],
            'class_h2': mf['class_h2'],
            'fee_h1': fmt_amount(mf['fee_h1']),
            'fee_h2': fmt_amount(mf['fee_h2']),
            'discount': fmt_amount(mf['discount']),
            'family_reduction': fmt_amount(mf['family_reduction']),
            'fee': fmt_amount(fee),
        })

    fee_rows.sort(key=lambda x: x['member_id'])

    with open(os.path.join(output_dir, 'fees.csv'), 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                         'discount', 'family_reduction', 'fee'])
        for row in fee_rows:
            writer.writerow([
                row['member_id'], row['year'], row['class_h1'], row['class_h2'],
                row['fee_h1'], row['fee_h2'], row['discount'],
                row['family_reduction'], row['fee']
            ])


if __name__ == '__main__':
    main()
