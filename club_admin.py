"""Club administration - small version (sections 1-4)"""
import csv
import json
import os
import sys
import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP


def round2(value):
    """Round to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def fmt2(value):
    """Format a number to 2 decimal places with dot."""
    return f"{value:.2f}"


def normalize_name(name):
    """Normalize a name according to R-11."""
    if not name:
        return ''
    s = name.lower()
    s = s.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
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
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def read_csv_file(path):
    """Read a CSV file and return list of dicts."""
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_json_file(path):
    """Read a JSON file."""
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def write_csv_file(path, rows, fieldnames):
    """Write a CSV file."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    if len(sys.argv) < 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        print(f"Error: {config_path} not found", file=sys.stderr)
        sys.exit(2)
    config = read_json_file(config_path)

    year = config['year']
    today = config['today']
    fees_config = config['fees']
    family_cap = config['family_cap']

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    discounts_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))

    # Build member dict - save original status separately
    members = {}
    original_status = {}  # member_id -> original status from CSV
    for m in members_raw:
        mid = m['member_id']
        members[mid] = {
            'member_id': mid,
            'first_name': m['first_name'],
            'last_name': m['last_name'],
            'birth_date': m['birth_date'],
            'street': m['street'],
            'zip': m['zip'],
            'city': m['city'],
            'email': m['email'],
            'iban': m['iban'],
            'family_id': m['family_id'],
            'status': m['status'],
            'joined': m['joined'],
            'left': m['left'],
        }
        original_status[mid] = m['status']

    # Collect status changes BEFORE applying them
    status_changes = defaultdict(list)  # member_id -> [(date, new_status)]
    for ch in changes_raw:
        if ch['field'] == 'status' and ch['date'] <= today and ch['member_id'] in set(members.keys()):
            status_changes[ch['member_id']].append((ch['date'], ch['new_value']))

    def get_status_on_date(member_id, date_str):
        """Get the status of a member on a specific date, starting from ORIGINAL status."""
        status = original_status[member_id]  # original status from CSV
        for ch_date, ch_status in sorted(status_changes.get(member_id, [])):
            if ch_date <= date_str:
                status = ch_status
            else:
                break
        return status

    def get_class_on_date(member_id, date_str):
        """Get fee class for a member on a given date."""
        status = get_status_on_date(member_id, date_str)
        birth = members[member_id]['birth_date']

        if status == 'honorary':
            return 'honorary'

        if birth:
            birth_year, birth_month, birth_day = map(int, birth.split('-'))
            date_year, date_month, date_day = map(int, date_str.split('-'))
            age = date_year - birth_year
            if (date_month, date_day) < (birth_month, birth_day):
                age -= 1
        else:
            age = 999

        if age < 18:
            return 'youth'
        if status == 'student':
            return 'student'
        if status == 'pensioner' or age >= 65:
            return 'pensioner'
        return 'adult'

    def member_is_active(member_id, date_str):
        """Check if member is active on a given date."""
        joined = members[member_id]['joined']
        left = members[member_id]['left']
        if joined and date_str < joined:
            return False
        if left and date_str > left:
            return False
        return True

    # Process changes (R-10) - apply to members dict for F-01
    rejected_changes = []
    audit_entries = []

    member_ids_set = set(members.keys())
    member_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'}

    for ch in changes_raw:
        ch_date = ch['date']
        ch_id = ch['change_id']
        ch_member = ch['member_id']
        ch_field = ch['field']
        ch_new = ch['new_value']

        if ch_date > today:
            continue

        if ch_member not in member_ids_set:
            rejected_changes.append({
                'change_id': ch_id,
                'member_id': ch_member,
                'field': ch_field,
                'reason': 'unknown_member'
            })
            continue

        if ch_field not in member_fields:
            rejected_changes.append({
                'change_id': ch_id,
                'member_id': ch_member,
                'field': ch_field,
                'reason': 'unknown_field'
            })
            continue

        old_value = members[ch_member][ch_field]
        members[ch_member][ch_field] = ch_new

        audit_entries.append({
            'date': ch_date,
            'change_id': ch_id,
            'member_id': ch_member,
            'field': ch_field,
            'old_value': old_value,
            'new_value': ch_new
        })

    # Sort audit entries by date, then change_id
    def sort_key_audit(entry):
        cid = entry['change_id']
        try:
            cid_num = int(cid)
        except ValueError:
            cid_num = cid
        return (entry['date'], cid_num if isinstance(cid_num, int) else cid)

    audit_entries.sort(key=sort_key_audit)

    # F-01: members_current.csv
    members_current = []
    for mid in sorted(members.keys()):
        m = members[mid]
        members_current.append({
            'member_id': m['member_id'],
            'first_name': m['first_name'],
            'last_name': m['last_name'],
            'birth_date': m['birth_date'],
            'street': m['street'],
            'zip': m['zip'],
            'city': m['city'],
            'email': m['email'],
            'iban': m['iban'],
            'family_id': m['family_id'],
            'status': m['status'],
            'joined': m['joined'],
            'left': m['left'],
        })

    members_current_fields = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_current, members_current_fields)

    # F-02: duplicates.csv (R-12)
    email_to_members = defaultdict(list)
    for m in members_current:
        email = m['email'].strip().lower() if m['email'] else ''
        if email:
            email_to_members[email].append(m['member_id'])

    email_dupes = set()
    for email, mids in email_to_members.items():
        if len(mids) > 1:
            for i in range(len(mids)):
                for j in range(i + 1, len(mids)):
                    a, b = sorted([mids[i], mids[j]])
                    email_dupes.add((a, b))

    birth_to_members = defaultdict(list)
    for m in members_current:
        birth_to_members[m['birth_date']].append(m)

    name_dupes = set()
    for birth, member_list in birth_to_members.items():
        if len(member_list) <= 1:
            continue
        for i in range(len(member_list)):
            for j in range(i + 1, len(member_list)):
                m1 = member_list[i]
                m2 = member_list[j]
                n1 = normalize_name(m1['first_name'] + ' ' + m1['last_name'])
                n2 = normalize_name(m2['first_name'] + ' ' + m2['last_name'])
                if levenshtein(n1, n2) <= 2:
                    a, b = sorted([m1['member_id'], m2['member_id']])
                    name_dupes.add((a, b))

    duplicates = []
    seen = set()
    for (a, b) in sorted(email_dupes):
        if (a, b) not in seen:
            duplicates.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
            seen.add((a, b))
    for (a, b) in sorted(name_dupes):
        if (a, b) not in seen:
            duplicates.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})
            seen.add((a, b))

    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates, ['member_id_a', 'member_id_b', 'reason'])

    # F-03: rejected_changes.csv
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes, ['change_id', 'member_id', 'field', 'reason'])

    # F-04: audit.csv
    audit_fields = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_entries, audit_fields)

    # Compute fees
    fee_records = []

    discount_map = {}
    for d in discounts_raw:
        key = (d['member_id'], d['year'])
        discount_map[key] = float(d['percent'])

    for m in members_current:
        mid = m['member_id']
        joined = m['joined']
        left = m['left']

        h1_first_day = f"{year}-01-01"
        h1_last_day = f"{year}-06-30"
        h2_first_day = f"{year}-07-01"
        h2_last_day = f"{year}-12-31"

        # Check H1
        h1_active = False
        h1_class = ''
        h1_fee = 0.0

        if member_is_active(mid, h1_first_day) or member_is_active(mid, h1_last_day) or (joined and joined <= h1_last_day and (not left or left >= h1_first_day)):
            effective_start = h1_first_day
            if joined and joined > h1_first_day:
                effective_start = joined
            if effective_start <= h1_last_day:
                h1_active = True
                h1_class = get_class_on_date(mid, effective_start)
                if h1_class != 'honorary':
                    h1_fee = round2(fees_config.get(h1_class, 0) / 2)
                else:
                    h1_fee = 0.0

        # Check H2
        h2_active = False
        h2_class = ''
        h2_fee = 0.0

        if member_is_active(mid, h2_first_day) or member_is_active(mid, h2_last_day) or (joined and joined <= h2_last_day and (not left or left >= h2_first_day)):
            effective_start = h2_first_day
            if joined and joined > h2_first_day:
                effective_start = joined
            if effective_start <= h2_last_day:
                h2_active = True
                h2_class = get_class_on_date(mid, effective_start)
                if h2_class != 'honorary':
                    h2_fee = round2(fees_config.get(h2_class, 0) / 2)
                else:
                    h2_fee = 0.0

        if not h1_active and not h2_active:
            continue

        total_fee = h1_fee + h2_fee

        discount = 0.0
        disc_key = (mid, year)
        if disc_key in discount_map:
            pct = discount_map[disc_key]
            discount = round2(total_fee * pct / 100)

        total_after_discount = round2(total_fee - discount)

        fee_records.append({
            'member_id': mid,
            'year': year,
            'class_h1': h1_class,
            'class_h2': h2_class,
            'fee_h1': h1_fee,
            'fee_h2': h2_fee,
            'discount': discount,
            'family_reduction': 0.0,
            '_total_after_discount': total_after_discount,
            '_h1_fee': h1_fee,
            '_h2_fee': h2_fee,
            '_birth_date': m['birth_date'],
            '_h1_active': h1_active,
            '_h2_active': h2_active,
        })

    # Family cap (R-23)
    family_groups = defaultdict(list)
    for fr in fee_records:
        fid = members[fr['member_id']]['family_id']
        family_groups[fid].append(fr)

    for fid, group in family_groups.items():
        if not fid or len(group) <= 1:
            continue

        total = sum(fr['_total_after_discount'] for fr in group)

        if total > family_cap:
            group_sorted = sorted(group, key=lambda x: (x['_birth_date'], x['member_id']), reverse=True)

            remaining = round2(total - family_cap)
            for fr in group_sorted:
                if remaining <= 0:
                    break
                reducible = round2(fr['_total_after_discount'])
                reduction = min(remaining, reducible)
                reduction = round2(reduction)
                fr['family_reduction'] = round2(fr['family_reduction'] + reduction)
                fr['_total_after_discount'] = round2(fr['_total_after_discount'] - reduction)
                remaining = round2(remaining - reduction)

    fee_fields = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee']
    fee_output = []
    for fr in fee_records:
        fee_val = round2(fr['_h1_fee'] + fr['_h2_fee'] - fr['discount'] - fr['family_reduction'])
        fee_output.append({
            'member_id': fr['member_id'],
            'year': str(fr['year']),
            'class_h1': fr['class_h1'] if fr['_h1_active'] else '',
            'class_h2': fr['class_h2'] if fr['_h2_active'] else '',
            'fee_h1': fmt2(fr['_h1_fee']) if fr['_h1_active'] else '0.00',
            'fee_h2': fmt2(fr['_h2_fee']) if fr['_h2_active'] else '0.00',
            'discount': fmt2(fr['discount']),
            'family_reduction': fmt2(fr['family_reduction']),
            'fee': fmt2(fee_val),
        })

    fee_output.sort(key=lambda x: x['member_id'])

    write_csv_file(os.path.join(output_dir, 'fees.csv'), fee_output, fee_fields)


if __name__ == '__main__':
    main()
