#!/usr/bin/env python3
import csv
import os
import re
import sys
import unicodedata
from datetime import datetime
from collections import defaultdict

CURRENT_YEAR = 2026
FAMILY_CAP = 260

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
            row['family_id'] = row['family_id'].strip() if row['family_id'] else ''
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

def calculate_fee(member, current_year=CURRENT_YEAR):
    status = member['status']
    if status == 'honorary':
        return 0.0
    birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d')
    age = current_year - birth_date.year
    birthday_this_year = datetime(current_year, birth_date.month, birth_date.day)
    reference_date = datetime(current_year, 12, 31)
    if birthday_this_year >= reference_date:
        age -= 1
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    elif age < 18:
        base_fee = 60.0
    else:
        base_fee = 120.0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    if joined_date > datetime(current_year, 6, 30):
        base_fee = base_fee / 2.0
    return base_fee

def normalize_for_match(name):
    name = name.lower().strip()
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r'^hr[.]?\s*', '', name)
    name = re.sub(r'^fra[.]?\s*', '', name)
    name = re.sub(r'^dr[.]?\s*', '', name)
    return name

def split_name_for_match(name):
    return normalize_for_match(name).split()

def words_similar(w1, w2):
    if w1 == w2:
        return True
    w1_n = w1.replace("ue", "u").replace("ae", "a").replace("oe", "o")
    w2_n = w2.replace("ue", "u").replace("ae", "a").replace("oe", "o")
    if w1_n == w2_n:
        return True
    if w1.startswith(w2) or w2.startswith(w1):
        return True
    if len(w1) == len(w2) + 1 and w1.startswith(w2) and w1[-1] == "t":
        return True
    if len(w2) == len(w1) + 1 and w2.startswith(w1) and w2[-1] == "t":
        return True
    return False

def match_name(sender, member_name):
    """Match a sender name to a member name."""
    sender_parts = split_name_for_match(sender)
    member_parts = split_name_for_match(member_name)
    if not sender_parts or not member_parts:
        return False
    
    # 1. Exact match
    if sender_parts == member_parts:
        return True
    
    # 2. Both have same number of parts, check position-aware match
    if len(sender_parts) == len(member_parts):
        if all(words_similar(s, m) for s, m in zip(sender_parts, member_parts)):
            return True
        if all(words_similar(s, m) for s, m in zip(sender_parts, reversed(member_parts))):
            return True
    
    # 3. Sender is 2 parts (first+last), member has 2+ parts
    if len(sender_parts) == 2 and len(member_parts) >= 2:
        last_match = words_similar(sender_parts[-1], member_parts[-1])
        first_match = words_similar(sender_parts[0], member_parts[0])
        # If sender has a 1-letter part (initial like "S." or "P."), only require last name match
        if last_match and len(sender_parts[0]) <= 2 and '.' in sender_parts[0]:
            return True
        # If both first and last match, it's a good match
        if last_match and first_match:
            return True
    
    # 4. Sender is 1 part (just last name or single name)
    if len(sender_parts) == 1:
        # Check if sender matches the last name of any member
        matches = []
        for member_part in member_parts:
            if words_similar(sender_parts[0], member_part):
                matches.append(member_part)
        # If the sender matches exactly the last name and there's only one member
        # with that last name, it's a definite match
        if len(matches) == 1 and matches[0] == member_parts[-1]:
            return True
        # Also check if the single name is the first name of a single-name member
        if len(member_parts) == 1:
            if words_similar(sender_parts[0], member_parts[0]):
                return True
    
    return False

def match_by_member_id(reference, members_by_id):
    match = re.search(r'M(\d+)', reference)
    if match:
        member_id = 'M' + match.group(1)
        if member_id in members_by_id:
            return [member_id]
    return []

def match_by_family_reference(reference, members, members_by_id):
    """Match by family reference in the payment reference field."""
    ref_lower = reference.lower()
    if 'familie' in ref_lower or 'family' in ref_lower:
        # Try to extract family name after "Familie" or "Family"
        match = re.search(r'(?:familie|family)[\s_]*(\w+)', ref_lower)
        if match:
            family_name = match.group(1)
            family_members = []
            for member in members:
                member_name_lower = normalize_for_match(member['name'])
                if family_name in member_name_lower:
                    family_members.append(member['member_id'])
            if family_members:
                return family_members
    return []

def find_family_by_sender(sender, members, members_by_id):
    """If sender is a known family member and reference hints at family, find all family members."""
    name_matches = []
    for member in members:
        if match_name(sender, member['name']):
            name_matches.append(member['member_id'])
    
    if len(name_matches) == 1:
        mid = name_matches[0]
        member = members_by_id[mid]
        family_id = member.get('family_id', '')
        if family_id:
            # Check if reference hints at family payment
            ref_lower = normalize_for_match(sender)  # This is wrong, need reference
            return None  # We'll handle this in match_payment
    return None

def match_by_sender_name(sender, members, members_by_id):
    """Match by sender name to member names."""
    matches = []
    for member in members:
        if match_name(sender, member['name']):
            matches.append(member['member_id'])
    return matches

def refine_by_reference(reference, matched_ids, members, members_by_id):
    """Refine matched member IDs using reference text."""
    if len(matched_ids) <= 1:
        return matched_ids
    
    ref_lower = reference.lower()
    common_words = {'beitrag', 'jahr', 'mitglied', 'familie', 'family', 'teil', 'zahlung',
                    'rest', 'spende', 'grillfest', 'kuchenstand', 'dorffest', 'sammelkonto',
                    'jahresbeitrag', 'mitgliederbeitrag', 'mitgliedschaft', 'beitrag'}
    
    ref_words = set(ref_lower.split())
    candidate_names = [w for w in ref_words if w not in common_words and len(w) > 1]
    
    if not candidate_names:
        return matched_ids
    
    refined = []
    for mid in matched_ids:
        member = members_by_id[mid]
        member_name_lower = normalize_for_match(member['name'])
        member_parts = member_name_lower.split()
        if len(member_parts) >= 1:
            first_name = member_parts[0]
            for candidate in candidate_names:
                if words_similar(first_name, candidate) or candidate.startswith(first_name) or first_name.startswith(candidate):
                    refined.append(mid)
                    break
    
    if refined:
        return refined
    return matched_ids

def match_payment(payment, members, members_by_id):
    reference = payment['reference']
    sender = payment['sender']
    member_ids = match_by_member_id(reference, members_by_id)
    if member_ids:
        return member_ids
    
    # Check family reference first
    family_ids = match_by_family_reference(reference, members, members_by_id)
    if family_ids:
        return family_ids
    
    # Try name matching
    name_matches = match_by_sender_name(sender, members, members_by_id)
    if name_matches:
        # If only one member matched by name, check if they have a family_id
        # and the reference hints at family payment
        if len(name_matches) == 1:
            mid = name_matches[0]
            member = members_by_id[mid]
            family_id = member.get('family_id', '')
            ref_lower = reference.lower()
            # If the reference contains "familie" or "family" and the member is in a family,
            # the payment might be for the whole family
            if family_id and ('familie' in ref_lower or 'family' in ref_lower):
                # Find all members in this family
                family_members = [m['member_id'] for m in members if m.get('family_id') == family_id]
                if family_members:
                    return family_members
        
        # Refine using reference if multiple members matched
        name_matches = refine_by_reference(reference, name_matches, members, members_by_id)
        if name_matches and len(name_matches) > 1:
            # Check if all matched members belong to the same family
            families_checked = set()
            all_same_family = True
            for mid in name_matches:
                member = members_by_id.get(mid)
                if member and member['family_id']:
                    if member['family_id'] in families_checked:
                        continue
                    families_checked.add(member['family_id'])
                else:
                    all_same_family = False
            if len(families_checked) == 1 and all_same_family:
                return name_matches
        return name_matches
    
    return []

def process_members(members, payments):
    members_by_id = {m['member_id']: m for m in members}
    fees = {}
    for member in members:
        fees[member['member_id']] = calculate_fee(member)
    families = defaultdict(list)
    for member in members:
        if member['family_id']:
            families[member['family_id']].append(member['member_id'])
    for family_id, member_ids in families.items():
        total_fee = sum(fees[mid] for mid in member_ids)
        if total_fee > FAMILY_CAP:
            if total_fee > 0:
                ratio = FAMILY_CAP / total_fee
                for mid in member_ids:
                    fees[mid] = round(fees[mid] * ratio, 2)
    payments_per_member = defaultdict(float)
    unmatched_payments = []
    for payment in payments:
        matched_ids = match_payment(payment, members, members_by_id)
        if matched_ids:
            if len(matched_ids) == 1:
                payments_per_member[matched_ids[0]] += payment['amount']
            else:
                total_family_fee = sum(fees[mid] for mid in matched_ids)
                if total_family_fee > 0:
                    for mid in matched_ids:
                        proportion = fees[mid] / total_family_fee
                        payments_per_member[mid] += round(payment['amount'] * proportion, 2)
                else:
                    per_member = payment['amount'] / len(matched_ids)
                    for mid in matched_ids:
                        payments_per_member[mid] += round(per_member, 2)
        else:
            unmatched_payments.append(payment)
    owed = {}
    for member in members:
        mid = member['member_id']
        fee = fees[mid]
        paid = payments_per_member.get(mid, 0.0)
        balance = round(fee - paid, 2)
        if balance > 0:
            owed[mid] = balance
    return owed, unmatched_payments, fees, payments_per_member

def write_owed_csv(owed, output_dir):
    path = os.path.join(output_dir, 'owed.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, f'{owed[mid]:.2f}'])
    return path

def write_summary(owed, fees, payments_per_member, unmatched_payments, output_dir, members):
    path = os.path.join(output_dir, 'summary.txt')
    total_income = sum(payments_per_member.values())
    total_owed = sum(owed.values())
    lines = []
    lines.append('YEARLY SUMMARY')
    lines.append('=' * 40)
    lines.append(f'Total income: {total_income:.2f}')
    lines.append(f'Total still owed: {total_owed:.2f}')
    lines.append('')
    lines.append('Unmatched payments:')
    for p in unmatched_payments:
        lines.append(f'  {p["date"]}: {p["amount"]:.2f} from {p["sender"]} ({p["reference"]})')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(chr(10).join(lines) + chr(10))
    return path

def main():
    if len(sys.argv) != 4:
        print(f'Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>')
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = read_members(members_path)
    payments = read_bank(bank_path)
    owed, unmatched_payments, fees, payments_per_member = process_members(members, payments)
    owed_path = write_owed_csv(owed, output_dir)
    summary_path = write_summary(owed, fees, payments_per_member, unmatched_payments, output_dir, members)
    print(f'Processed {len(members)} members and {len(payments)} payments')
    print(f'Owed CSV written to: {owed_path}')
    print(f'Unmatched payments: {len(unmatched_payments)}')
    for mid in sorted(owed.keys()):
        print(f'  {mid}: owes {owed[mid]:.2f}')

if __name__ == '__main__':
    main()
