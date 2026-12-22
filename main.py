#!/usr/bin/env python3
"""Sports Club Fee Management System."""

import csv
import os
import re
import sys
import unicodedata
from datetime import datetime, timedelta
from collections import defaultdict

REFERENCE_YEAR = 2026
REFERENCE_DATE = datetime(REFERENCE_YEAR, 12, 31)

ADULT_FEE = 120
CHILD_FEE = 60
STUDENT_PENSIONER_FEE = 80
FAMILY_CAP = 260
HALF_FEE_MONTH = 6


def load_members(path):
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['birth_date'] = datetime.strptime(row['birth_date'], '%Y-%m-%d')
            row['joined'] = datetime.strptime(row['joined'], '%Y-%m-%d')
            members.append(row)
    return members


def load_bank(path):
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['amount'] = float(row['amount'])
            row['date'] = datetime.strptime(row['date'], '%Y-%m-%d')
            payments.append(row)
    return payments


def calc_age(member, ref_year):
    birth = member['birth_date']
    age = ref_year - birth.year
    if (ref_year, birth.month, birth.day) > (ref_year, 12, 31):
        age -= 1
    return age


def calculate_fee(member):
    status = member['status'].strip().lower()
    if status == 'honorary':
        return 0
    age = calc_age(member, REFERENCE_YEAR)
    if status == 'student':
        base = STUDENT_PENSIONER_FEE
    elif status == 'pensioner':
        base = STUDENT_PENSIONER_FEE
    elif status == 'regular':
        base = CHILD_FEE if age < 18 else ADULT_FEE
    else:
        base = ADULT_FEE
    if member['joined'].month > HALF_FEE_MONTH:
        base = base / 2.0
    return base


def calculate_family_fees(members):
    families = defaultdict(list)
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            families[fid].append(m)
    member_fees = {}
    for m in members:
        member_fees[m['member_id']] = calculate_fee(m)
    for fid, fam in families.items():
        total = sum(member_fees[m['member_id']] for m in fam)
        if total > FAMILY_CAP:
            scale = FAMILY_CAP / total
            for m in fam:
                member_fees[m['member_id']] = round(member_fees[m['member_id']] * scale, 2)
    return member_fees


def normalize_name(name):
    name = name.lower().strip()
    name = re.sub(r'^(hr|fr|s|p|t|n|b|c|d|e|j|l|m|o|r|u|v|w|a|k|z)\.\s*', '', name)
    name = unicodedata.normalize('NFKD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def get_name_parts(name):
    """Get sorted set of name parts (first and last name)."""
    name = normalize_name(name)
    parts = name.split()
    return set(parts)


def extract_member_id(ref):
    m = re.search(r'(M\d+)', ref)
    return m.group(1) if m else None


def find_family_by_ref(ref, families):
    ref_lower = ref.lower()
    for fid, members in families.items():
        if not members:
            continue
        first = normalize_name(members[0]['name'])
        parts = first.split()
        if parts and parts[-1] in ref_lower:
            return members
    return []


def match_payment(payment, members, families):
    ref = payment['reference']
    sender = payment['sender']

    # Strategy 1: member ID in reference
    mid = extract_member_id(ref)
    if mid:
        for m in members:
            if m['member_id'] == mid:
                return [m['member_id']]

    # Strategy 2: family name in reference
    if 'familie' in ref.lower():
        fam = find_family_by_ref(ref, families)
        if fam:
            return [m['member_id'] for m in fam]

    # Strategy 3: sender name matching
    sender_norm = normalize_name(sender)
    sender_parts = get_name_parts(sender)

    for m in members:
        member_norm = normalize_name(m['name'])
        member_parts = get_name_parts(m['name'])

        # Exact match
        if sender_norm == member_norm:
            return [m['member_id']]

        # Sender is a single name (e.g., "Kunz", "Zimmermann") and it matches last name
        if len(sender_parts) == 1 and sender_parts & member_parts:
            return [m['member_id']]

        # Sender has multiple parts, check if last names match and first name is in member parts
        if len(sender_parts) >= 2:
            # Check if last name matches
            if sender_parts & member_parts:
                # At least one part matches (likely last name)
                sender_last = sender_parts - member_parts
                if not sender_last or sender_last <= member_parts:
                    return [m['member_id']]

        # Check reversed name order: "Baumann Kevin" vs "Kevin Baumann"
        if len(sender_parts) >= 2 and len(member_parts) >= 2:
            if sender_parts == member_parts:
                return [m['member_id']]

        # Partial match: sender name is contained in member name
        if sender_norm in member_norm or member_norm in sender_norm:
            return [m['member_id']]

    # Strategy 4: reference text matching
    ref_norm = normalize_name(ref)
    ref_parts = get_name_parts(ref)
    for m in members:
        member_norm = normalize_name(m['name'])
        member_parts = get_name_parts(m['name'])
        if ref_norm == member_norm:
            return [m['member_id']]
        if ref_parts & member_parts:
            return [m['member_id']]

    return []


def process(members, payments):
    member_fees = calculate_family_fees(members)
    families = defaultdict(list)
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            families[fid].append(m)
    member_payments = defaultdict(float)
    unmatched = []
    for payment in payments:
        matched = match_payment(payment, members, families)
        if matched:
            for mid in matched:
                member_payments[mid] += payment['amount']
        else:
            unmatched.append(payment)
    balances = {}
    for m in members:
        mid = m['member_id']
        owed = member_fees.get(mid, 0)
        paid = member_payments.get(mid, 0)
        balances[mid] = max(0, round(owed - paid, 2))
    return balances, unmatched, member_fees, member_payments


def write_owed_csv(members, balances, output_dir):
    path = os.path.join(output_dir, 'owed.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['member_id', 'amount'])
        for m in members:
            mid = m['member_id']
            bal = balances.get(mid, 0)
            if bal > 0:
                w.writerow([mid, f'{bal:.2f}'])


def generate_reminders(members, balances, output_dir):
    md = {m['member_id']: m for m in members}
    for mid, bal in balances.items():
        if bal <= 0:
            continue
        mem = md.get(mid)
        if not mem:
            continue
        name = mem['name']
        lp = os.path.join(output_dir, f'reminder_{mid}.txt')
        with open(lp, 'w', encoding='utf-8') as f:
            f.write(f'Erinnerung Beitrag {REFERENCE_YEAR}\n')
            f.write(f'Sehr geehrte(r) {name},\n')
            f.write(f'Sie haben noch {bal:.2f} CHF offen.\n')
            f.write(f'Bitte ueberweisen Sie den Betrag.\n')


def generate_summary(members, balances, member_fees, member_payments, unmatched, output_dir):
    md = {m['member_id']: m for m in members}
    cat_income = defaultdict(float)
    for mid, paid in member_payments.items():
        mem = md.get(mid)
        if mem:
            st = mem['status'].strip().lower()
            cat_income[st] += paid
    total_owed = sum(b for b in balances.values() if b > 0)
    total_paid = sum(member_payments.values())
    sp = os.path.join(output_dir, 'summary.txt')
    with open(sp, 'w', encoding='utf-8') as f:
        f.write(f'Jahresuebersicht {REFERENCE_YEAR}\n')
        f.write('=' * 40 + '\n')
        f.write('Einnahmen nach Kategorie:\n')
        for cat, amt in sorted(cat_income.items()):
            f.write(f'  {cat}: {amt:.2f} CHF\n')
        f.write(f'Gesamte Einnahmen: {total_paid:.2f} CHF\n')
        f.write(f'Offene Betraege: {total_owed:.2f} CHF\n')
        f.write('Nicht zuzuordnende Zahlungen:\n')
        for p in unmatched:
            f.write(f'  {p["date"].strftime("%Y-%m-%d")}: {p["amount"]:.2f} CHF von {p["sender"]} - {p["reference"]}\n')


def main():
    if len(sys.argv) != 4:
        print(f'Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>')
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = load_members(members_path)
    payments = load_bank(bank_path)
    balances, unmatched, member_fees, member_payments = process(members, payments)
    write_owed_csv(members, balances, output_dir)
    generate_reminders(members, balances, output_dir)
    generate_summary(members, balances, member_fees, member_payments, unmatched, output_dir)
    print(f'Done. Results in {output_dir}')


if __name__ == '__main__':
    main()
