import csv
import sys
import os
import re
from datetime import datetime, timedelta
from collections import defaultdict

def read_members(path):
    members = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row:
                row[k] = row[k].strip()
            members.append(row)
    return members

def read_bank(path):
    payments = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row:
                row[k] = row[k].strip()
            row['amount'] = float(row['amount'])
            payments.append(row)
    return payments

def calculate_fee(member, year=2026):
    status = member['status']
    if status == 'honorary':
        return 0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    late_joiner = (joined_date.year == year and joined_date.month > 6)
    birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d')
    age = year - birth_date.year
    if status == 'student':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 80
    elif status == 'pensioner':
        base_fee = 80
    elif status == 'regular':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 120
    else:
        base_fee = 120
    if late_joiner:
        base_fee = base_fee / 2
    return base_fee

def normalize_name(name):
    name = name.lower().strip()
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    return name

def get_name_parts(name):
    name = name.lower().strip()
    name = re.sub(r'^(?:hr\.?|fr\.?|dr\.?|prof\.?|herr\.?|frau\.?|sehr\.?)\s*', '', name)
    name = re.sub(r'^[a-z]\.\s*', '', name)
    name = name.strip()
    parts = name.split()
    return [p for p in parts if p and p != '.']

def has_initial(sender):
    parts = sender.strip().split()
    if len(parts) >= 1 and re.match(r'^[a-z]\.\s*$', parts[0].lower()):
        return True
    return False

def get_initial(sender):
    parts = sender.strip().split()
    for part in parts:
        if re.match(r'^[a-z]\.\s*$', part.lower()):
            return part.lower().rstrip('.')
    return None

def find_member_by_id(reference, members):
    match = re.search(r'M(\d+)', reference)
    if match:
        member_id = 'M' + match.group(1).zfill(3)
        for m in members:
            if m['member_id'] == member_id:
                return [m]
    return []

def find_member_by_family_id(reference, members):
    """Match by family_id like F01, F02, etc."""
    match = re.search(r'(F\d+)', reference)
    if match:
        family_id = match.group(1)
        family_members = []
        for m in members:
            if m['family_id'] == family_id:
                family_members.append(m)
        if family_members:
            return family_members
    return []

def find_family_by_name_in_reference(reference, members):
    """If reference starts with 'Familie [Name]', find the family by that name."""
    ref_stripped = reference.strip()
    m = re.match(r'^Familie\s+(\w+)', ref_stripped, re.IGNORECASE)
    if m:
        family_name = m.group(1).lower()
        family_map = defaultdict(list)
        for member in members:
            if member['family_id']:
                name_parts = get_name_parts(member['name'])
                if name_parts:
                    last_name = normalize_name(name_parts[-1])
                    family_map[member['family_id']].append(member)
        for fid, fam_members in family_map.items():
            for mm in fam_members:
                name_parts = get_name_parts(mm['name'])
                if name_parts:
                    last_name = normalize_name(name_parts[-1])
                    if last_name == family_name:
                        return fam_members
    return []

def find_member_by_name(sender, reference, members):
    sender_parts = get_name_parts(sender)
    ref_parts = get_name_parts(reference)
    all_parts = sender_parts + ref_parts
    sender_has_initial = has_initial(sender)
    initial_char = get_initial(sender) if sender_has_initial else None
    normalized_all = [normalize_name(p) for p in all_parts]
    candidates = []

    if sender_has_initial and initial_char:
        if len(sender_parts) >= 1:
            last_name_normalized = normalize_name(sender_parts[-1])
            for m in members:
                m_parts = get_name_parts(m['name'])
                if len(m_parts) >= 2:
                    if normalize_name(m_parts[-1]) == last_name_normalized:
                        if m_parts[0] and m_parts[0][0].lower() == initial_char.lower():
                            candidates.append(m)
                            break

    if not candidates:
        for m in members:
            m_parts = get_name_parts(m['name'])
            normalized_m_parts = [normalize_name(p) for p in m_parts]
            matches = 0
            for nmp in normalized_m_parts:
                if nmp in normalized_all:
                    matches += 1
            if matches >= 2:
                candidates.append(m)
            elif matches == 1 and len(m_parts) == 1:
                candidates.append(m)
            elif sender_has_initial and initial_char and matches == 1:
                for mp in m_parts:
                    if normalize_name(mp) in normalized_all:
                        if mp and mp[0].lower() == initial_char.lower():
                            candidates.append(m)
                            break
    return candidates

def find_member_by_sender_name(sender, members):
    """Match payment sender to a single member by name."""
    sender_parts = get_name_parts(sender)
    if not sender_parts:
        return []
    
    sender_has_initial = has_initial(sender)
    initial_char = get_initial(sender) if sender_has_initial else None
    
    candidates = []
    for m in members:
        m_parts = get_name_parts(m['name'])
        normalized_sender = [normalize_name(p) for p in sender_parts]
        normalized_m = [normalize_name(p) for p in m_parts]
        
        if len(sender_parts) >= 2 and len(m_parts) >= 2:
            if normalized_sender[-1] == normalized_m[-1]:
                if sender_has_initial and initial_char:
                    if m_parts[0] and m_parts[0][0].lower() == initial_char.lower():
                        candidates.append(m)
                        break
                elif len(sender_parts) >= 2:
                    if normalized_sender[0] == normalized_m[0]:
                        candidates.append(m)
                        break
        elif len(sender_parts) == 1:
            if normalized_sender[0] in normalized_m:
                candidates.append(m)
                break
    
    return candidates

def match_payment(payment, members):
    ref = payment['reference']
    sender = payment['sender']
    
    # 1. Match by member_id in reference
    by_id = find_member_by_id(ref, members)
    if by_id:
        return by_id
    
    # 2. Match by family_id (F01, F02, etc.) in reference
    by_family_id = find_member_by_family_id(ref, members)
    if by_family_id and len(by_family_id) > 1:
        return by_family_id
    
    # 3. If reference contains "Familie [Name]", match to the family
    #    This handles both "Familie Huber" at the start and "Mitgliederbeitrag Familie Huber 2026"
    m = re.search(r'\bfamilie\s+(\w+)', ref, re.IGNORECASE)
    if m:
        family_name = m.group(1).lower()
        family_map = defaultdict(list)
        for member in members:
            if member['family_id']:
                name_parts = get_name_parts(member['name'])
                if name_parts:
                    last_name = normalize_name(name_parts[-1])
                    family_map[member['family_id']].append(member)
        for fid, fam_members in family_map.items():
            for mm in fam_members:
                name_parts = get_name_parts(mm['name'])
                if name_parts:
                    last_name = normalize_name(name_parts[-1])
                    if last_name == family_name:
                        if len(fam_members) > 1:
                            return fam_members
                        else:
                            # Single member family, match by name instead
                            pass
    
    # 4. Match by name
    by_name = find_member_by_name(sender, ref, members)
    if by_name:
        return by_name
    
    # 5. Try matching by sender name directly
    by_sender = find_member_by_sender_name(sender, members)
    if by_sender:
        return by_sender
    
    # 6. Fallback: substring matching
    ref_lower = ref.lower()
    for m in members:
        m_parts = get_name_parts(m['name'])
        for part in m_parts:
            part_lower = part.lower()
            if len(part_lower) >= 3 and part_lower in ref_lower:
                candidates = []
                for mm in members:
                    mm_parts = get_name_parts(mm['name'])
                    for mm_part in mm_parts:
                        if normalize_name(mm_part) == normalize_name(part):
                            candidates.append(mm)
                            break
                if candidates:
                    return candidates
    return []

def process_payments(members, payments):
    member_fees = {}
    for m in members:
        member_fees[m['member_id']] = calculate_fee(m)
    member_payments = defaultdict(float)
    unmatched_payments = []
    for payment in payments:
        matched = match_payment(payment, members)
        if matched:
            if len(matched) == 1:
                member_payments[matched[0]['member_id']] += payment['amount']
            else:
                split_amount = payment['amount'] / len(matched)
                for m in matched:
                    member_payments[m['member_id']] += split_amount
        else:
            unmatched_payments.append(payment)
    return member_fees, member_payments, unmatched_payments

def apply_family_cap(members, member_fees, member_payments):
    families = defaultdict(list)
    for m in members:
        if m['family_id']:
            families[m['family_id']].append(m)
    for family_id, family_members in families.items():
        total_fee = sum(member_fees.get(m['member_id'], 0) for m in family_members)
        if total_fee > 260:
            scale = 260 / total_fee
            for m in family_members:
                member_fees[m['member_id']] = member_fees[m['member_id']] * scale
    return member_fees, member_payments

def generate_owed_csv(members, member_fees, member_payments, output_dir):
    owed = []
    for m in members:
        mid = m['member_id']
        fee = member_fees.get(mid, 0)
        paid = member_payments.get(mid, 0)
        owes = fee - paid
        if owes > 0.01:
            owed.append((mid, round(owes, 2)))
    owed.sort(key=lambda x: x[0])
    output_path = os.path.join(output_dir, 'owed.csv')
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid, amount in owed:
            writer.writerow([mid, amount])
    return owed

def generate_reminder_letters(members, member_fees, member_payments, output_dir):
    for m in members:
        mid = m['member_id']
        fee = member_fees.get(mid, 0)
        paid = member_payments.get(mid, 0)
        owes = fee - paid
        if owes > 0.01:
            letter_path = os.path.join(output_dir, 'reminder_{}.txt'.format(mid))
            with open(letter_path, 'w') as f:
                f.write('Dear {},\n\n'.format(m['name']))
                f.write('This is a friendly reminder that you still owe {:.2f} for the year 2026.\n'.format(owes))
                f.write('Total fee: {:.2f}, Paid: {:.2f}, Outstanding: {:.2f}\n\n'.format(fee, paid, owes))
                f.write('Please make your payment as soon as possible.\n\n')
                f.write('Best regards,\n')
                f.write('Your Sports Club Treasurer\n')

def generate_summary(members, member_fees, member_payments, unmatched_payments, output_dir):
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w') as f:
        f.write('YEARLY SUMMARY 2026\n')
        f.write('=' * 40 + '\n\n')
        f.write('INCOME PER CATEGORY\n')
        f.write('-' * 20 + '\n')
        categories = defaultdict(float)
        for m in members:
            status = m['status']
            fee = member_fees.get(m['member_id'], 0)
            if status == 'regular':
                categories['regular'] += fee
            elif status == 'student':
                categories['student'] += fee
            elif status == 'pensioner':
                categories['pensioner'] += fee
            elif status == 'honorary':
                categories['honorary'] += fee
        for cat, amount in sorted(categories.items()):
            f.write('  {}: {:.2f}\n'.format(cat, amount))
        f.write('\n  Total expected: {:.2f}\n'.format(sum(categories.values())))
        f.write('\nSTILL OPEN\n')
        f.write('-' * 20 + '\n')
        total_outstanding = 0
        for m in members:
            mid = m['member_id']
            fee = member_fees.get(mid, 0)
            paid = member_payments.get(mid, 0)
            owes = fee - paid
            if owes > 0.01:
                total_outstanding += owes
        f.write('  Total outstanding: {:.2f}\n'.format(total_outstanding))
        f.write('\nUNMATCHED PAYMENTS\n')
        f.write('-' * 20 + '\n')
        for p in unmatched_payments:
            f.write('  {}: {:.2f} from {} - {}\n'.format(p['date'], p['amount'], p['sender'], p['reference']))

def main():
    if len(sys.argv) != 4:
        print('Usage: python main.py <members.csv> <bank.csv> <output_dir>')
        sys.exit(1)
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = read_members(members_path)
    payments = read_bank(bank_path)
    member_fees, member_payments, unmatched_payments = process_payments(members, payments)
    member_fees, member_payments = apply_family_cap(members, member_fees, member_payments)
    generate_owed_csv(members, member_fees, member_payments, output_dir)
    generate_reminder_letters(members, member_fees, member_payments, output_dir)
    generate_summary(members, member_fees, member_payments, unmatched_payments, output_dir)
    print('Processing complete. Output written to {}'.format(output_dir))

if __name__ == '__main__':
    main()
