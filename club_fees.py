#!/usr/bin/env python3
import csv
import os
import re
import sys
from datetime import datetime
from collections import defaultdict


def normalize_name_v2(name):
    if not name:
        return ""
    name = name.lower().strip()
    for p in ['hr. ', 'fr. ', 'dr. ', 'prof. ', 's. ', 'n. ']:
        if name.startswith(p):
            name = name[len(p):]
            break
    name = name.replace(chr(252), 'ue').replace(chr(246), 'oe').replace(chr(228), 'ae')
    name = name.replace(chr(220), 'Ue').replace(chr(214), 'Oe').replace(chr(196), 'Ae')
    name = name.replace(chr(223), 'ss')
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def parse_members(filepath):
    members = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = {
                'member_id': row['member_id'].strip(),
                'name': row['name'].strip(),
                'birth_date': datetime.strptime(row['birth_date'].strip(), '%Y-%m-%d'),
                'address': row['address'].strip(),
                'email': row['email'].strip(),
                'joined': datetime.strptime(row['joined'].strip(), '%Y-%m-%d'),
                'family_id': row['family_id'].strip() if row['family_id'].strip() else None,
                'status': row['status'].strip(),
            }
            members.append(member)
    return members


def parse_bank(filepath):
    payments = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = {
                'date': datetime.strptime(row['date'].strip(), '%Y-%m-%d'),
                'amount': float(row['amount'].strip()),
                'sender': row['sender'].strip(),
                'reference': row['reference'].strip(),
            }
            payments.append(payment)
    return payments


def get_fee_year(payments):
    if payments:
        return max(p['date'].year for p in payments)
    return 2026


def is_child(member, fee_year):
    birth = member['birth_date']
    if birth.month == 1 and birth.day == 1:
        age = fee_year - birth.year
    else:
        age = fee_year - birth.year - 1
    return age < 18


def is_late_joiner(member, fee_year):
    joined = member['joined']
    return joined.year == fee_year and (joined.month > 6 or (joined.month == 6 and joined.day > 30))


def calculate_individual_fee(member, fee_year):
    status = member['status']
    if status == 'honorary':
        return 0.0
    if status == 'student':
        base = 80.0
    elif status == 'pensioner':
        base = 80.0
    else:
        if is_child(member, fee_year):
            base = 60.0
        else:
            base = 120.0
    if is_late_joiner(member, fee_year):
        base = base / 2.0
    return base


def apply_family_cap(members_by_family, fees):
    capped_fees = dict(fees)
    for family_id, member_ids in members_by_family.items():
        if not family_id:
            continue
        family_fees = {}
        total = 0.0
        for mid in member_ids:
            if mid in fees:
                family_fees[mid] = fees[mid]
                total += fees[mid]
        if total > 260.0:
            for mid in family_fees:
                capped_fees[mid] = fees[mid] * (260.0 / total)
    return capped_fees


def extract_member_id_from_reference(reference):
    match = re.search(r'M\d+', reference)
    if match:
        return match.group()
    return None


def extract_family_from_reference(reference, members):
    ref_lower = reference.lower()
    match = re.search(r'(?:familie|family)\s+(\w+)', ref_lower)
    if match:
        family_name = match.group(1).lower()
        for member in members:
            member_name = normalize_name_v2(member['name'])
            if family_name in member_name:
                if member['family_id']:
                    return member['family_id']
    return None


def simple_edit_distance(a, b):
    if len(a) > len(b):
        a, b = b, a
    if len(b) == 0:
        return len(a)
    prev = list(range(len(a) + 1))
    for i, cb in enumerate(b, 1):
        curr = [i] + [0] * len(a)
        for j, ca in enumerate(a, 1):
            if ca == cb:
                curr[j] = prev[j - 1]
            else:
                curr[j] = 1 + min(prev[j - 1], prev[j], curr[j - 1])
        prev = curr
    return prev[len(a)]


def match_sender_to_member(sender, members):
    sender_normalized = normalize_name_v2(sender)
    sender_normalized = re.sub(r'^(familie|family)\s+', '', sender_normalized)
    candidates = []
    for member in members:
        member_normalized = normalize_name_v2(member['name'])
        member_parts = member_normalized.split()
        sender_parts = sender_normalized.split()
        if member_normalized == sender_normalized:
            candidates.append((member, 10))
            continue
        if all(part in member_normalized for part in sender_parts) and len(sender_parts) >= 2:
            candidates.append((member, 8))
            continue
        if len(sender_parts) == 2:
            reversed_name = sender_parts[1] + ' ' + sender_parts[0]
            if reversed_name == member_normalized:
                candidates.append((member, 9))
                continue
        if sender_parts and member_parts:
            if sender_parts[-1] == member_parts[-1]:
                candidates.append((member, 5))
                continue
        if len(sender_parts) == 2 and len(sender_parts[0]) == 1 and sender_parts[0] + '.' in sender:
            if sender_parts[1] == member_parts[-1]:
                candidates.append((member, 7))
                continue
    # Fuzzy matching: check for small edit distance on last names
    if len(sender_parts) >= 1 and len(member_parts) >= 1:
        for member in members:
            member_normalized = normalize_name_v2(member['name'])
            member_parts2 = member_normalized.split()
            sender_parts2 = sender_normalized.split()
            if len(member_parts2) >= 2 and len(sender_parts2) >= 2:
                if simple_edit_distance(member_parts2[-1], sender_parts2[-1]) <= 1:
                    candidates.append((member, 4))
    if candidates:
        candidates.sort(key=lambda x: -x[1])
        return candidates[0][0]
    return None


def match_payment(payment, members):
    reference = payment['reference']
    sender = payment['sender']
    member_id = extract_member_id_from_reference(reference)
    if member_id:
        for member in members:
            if member['member_id'] == member_id:
                return {'type': 'individual', 'member': member, 'amount': payment['amount']}
    family_id = extract_family_from_reference(reference, members)
    if family_id:
        family_members = [m for m in members if m['family_id'] == family_id]
        if family_members:
            return {'type': 'family', 'family_id': family_id, 'members': family_members, 'amount': payment['amount']}
    # Check if reference contains "Familie" without a specific family name
    ref_lower = reference.lower()
    if 'familie' in ref_lower or 'family' in ref_lower:
        # Try to find family by sender name matching
        sender_norm = normalize_name_v2(sender)
        for member in members:
            member_name = normalize_name_v2(member['name'])
            if member['family_id'] and member_name == sender_norm:
                family_id2 = member['family_id']
                family_members = [m for m in members if m['family_id'] == family_id2]
                if family_members:
                    return {'type': 'family', 'family_id': family_id2, 'members': family_members, 'amount': payment['amount']}
    member = match_sender_to_member(sender, members)
    if member:
        return {'type': 'individual', 'member': member, 'amount': payment['amount']}
    return {'type': 'unassignable', 'amount': payment['amount'], 'sender': sender, 'reference': reference}


def process_fees(members, payments):
    fee_year = get_fee_year(payments)
    fees = {}
    for member in members:
        fees[member['member_id']] = calculate_individual_fee(member, fee_year)
    members_by_family = defaultdict(list)
    for member in members:
        if member['family_id']:
            members_by_family[member['family_id']].append(member['member_id'])
    fees = apply_family_cap(members_by_family, fees)
    amounts_owed = dict(fees)
    payments_by_member = defaultdict(float)
    unassignable_payments = []
    for payment in payments:
        result = match_payment(payment, members)
        if result['type'] == 'individual':
            member_id = result['member']['member_id']
            payments_by_member[member_id] += result['amount']
        elif result['type'] == 'family':
            family_members = result['members']
            family_total_owed = sum(fees[m['member_id']] for m in family_members)
            if family_total_owed > 0:
                for member in family_members:
                    member_fee = fees[member['member_id']]
                    share = member_fee / family_total_owed * result['amount']
                    payments_by_member[member['member_id']] += share
            else:
                unassignable_payments.append(result)
        elif result['type'] == 'unassignable':
            unassignable_payments.append(result)
    for member in members:
        member_id = member['member_id']
        owed = amounts_owed[member_id] - payments_by_member[member_id]
        amounts_owed[member_id] = round(owed, 2)
        if amounts_owed[member_id] < 0:
            amounts_owed[member_id] = 0.0
    return amounts_owed, unassignable_payments


def write_owed_csv(amounts_owed, filepath):
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for member_id in sorted(amounts_owed.keys()):
            amount = amounts_owed[member_id]
            if amount > 0:
                writer.writerow([member_id, f'{amount:.2f}'])


def write_reminder_letters(amounts_owed, members, output_dir, fee_year):
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    member_lookup = {m['member_id']: m for m in members}
    for member_id, amount in sorted(amounts_owed.items()):
        if amount > 0:
            member = member_lookup.get(member_id)
            if member:
                letter_path = os.path.join(letters_dir, member_id + '.txt')
                with open(letter_path, 'w', encoding='utf-8') as f:
                    f.write('Erinnerung ' + str(fee_year) + chr(10))
                    f.write(chr(10))
                    f.write('Sehr geehrte(r) ' + member['name'] + ',' + chr(10))
                    f.write(chr(10))
                    f.write('Sie haben noch ' + f'{amount:.2f}' + ' CHF offen.' + chr(10))
                    f.write(chr(10))
                    f.write('Freundliche Gruesse' + chr(10))
                    f.write('Der Sportklub' + chr(10))


def write_summary(amounts_owed, members, payments, unassignable_payments, fee_year, output_dir):
    summary_path = os.path.join(output_dir, 'summary.txt')
    total_outstanding = sum(a for a in amounts_owed.values() if a > 0)
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write('Jahresbericht ' + str(fee_year) + chr(10))
        f.write('=' * 40 + chr(10))
        f.write('Total outstanding: ' + f'{total_outstanding:.2f}' + ' CHF' + chr(10))
        f.write('Unassignable payments:' + chr(10))
        for up in unassignable_payments:
            f.write('  ' + f'{up[chr(97)+chr(109)+chr(111)+chr(117)+chr(110)+chr(116)]:.2f}' + chr(10))


def main():
    if len(sys.argv) != 4:
        print('Usage: club_fees.py <members.csv> <bank.csv> <output_dir>', file=sys.stderr)
        sys.exit(1)
    members_file = sys.argv[1]
    bank_file = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = parse_members(members_file)
    payments = parse_bank(bank_file)
    fee_year = get_fee_year(payments)
    amounts_owed, unassignable_payments = process_fees(members, payments)
    write_owed_csv(amounts_owed, os.path.join(output_dir, 'owed.csv'))
    write_reminder_letters(amounts_owed, members, output_dir, fee_year)
    write_summary(amounts_owed, members, payments, unassignable_payments, fee_year, output_dir)
    print('Processing complete. Fee year:', fee_year)
    print('Output written to', output_dir)


if __name__ == '__main__':
    main()
