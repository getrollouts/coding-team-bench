import sys
import os
import csv
import re
import shutil
from datetime import datetime, timedelta
from collections import defaultdict
import tempfile

def atomic_write(filepath, content):
    """Write content to a file atomically."""
    dirpath = os.path.dirname(filepath) or '.'
    fd, tmp_path = tempfile.mkstemp(dir=dirpath)
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(content)
        shutil.move(tmp_path, filepath)
    except:
        os.unlink(tmp_path)
        raise

def load_members(path):
    members = []
    with open(path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(row)
    return members

def load_bank(path):
    payments = []
    with open(path, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['amount'] = float(row['amount'])
            row['date'] = datetime.strptime(row['date'], '%Y-%m-%d')
            payments.append(row)
    return payments

def calculate_age(birth_date_str, year=2026):
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
    jan1 = datetime(year, 1, 1)
    age = jan1.year - birth_date.year
    if (jan1.month, jan1.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def calculate_fee(member, year=2026):
    status = member.get('status', 'regular').strip().lower()
    if status == 'honorary':
        return 0.0
    age = calculate_age(member['birth_date'], year)
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    elif status == 'regular' and age < 18:
        base_fee = 60.0
    else:
        base_fee = 120.0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    if joined_date.year == year and joined_date.month > 6:
        base_fee = base_fee / 2.0
    return base_fee

def normalize_name(name):
    if not name:
        return ''
    name = name.lower().strip()
    name = re.sub(r'^(hr|fr|fra|mr|mrs|ms|miss|dr|prof|herr|frau|sir)\.?\s*', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name

def extract_member_id(reference):
    if not reference:
        return None
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None

def extract_family_name(reference):
    if not reference:
        return None, False
    ref_lower = reference.lower()
    match = re.search(r'(?:familie|family)\s+([a-z\u00e0-\uffff]+)', ref_lower)
    if match:
        return normalize_name(match.group(1)), True
    if re.search(r'\bfamilie\b|\bfamily\b', ref_lower):
        return None, True
    return None, False

def find_member_by_name(sender_normalized, members, member_fees, families, exclude_families=None):
    if exclude_families is None:
        exclude_families = set()
    for m in members:
        member_name_normalized = normalize_name(m['name'])
        if member_name_normalized == sender_normalized:
            return m['member_id']
    sender_parts = sender_normalized.split()
    for m in members:
        if m.get('family_id') and m['family_id'] in exclude_families:
            continue
        member_name_normalized = normalize_name(m['name'])
        member_parts = member_name_normalized.split()
        for sp in sender_parts:
            for mp in member_parts:
                if len(sp) > 2 and sp in mp:
                    return m['member_id']
    return None

def find_family_for_sender(sender_normalized, members, families):
    for m in members:
        member_name_normalized = normalize_name(m['name'])
        if m.get('family_id') and m['family_id'] in families:
            if member_name_normalized == sender_normalized:
                return m['family_id']
            member_parts = member_name_normalized.split()
            sender_parts = sender_normalized.split()
            for sp in sender_parts:
                for mp in member_parts:
                    if len(sp) > 2 and sp in mp:
                        return m['family_id']
    return None

def match_payment(members, member_fees, families, payment):
    ref = payment.get('reference', '')
    sender = payment.get('sender', '')
    sender_normalized = normalize_name(sender)

    member_id = extract_member_id(ref)
    if member_id and member_id in member_fees:
        return member_id, False

    family_name, is_family_ref = extract_family_name(ref)
    if family_name and is_family_ref:
        for m in members:
            if m.get('family_id'):
                name_norm = normalize_name(m['name'])
                if name_norm.startswith(family_name) or family_name in name_norm:
                    fid = m['family_id']
                    family_members = [mid for mid in families[fid]]
                    return family_members, True
        if sender_normalized:
            fid = find_family_for_sender(sender_normalized, members, families)
            if fid and fid in families:
                return [mid for mid in families[fid]], True

    if is_family_ref and sender_normalized:
        fid = find_family_for_sender(sender_normalized, members, families)
        if fid and fid in families:
            return [mid for mid in families[fid]], True

    if sender_normalized:
        individual_id = find_member_by_name(sender_normalized, members, member_fees, families)
        if individual_id is not None:
            return individual_id, False

    return None, False

def process_club(members_path, bank_path, output_dir):
    year = 2026
    members = load_members(members_path)
    payments = load_bank(bank_path)

    families = defaultdict(list)
    for m in members:
        if m.get('family_id'):
            families[m['family_id']].append(m['member_id'])

    member_fees = {}
    for m in members:
        mid = m['member_id']
        fee = calculate_fee(m, year)
        member_fees[mid] = {
            'fee': fee,
            'family_id': m.get('family_id'),
            'name': m['name'],
            'status': m.get('status', 'regular')
        }

    for family_id, member_ids in families.items():
        total_fee = sum(member_fees[mid]['fee'] for mid in member_ids)
        if total_fee > 260:
            if total_fee > 0:
                ratio = 260.0 / total_fee
                for mid in member_ids:
                    member_fees[mid]['fee'] = member_fees[mid]['fee'] * ratio

    member_payments = defaultdict(float)
    unmatched_payments = []

    for payment in payments:
        matched_ids, is_family = match_payment(members, member_fees, families, payment)
        if matched_ids is not None:
            if is_family:
                total_fee = sum(member_fees[mid]['fee'] for mid in matched_ids)
                if total_fee > 0:
                    for mid in matched_ids:
                        proportion = member_fees[mid]['fee'] / total_fee
                        member_payments[mid] += payment['amount'] * proportion
            else:
                member_payments[matched_ids] += payment['amount']
        else:
            unmatched_payments.append(payment)

    owed = {}
    for mid, info in member_fees.items():
        amount_owed = info['fee'] - member_payments.get(mid, 0)
        if amount_owed > 0.01:
            owed[mid] = round(amount_owed, 2)

    owed_lines = ['member_id,amount']
    for mid in sorted(owed.keys()):
        owed_lines.append(f'{mid},{owed[mid]}')
    owed_csv = '\n'.join(owed_lines) + '\n'

    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    atomic_write(os.path.join(output_dir, 'owed.csv'), owed_csv)

    for mid, amount in sorted(owed.items()):
        info = member_fees[mid]
        name = info['name']
        email = ''
        for m in members:
            if m['member_id'] == mid:
                email = m.get('email', '')
                break
        letter_lines = [
            f'Dear {name},',
            '',
            f'This is a friendly reminder that you still owe {amount:.2f} CHF for the year {year}.',
            '',
            'Please make your payment as soon as possible.',
            '',
            'Thank you!',
            'The Club Treasurer',
        ]
        letter = '\n'.join(letter_lines) + '\n'
        letter_path = os.path.join(output_dir, f'reminder_{mid}.txt')
        atomic_write(letter_path, letter)

    summary_lines = []
    summary_lines.append(f'Yearly Summary for {year}')
    summary_lines.append('=' * 40)
    summary_lines.append('')
    summary_lines.append('Income per category:')
    regular_income = 0
    youth_income = 0
    student_income = 0
    pensioner_income = 0
    honorary_income = 0
    for mid, info in member_fees.items():
        status = info['status']
        if status == 'regular':
            age = calculate_age(next(m['birth_date'] for m in members if m['member_id'] == mid), year)
            if age < 18:
                youth_income += info['fee']
            else:
                regular_income += info['fee']
        elif status == 'student':
            student_income += info['fee']
        elif status == 'pensioner':
            pensioner_income += info['fee']
        elif status == 'honorary':
            honorary_income += info['fee']
    summary_lines.append(f'  Regular adults: {regular_income:.2f}')
    summary_lines.append(f'  Youth: {youth_income:.2f}')
    summary_lines.append(f'  Students: {student_income:.2f}')
    summary_lines.append(f'  Pensioners: {pensioner_income:.2f}')
    summary_lines.append(f'  Honorary: {honorary_income:.2f}')
    summary_lines.append('')
    total_owed = sum(owed.values())
    summary_lines.append(f'Total outstanding: {total_owed:.2f}')
    summary_lines.append('')
    summary_lines.append('Unmatched payments:')
    for p in unmatched_payments:
        summary_lines.append(f'  {p["date"].strftime("%Y-%m-%d")}: {p["amount"]:.2f} from {p["sender"]} ({p["reference"]})')
    summary = '\n'.join(summary_lines) + '\n'
    summary_path = os.path.join(output_dir, 'summary.txt')
    atomic_write(summary_path, summary)

    print(f'Processing complete. {len(owed)} members still owe money.')
    print(f'Total owed: {total_owed:.2f}')
    print(f'Unmatched payments: {len(unmatched_payments)}')

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f'Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>')
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    process_club(members_path, bank_path, output_dir)
