# members.py - Member management

import csv
import os
import re
from utils import normalize, levenshtein, round2, format_amount, parse_date, date_to_str, member_id_sort_key


def load_members(path):
    """Load members from CSV file."""
    members = []
    with open(path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            m = dict(row)
            bd = parse_date(m['birth_date'])
            m['birth_date'] = date_to_str(bd[0], bd[1], bd[2]) if bd else ''
            jd = parse_date(m['joined'])
            m['joined'] = date_to_str(jd[0], jd[1], jd[2]) if jd else ''
            ld = parse_date(m['left'])
            m['left'] = date_to_str(ld[0], ld[1], ld[2]) if ld else ''
            members.append(m)
    return members


def load_changes(path):
    """Load member changes from CSV file."""
    changes = []
    if not path or not os.path.exists(path):
        return changes
    with open(path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            changes.append({
                'change_id': row['change_id'],
                'date': row['date'],
                'member_id': row['member_id'],
                'field': row['field'],
                'new_value': row['new_value']
            })
    return changes


VALID_FIELDS = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']


def apply_changes(members, changes, today):
    """Apply valid changes to members (R-10, R-11, R-13, R-14).
    Returns (members, audit_lines, rejected_changes).
    Changes with date <= today are applied; later changes are ignored.
    """
    # Save original statuses for fee computation
    for m in members:
        m['_original_status'] = m.get('status', '')

    members_by_id = {m['member_id']: m for m in members}
    audit_lines = []
    rejected_changes = []

    # Sort changes by date and change_id
    sorted_changes = sorted(changes, key=lambda c: (c['date'], int(c['change_id'])))

    for change in sorted_changes:
        cid = change['change_id']
        cdate = change['date']
        mid = change['member_id']
        field = change['field']
        new_val = change['new_value']

        # Check date validity
        change_date = parse_date(cdate)
        if change_date is None:
            rejected_changes.append({
                'change_id': cid,
                'member_id': mid,
                'field': field,
                'reason': 'invalid_date',
            })
            continue

        if change_date > parse_date(today):
            # Future changes are ignored, not rejected
            continue

        if mid not in members_by_id:
            rejected_changes.append({
                'change_id': cid,
                'member_id': mid,
                'field': field,
                'reason': 'unknown_member',
            })
            continue

        if field not in VALID_FIELDS:
            rejected_changes.append({
                'change_id': cid,
                'member_id': mid,
                'field': field,
                'reason': 'unknown_field',
            })
            continue

        member = members_by_id[mid]
        old_val = member.get(field, '')

        # Validate field-specific constraints
        if field == 'left':
            new_date = parse_date(new_val)
            if new_date is not None and new_date > change_date:
                rejected_changes.append({
                    'change_id': cid,
                    'member_id': mid,
                    'field': field,
                    'reason': 'invalid_value',
                })
                continue

        # Apply the change
        member[field] = new_val
        audit_lines.append({
            'date': cdate,
            'change_id': cid,
            'member_id': mid,
            'field': field,
            'old_value': old_val,
            'new_value': new_val
        })

    return members, audit_lines, rejected_changes


def find_duplicates(members):
    """Find duplicate members (R-12).
    Returns list of dicts with member_id_a, member_id_b, reason.
    Two members are probable duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date AND Levenshtein distance between normalised "first_name last_name" <= 2.
    `email` wins if both apply. member_id_a < member_id_b. Sorted by member_id_a, member_id_b.
    """
    duplicates = []
    seen = {}
    n = len(members)

    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]
            mid1 = m1['member_id']
            mid2 = m2['member_id']

            # Ensure member_id_a < member_id_b
            if mid1 > mid2:
                mid1, mid2 = mid2, mid1
                m1, m2 = m2, m1

            # Check email first (email wins)
            email1 = (m1.get('email') or '').strip()
            email2 = (m2.get('email') or '').strip()
            if email1 and email2 and email1.lower() == email2.lower():
                duplicates.append({
                    'member_id_a': mid1,
                    'member_id_b': mid2,
                    'reason': 'email'
                })
                continue

            # Check same birth date + name similarity
            if m1.get('birth_date') == m2.get('birth_date') and m1.get('birth_date'):
                name1 = normalize(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                name2 = normalize(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                dist = levenshtein(name1, name2)
                if dist <= 2:
                    duplicates.append({
                        'member_id_a': mid1,
                        'member_id_b': mid2,
                        'reason': 'name_birth'
                    })

    duplicates.sort(key=lambda d: (member_id_sort_key(d['member_id_a']), member_id_sort_key(d['member_id_b'])))
    return duplicates


def write_members_csv(members, path, today):
    """Write members_current.csv (F-01).
    Include all members (active and departed).
    """
    members.sort(key=lambda m: member_id_sort_key(m['member_id']))

    with open(path, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                      'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for m in members:
            writer.writerow({k: m.get(k, '') for k in fieldnames})


def write_duplicates_csv(duplicates, path):
    """Write duplicates.csv (F-02)."""
    with open(path, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['member_id_a', 'member_id_b', 'reason']
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for d in duplicates:
            writer.writerow(d)


def write_rejected_csv(rejected, path):
    """Write rejected_changes.csv (F-03)."""
    with open(path, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['change_id', 'member_id', 'field', 'reason']
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for r in rejected:
            writer.writerow(r)


def write_audit_csv(audit_lines, path, members, today):
    """Write audit.csv (F-04)."""
    members_by_id = {m['member_id']: m for m in members}

    audit_rows = []
    for a in audit_lines:
        member = members_by_id.get(a['member_id'], {})
        audit_rows.append({
            'date': a['date'],
            'change_id': a['change_id'],
            'member_id': a['member_id'],
            'field': a['field'],
            'old_value': a['old_value'],
            'new_value': a['new_value']
        })

    audit_rows.sort(key=lambda r: (r['date'], r['change_id']))

    with open(path, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for a in audit_rows:
            writer.writerow(a)
