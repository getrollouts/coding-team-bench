#!/usr/bin/env python3
"""Club Administration System - Main entry point."""
import sys
import os
import json
import csv
import re
import pandas as pd
import unicodedata
from datetime import date, datetime


def parse_date(s):
    """Parse a date string YYYY-MM-DD or None."""
    if not s or str(s).strip().lower() in ('nan', 'none', ''):
        return None
    try:
        parts = str(s).split('-')
        if len(parts) == 3:
            return date(int(parts[0]), int(parts[1]), int(parts[2]))
    except (ValueError, IndexError):
        pass
    return None


def date_str(d):
    if d is None:
        return ''
    return d.isoformat()


def safe_str(val):
    if val is None:
        return ''
    s = str(val).strip()
    if s.lower() in ('nan', 'none', ''):
        return ''
    return s


def round2(v):
    return round(float(v), 2)


def load_config(input_dir):
    with open(os.path.join(input_dir, 'config.json')) as f:
        return json.load(f)


def load_csv_required(input_dir, filename):
    path = os.path.join(input_dir, filename)
    df = pd.read_csv(path, dtype=str)
    return df


def load_csv_optional(input_dir, filename):
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str)


def write_csv_file(output_dir, filename, df, columns=None):
    if df.empty and len(df.columns) == 0:
        df = pd.DataFrame(columns=columns or [])
    if columns:
        df = df[columns]
    # Format float columns with 2 decimal places for fees
    if filename == 'fees.csv':
        float_cols = ['fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee']
        for col in float_cols:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: f"{float(x):.2f}")
    df.to_csv(os.path.join(output_dir, filename), index=False)


def normalize(text):
    """R-11: Normalise a text for comparisons."""
    if not text:
        return ''
    t = text.lower()
    t = t.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r'[^a-z]', ' ', t)
    t = re.sub(r' +', ' ', t).strip()
    return t


def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def anonymise_member(member_id, row):
    """Anonymize a deleted member's data."""
    anon = row.copy()
    anon['first_name'] = ''
    anon['last_name'] = ''
    anon['birth_date'] = ''
    anon['street'] = ''
    anon['zip'] = ''
    anon['city'] = ''
    anon['email'] = ''
    anon['iban'] = ''
    anon['status'] = ''
    anon['joined'] = ''
    anon['left'] = ''
    anon['member_id'] = member_id
    return anon


def apply_changes(members_df, changes_df, today_str):
    today = parse_date(today_str)
    members = members_df.copy()
    audit_lines = []
    rejected = []

    if changes_df.empty:
        return members, audit_lines, rejected

    changes_df = changes_df.copy()
    changes_df['date_parsed'] = changes_df['date'].apply(parse_date)
    changes_df = changes_df.sort_values(['date_parsed', 'change_id']).reset_index(drop=True)

    valid_fields = set(members.columns) - {'member_id'}

    for _, change in changes_df.iterrows():
        change_id = str(change['change_id'])
        change_date = change['date_parsed']
        member_id = str(change['member_id'])
        field = str(change['field'])
        new_value = safe_str(change['new_value'])

        if change_date is None or change_date > today:
            continue

        mask = members['member_id'] == member_id
        if not mask.any():
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_member'
            })
            continue

        if field == 'member_id' or field not in valid_fields:
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_field'
            })
            continue

        old_value = safe_str(members.loc[mask, field].values[0])
        members.loc[mask, field] = new_value
        audit_lines.append({
            'date': date_str(change_date),
            'change_id': change_id,
            'member_id': member_id,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })

    return members, audit_lines, rejected


def find_duplicates(members_df):
    rows = []
    member_list = members_df.to_dict('records')

    for i in range(len(member_list)):
        for j in range(i + 1, len(member_list)):
            m1 = member_list[i]
            m2 = member_list[j]
            mid1 = str(m1['member_id'])
            mid2 = str(m2['member_id'])

            email1 = safe_str(m1.get('email'))
            email2 = safe_str(m2.get('email'))

            if email1 and email2 and email1.lower() == email2.lower():
                a, b = (mid1, mid2) if mid1 < mid2 else (mid2, mid1)
                rows.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
                continue

            birth1 = safe_str(m1.get('birth_date'))
            birth2 = safe_str(m2.get('birth_date'))

            if birth1 and birth2 and birth1 == birth2:
                name1 = normalize(f"{m1.get('first_name', '')} {m1.get('last_name', '')}")
                name2 = normalize(f"{m2.get('first_name', '')} {m2.get('last_name', '')}")
                if len(name1) >= 3 and len(name2) >= 3 and levenshtein(name1, name2) <= 2:
                    a, b = (mid1, mid2) if mid1 < mid2 else (mid2, mid1)
                    rows.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})

    if rows:
        df = pd.DataFrame(rows)
        df = df.sort_values(['member_id_a', 'member_id_b']).reset_index(drop=True)
        return df
    return pd.DataFrame(columns=['member_id_a', 'member_id_b', 'reason'])


def get_status_on_date(member_id, status_changes, target_date):
    """Get the status of a member on a specific date."""
    if status_changes.empty:
        return None
    relevant = status_changes[
        (status_changes['member_id'] == str(member_id)) &
        (status_changes['date_parsed'] <= target_date)
    ]
    if not relevant.empty:
        last = relevant.iloc[-1]
        return safe_str(last.get('new_value'))
    return None


def get_fee_class(member_id, birth_date_str, target_date, status_changes, original_status):
    """Get fee class for a member on a specific date."""
    status = get_status_on_date(member_id, status_changes, target_date)
    if status is None:
        status = original_status

    birth_date = parse_date(birth_date_str)

    if status == 'honorary':
        return 'honorary'

    if birth_date:
        age = target_date.year - birth_date.year
        if birth_date.month > target_date.month or \
           (birth_date.month == target_date.month and birth_date.day > target_date.day):
            age -= 1
        if age < 18:
            return 'youth'

    if status == 'student':
        return 'student'

    if status == 'pensioner':
        return 'pensioner'
    if birth_date:
        age = target_date.year - birth_date.year
        if birth_date.month > target_date.month or \
           (birth_date.month == target_date.month and birth_date.day > target_date.day):
            age -= 1
        if age >= 65:
            return 'pensioner'

    return 'adult'


def compute_fees(members_df, original_status_map, config, discounts_df, changes_df):
    year = config['year']
    fees_config = config['fees']
    family_cap = config['family_cap']

    status_changes = pd.DataFrame()
    if not changes_df.empty:
        status_changes = changes_df[changes_df['field'] == 'status'].copy()
        status_changes['date_parsed'] = status_changes['date'].apply(parse_date)
        status_changes = status_changes[status_changes['date_parsed'].notna()]

    discount_map = {}
    if not discounts_df.empty:
        for _, row in discounts_df.iterrows():
            mid = str(row['member_id'])
            yr = int(row['year'])
            pct = float(row['percent'])
            discount_map[(mid, yr)] = pct

    fee_rows = []

    for _, member in members_df.iterrows():
        member_id = str(member['member_id'])
        joined = parse_date(member.get('joined'))
        left = parse_date(member.get('left'))
        original_status = safe_str(original_status_map.get(member_id))
        birth_date_str = safe_str(member.get('birth_date'))

        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)

        owes_h1 = False
        owes_h2 = False

        if joined is not None:
            if joined <= h1_end and (left is None or left >= h1_start):
                owes_h1 = True
            if joined <= h2_end and (left is None or left >= h2_start):
                owes_h2 = True
        else:
            owes_h1 = True
            owes_h2 = True

        if not owes_h1 and not owes_h2:
            continue

        if owes_h1:
            if joined is not None and joined > h1_start:
                h1_class_date = joined
            else:
                h1_class_date = h1_start
            class_h1 = get_fee_class(member_id, birth_date_str, h1_class_date, status_changes, original_status)
        else:
            class_h1 = ''

        if owes_h2:
            if joined is not None and joined > h2_start:
                h2_class_date = joined
            else:
                h2_class_date = h2_start
            class_h2 = get_fee_class(member_id, birth_date_str, h2_class_date, status_changes, original_status)
        else:
            class_h2 = ''

        fee_h1 = 0.0
        fee_h2 = 0.0

        if owes_h1:
            fee_h1 = round2(fees_config.get(class_h1, 120) / 2)
        if owes_h2:
            fee_h2 = round2(fees_config.get(class_h2, 120) / 2)

        annual_fee = round2(fee_h1 + fee_h2)

        discount_pct = 0.0
        if (member_id, year) in discount_map:
            discount_pct = discount_map[(member_id, year)]
        discount = round2(annual_fee * discount_pct / 100)

        fee_rows.append({
            'member_id': member_id,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.0,
            'fee': round2(annual_fee - discount)
        })

    fees_df = pd.DataFrame(fee_rows)

    # Apply family cap
    if 'family_id' in members_df.columns:
        member_family = dict(zip(members_df['member_id'], members_df['family_id']))
        family_fees = {}
        for idx2, row in fees_df.iterrows():
            mid = str(row['member_id'])
            fid = str(member_family.get(mid, ''))
            if fid and fid != 'nan' and fid != '':
                family_fees.setdefault(fid, []).append((idx2, row))

        for fid, fee_rows_list in family_fees.items():
            total = sum(r['fee'] for _, r in fee_rows_list)
            cap = family_cap
            if total > cap:
                # Sort by youngest first (latest birth date, higher member_id for ties)
                member_info = []
                for idx2, r in fee_rows_list:
                    mid = r['member_id']
                    mrow = members_df[members_df['member_id'] == mid]
                    if not mrow.empty:
                        bd = mrow.iloc[0]['birth_date']
                        member_info.append((idx2, r, bd, str(mid)))
                    else:
                        member_info.append((idx2, r, '9999-12-31', str(mid)))
                
                # Sort: youngest first (latest birth date desc, then higher member_id desc)
                member_info.sort(key=lambda x: (x[2], x[3]), reverse=True)
                
                reduction_needed = round2(total - cap)
                for idx2, r, _, _ in member_info:
                    if reduction_needed <= 0:
                        break
                    fr = round2(min(r['fee'], reduction_needed))
                    fees_df.loc[idx2, 'family_reduction'] = round2(r.get('family_reduction', 0) + fr)
                    fees_df.loc[idx2, 'fee'] = round2(r['fee'] - fr)
                    reduction_needed = round2(reduction_needed - fr)

    return fees_df




def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    os.makedirs(output_dir, exist_ok=True)

    config = load_config(input_dir)
    today_str = config['today']

    members_df = load_csv_required(input_dir, 'members.csv')
    changes_df = load_csv_optional(input_dir, 'member_changes.csv')

    # Save original status before applying changes
    original_status_map = dict(zip(members_df['member_id'], members_df['status']))

    members_current, audit_lines, rejected_changes = apply_changes(members_df, changes_df, today_str)

    # Filter out members with joined > today
    if 'joined' in members_current.columns:
        mask = members_current['joined'].apply(lambda x: parse_date(x) is None or parse_date(x) <= parse_date(today_str))
        members_current = members_current[mask]

    # Remove internal column before writing
    members_current = members_current.drop(columns=['_original_status'], errors='ignore')

    write_csv_file(output_dir, 'members_current.csv', members_current)

    rejected_df = pd.DataFrame(rejected_changes, columns=['change_id', 'member_id', 'field', 'reason'])
    write_csv_file(output_dir, 'rejected_changes.csv', rejected_df, columns=['change_id', 'member_id', 'field', 'reason'])

    audit_df = pd.DataFrame(audit_lines)
    write_csv_file(output_dir, 'audit.csv', audit_df)

    duplicates_df = find_duplicates(members_current)
    write_csv_file(output_dir, 'duplicates.csv', duplicates_df, columns=['member_id_a', 'member_id_b', 'reason'])

    discounts_df = load_csv_optional(input_dir, 'discounts.csv')
    fees_df = compute_fees(members_current, original_status_map, config, discounts_df, changes_df)
    write_csv_file(output_dir, 'fees.csv', fees_df)

    print(f"Processing complete. Output written to {output_dir}")


def run(input_dir, output_dir):
    import sys
    sys.argv = ['', input_dir, output_dir]
    main()

if __name__ == '__main__':
    main()
