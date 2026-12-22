#!/usr/bin/env python3
"""Sports Club Fee Management System"""
import sys
import os
import csv
import re
from datetime import datetime, date
from collections import defaultdict

CURRENT_YEAR = 2026

def read_members(path):
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['member_id'] = row['member_id'].strip()
            row['name'] = row['name'].strip()
            row['birth_date'] = row['birth_date'].strip()
            row['address'] = row['address'].strip()
            row['email'] = row['email'].strip()
            row['joined'] = row['joined'].strip()
            row['family_id'] = row['family_id'].strip()
            row['status'] = row['status'].strip()
            members.append(row)
    return members

def read_bank(path):
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['date'] = row['date'].strip()
            row['amount'] = float(row['amount'].strip())
            row['sender'] = row['sender'].strip()
            row['reference'] = row['reference'].strip()
            payments.append(row)
    return payments

def calculate_age(birth_date_str, year):
    bd = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    return year - bd.year

def calculate_fee(member):
    status = member['status']
    if status == 'honorary':
        return 0.0
    birth_date = member['birth_date']
    joined_date = member['joined']
    age = calculate_age(birth_date, CURRENT_YEAR)
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    elif age < 18:
        base_fee = 60.0
    else:
        base_fee = 120.0
    joined_dt = datetime.strptime(joined_date, '%Y-%m-%d').date()
    cut_off = date(CURRENT_YEAR, 6, 30)
    if joined_dt > cut_off:
        base_fee = base_fee / 2.0
    return base_fee

def normalize_name(name):
    name = name.lower().strip()
    # Handle umlauts - also handle ue/oe/ae as umlaut variants
    name = name.replace('\u00fc', 'u').replace('\u00f6', 'o').replace('\u00e4', 'a')
    name = name.replace('\u00dc', 'u').replace('\u00d6', 'o').replace('\u00c4', 'a')
    name = name.replace('\u00df', 'ss')
    # Handle umlaut variants written as ue, oe, ae
    name = name.replace('ue', 'u').replace('oe', 'o').replace('ae', 'a')
    name = re.sub(r'[^\w\s]', ' ', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def split_name(name):
    name = normalize_name(name)
    parts = name.split()
    # Only drop actual titles, not initials like "S."
    titles = ['hr', 'frau', 'fr', 'herr']
    if parts and parts[0].lower() in titles:
        parts = parts[1:]
    return [p for p in parts if p]

def find_member_id_in_reference(reference):
    match = re.search(r'M(\d{3})', reference)
    if match:
        return 'M' + match.group(1)
    return None

def find_family_in_reference(reference, members):
    ref_lower = reference.lower()
    match = re.search(r'familie\s+(\w+)', ref_lower)
    if match:
        family_name = match.group(1)
        for m in members:
            if m['family_id']:
                norm = normalize_name(m['name'])
                parts = norm.split()
                if parts and family_name.lower() in parts[-1].lower():
                    return m['family_id']
    return None

def find_first_name_in_reference(reference, members):
    ref_lower = reference.lower()
    # Look for first name in reference like "Beitrag Urs"
    match = re.search(r'(?:beitrag|mitglied|familie|zahl|teil|rest|teilzahlung)\s+(\w+)', ref_lower)
    if match:
        fname = match.group(1).lower()
        for m in members:
            if m['status'] == 'honorary':
                continue
            member_parts = split_name(m['name'])
            if member_parts and member_parts[0].lower() == fname:
                return m['member_id']
    return None

def match_sender_to_member(sender, members):
    sender_parts = split_name(sender)
    if not sender_parts:
        return []
    matched = []
    for m in members:
        if m['status'] == 'honorary':
            continue
        member_parts = split_name(m['name'])
        if not member_parts:
            continue
        
        # Strategy 1: Exact match of all parts
        if sender_parts == member_parts:
            matched.append(m['member_id'])
            continue
        
        # Strategy 2: Last name matches, with first name matching
        sender_last = sender_parts[-1] if sender_parts else ''
        member_last = member_parts[-1] if member_parts else ''
        
        if sender_last == member_last:
            if len(sender_parts) >= 2 and len(member_parts) >= 2:
                # Check if any sender first name matches any member first name
                sender_firsts = sender_parts[:-1]
                member_firsts = member_parts[:-1]
                match_found = False
                for sf in sender_firsts:
                    for mf in member_firsts:
                        if sf == mf or sf in mf or mf in sf:
                            match_found = True
                            break
                    if match_found:
                        break
                if match_found:
                    matched.append(m['member_id'])
            elif len(sender_parts) == 1:
                # Single word that matches last name - could be just last name
                # Only match if there's a unique last name
                last_name_matches = [mm for mm in members if mm['family_id'] or normalize_name(mm['name']).split()[-1] == sender_last]
                if len(last_name_matches) == 1:
                    matched.append(m['member_id'])
        
        # Strategy 3: Reverse order matching (Baumann Kevin -> Kevin Baumann)
        if len(sender_parts) >= 2 and len(member_parts) >= 2:
            if sender_parts[0] == member_parts[-1] and sender_parts[-1] == member_parts[0]:
                if m['member_id'] not in matched:
                    matched.append(m['member_id'])
    return matched

def match_payment_to_member(payment, members):
    reference = payment['reference']
    sender = payment['sender']
    # Strategy 1: Look for member ID in reference
    member_id = find_member_id_in_reference(reference)
    if member_id:
        return [member_id]
    # Strategy 2: Look for family name in reference
    family_id = find_family_in_reference(reference, members)
    if family_id:
        return [m['member_id'] for m in members if m['family_id'] == family_id]
    # Strategy 3: Look for first name in reference
    member_id = find_first_name_in_reference(reference, members)
    if member_id:
        return [member_id]
    # Strategy 4: Try to match sender name to member name
    matched_members = match_sender_to_member(sender, members)
    return matched_members

def get_category(member):
    status = member['status']
    if status == 'honorary':
        return 'Honorary'
    if status == 'student':
        return 'Student'
    if status == 'pensioner':
        return 'Pensioner'
    age = calculate_age(member['birth_date'], CURRENT_YEAR)
    if age < 18:
        return 'Child/Teen'
    return 'Adult'

def main():
    if len(sys.argv) != 4:
        print('Usage: python club_fees.py <members.csv> <bank.csv> <output_dir>')
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = read_members(members_path)
    payments = read_bank(bank_path)
    member_fees = {}
    for m in members:
        fee = calculate_fee(m)
        member_fees[m['member_id']] = {
            'name': m['name'],
            'fee': fee,
            'status': m['status'],
            'family_id': m['family_id'],
            'email': m['email'],
            'paid': 0.0,
            'category': get_category(m)
        }
    # Apply family cap
    families = defaultdict(list)
    for mid, info in member_fees.items():
        if info['family_id']:
            families[info['family_id']].append(mid)
    for family_id, member_ids in families.items():
        total_fee = sum(member_fees[mid]['fee'] for mid in member_ids)
        if total_fee > 260.0:
            scale = 260.0 / total_fee
            for mid in member_ids:
                member_fees[mid]['fee'] = round(member_fees[mid]['fee'] * scale, 2)
    # Match payments
    unmatched_payments = []
    for payment in payments:
        matched = match_payment_to_member(payment, members)
        if matched:
            for mid in matched:
                if member_fees[mid]['fee'] > 0:
                    remaining_to_pay = member_fees[mid]['fee'] - member_fees[mid]['paid']
                    if remaining_to_pay > 0:
                        payment_amount = min(payment['amount'], remaining_to_pay)
                        member_fees[mid]['paid'] += payment_amount
                        payment['amount'] -= payment_amount
                    if payment['amount'] <= 0.01:
                        break
        else:
            unmatched_payments.append(payment)
    # Calculate what each member owes
    owed = {}
    for mid, info in member_fees.items():
        amount_owed = round(info['fee'] - info['paid'], 2)
        if amount_owed > 0.01:
            owed[mid] = amount_owed
    # Write owed.csv
    owed_path = os.path.join(output_dir, 'owed.csv')
    with open(owed_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, owed[mid]])
    # Generate reminder letters
    for mid, amount in owed.items():
        info = member_fees[mid]
        letter_path = os.path.join(output_dir, 'reminder_' + mid + '.txt')
        with open(letter_path, 'w', encoding='utf-8') as f:
            f.write('Dear ' + info['name'] + ',\n\n')
            f.write('This is a friendly reminder that you still owe ' + str(round(amount, 2)) + ' for the year ' + str(CURRENT_YEAR) + '.\n\n')
            f.write('Please send your payment as soon as possible.\n\n')
            f.write('Thank you,\n')
            f.write('Your Sports Club Treasurer\n')
    # Write summary
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write('Yearly Summary for ' + str(CURRENT_YEAR) + '\n')
        f.write('=' * 40 + '\n\n')
        f.write('Income by Category:\n')
        category_income = defaultdict(float)
        for mid, info in member_fees.items():
            category_income[info['category']] += info['paid']
        for cat in sorted(category_income.keys()):
            f.write('  ' + cat + ': ' + str(round(category_income[cat], 2)) + '\n')
        f.write('\n')
        f.write('Still Outstanding:\n')
        total_owed = sum(owed.values())
        f.write('  Total owed: ' + str(round(total_owed, 2)) + '\n')
        f.write('\n')
        f.write('Unmatched Payments:\n')
        for p in unmatched_payments:
            f.write('  ' + p['date'] + ': ' + str(p['amount']) + ' from ' + p['sender'] + ' (' + p['reference'] + ')\n')
    # Write unmatched payments log
    unmatched_path = os.path.join(output_dir, 'unmatched.csv')
    with open(unmatched_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['date', 'amount', 'sender', 'reference'])
        for p in unmatched_payments:
            writer.writerow([p['date'], p['amount'], p['sender'], p['reference']])
    print('Processing complete. Results written to ' + output_dir)
    print('  Members processed: ' + str(len(members)))
    print('  Payments matched: ' + str(len(payments) - len(unmatched_payments)))
    print('  Unmatched payments: ' + str(len(unmatched_payments)))
    print('  Members still owed: ' + str(len(owed)))

if __name__ == '__main__':
    main()
