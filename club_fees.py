#!/usr/bin/env python3
"""Sports Club Membership Fee Calculator."""

import csv
import os
import re
import sys
from datetime import datetime, date
from collections import defaultdict


CURRENT_YEAR = 2026


def load_members(filepath):
    """Load members from CSV file."""
    members = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['birth_date'] = datetime.strptime(row['birth_date'], '%Y-%m-%d').date()
            row['joined'] = datetime.strptime(row['joined'], '%Y-%m-%d').date()
            row['member_id'] = row['member_id'].strip()
            row['family_id'] = row.get('family_id', '').strip()
            row['status'] = row['status'].strip()
            row['name'] = row['name'].strip()
            members.append(row)
    return members


def load_bank(filepath):
    """Load bank payments from CSV file."""
    payments = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['amount'] = float(row['amount'])
            row['date'] = datetime.strptime(row['date'], '%Y-%m-%d').date()
            row['sender'] = row['sender'].strip()
            row['reference'] = row['reference'].strip()
            payments.append(row)
    return payments


def get_age_at_year(birth_date, year):
    """Calculate age as of January 1st of the given year."""
    birthday_in_year = date(year, birth_date.month, birth_date.day)
    reference_date = date(year, 1, 1)
    if birthday_in_year > reference_date:
        return year - birth_date.year - 1
    else:
        return year - birth_date.year


def calculate_fee(member):
    """Calculate the fee for a member."""
    status = member['status']
    
    # Honorary members pay nothing
    if status == 'honorary':
        return 0
    
    # Check if joined after June 30th (strictly after June 30)
    joined_after_june = member['joined'].month > 6 or (member['joined'].month == 6 and member['joined'].day > 30)
    half_fee = joined_after_june
    
    # Determine base fee based on status and age
    age = get_age_at_year(member['birth_date'], CURRENT_YEAR)
    
    if status == 'student':
        base_fee = 80
    elif status == 'pensioner':
        base_fee = 80
    elif age < 18:
        base_fee = 60
    else:
        base_fee = 120
    
    if half_fee:
        base_fee = base_fee / 2
    
    return base_fee


def normalize_name(name):
    """Normalize a name for comparison."""
    import unicodedata
    name = name.lower().strip()
    name = unicodedata.normalize('NFKD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r'\b(hr|frau|mr|mrs|ms|dr|dr\.)\b\s*', '', name)
    name = re.sub(r'\b(familie|family|beitrag|mitglied|teil|rest|jahres|mitglieder)\b\s*', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def extract_member_id_from_reference(reference):
    """Extract member ID from reference text."""
    match = re.search(r'(M\d{3})', reference)
    if match:
        return match.group(1)
    return None


def find_matching_members(name, reference, members):
    """Find members that match a payment."""
    candidates = []
    
    member_id = extract_member_id_from_reference(reference)
    if member_id:
        for m in members:
            if m['member_id'] == member_id:
                candidates.append(m)
        return candidates
    
    normalized_payment_name = normalize_name(name)
    normalized_refs = normalize_name(reference)
    
    for m in members:
        m_normalized = normalize_name(m['name'])
        m_first = m_normalized.split()[0] if m_normalized else ''
        m_last = m_normalized.split()[-1] if m_normalized else ''
        
        name_match = False
        
        if normalized_payment_name in m_normalized or m_normalized in normalized_payment_name:
            name_match = True
        
        if m_first and m_first in normalized_payment_name:
            name_match = True
        
        if m_last and m_last in normalized_payment_name:
            name_match = True
        
        if m_first and m_first in normalized_refs:
            name_match = True
        if m_last and m_last in normalized_refs:
            name_match = True
        
        if name_match:
            candidates.append(m)
    
    return candidates


def assign_payments(members, payments):
    """Assign payments to members."""
    member_payments = defaultdict(list)
    family_payments = defaultdict(list)
    unmatched_payments = []
    
    for payment in payments:
        member_id = extract_member_id_from_reference(payment['reference'])
        if member_id:
            matched = False
            for m in members:
                if m['member_id'] == member_id:
                    member_payments[m['member_id']].append(payment)
                    matched = True
                    break
            if not matched:
                unmatched_payments.append(payment)
        else:
            unmatched_payments.append(payment)
    
    still_unmatched = []
    for payment in unmatched_payments:
        matched = False
        matching_members = find_matching_members(payment['sender'], payment['reference'], members)
        
        if matching_members:
            for m in matching_members:
                if m['family_id']:
                    family_payments[m['family_id']].append(payment)
                    for fm in members:
                        if fm['family_id'] == m['family_id']:
                            member_payments[fm['member_id']].append(payment)
                    matched = True
                    break
            if not matched:
                for m in matching_members:
                    member_payments[m['member_id']].append(payment)
                    matched = True
                    break
        if not matched:
            still_unmatched.append(payment)
    
    return member_payments, family_payments, still_unmatched


def calculate_outstanding(members, member_payments, family_payments):
    """Calculate what each member owes after payments."""
    member_fees = {}
    for m in members:
        member_fees[m['member_id']] = calculate_fee(m)
    
    families = defaultdict(list)
    for m in members:
        if m['family_id']:
            families[m['family_id']].append(m['member_id'])
    
    member_outstanding = {}
    
    for m in members:
        mid = m['member_id']
        fee = member_fees[mid]
        
        if m['family_id']:
            family_id = m['family_id']
            family_members = families[family_id]
            
            total_owed = sum(member_fees[fm] for fm in family_members)
            total_owed = min(total_owed, 260)
            
            total_paid = 0
            for payment in family_payments.get(family_id, []):
                total_paid += payment['amount']
            
            family_remaining = max(0, total_owed - total_paid)
            
            if total_owed > 0:
                proportion = fee / total_owed
                member_outstanding[mid] = round(proportion * family_remaining, 2)
            else:
                member_outstanding[mid] = 0
        else:
            total_paid = sum(p['amount'] for p in member_payments.get(mid, []))
            outstanding = fee - total_paid
            if outstanding < 0:
                outstanding = 0
            member_outstanding[mid] = round(outstanding, 2)
    
    return member_outstanding


def write_owed_csv(member_outstanding, output_dir):
    """Write the owed.csv file."""
    filepath = os.path.join(output_dir, 'owed.csv')
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(member_outstanding.keys()):
            amount = member_outstanding[mid]
            if amount > 0:
                writer.writerow([mid, f"{amount:.2f}"])


def generate_reminder_letters(members, member_outstanding, output_dir):
    """Generate reminder letters for members who owe money."""
    for m in members:
        mid = m['member_id']
        amount = member_outstanding.get(mid, 0)
        if amount > 0:
            letter_path = os.path.join(output_dir, f"reminder_{mid}.txt")
            with open(letter_path, 'w', encoding='utf-8') as f:
                f.write(f"Dear {m['name']},\n\n")
                f.write(f"This is a friendly reminder that you still owe {amount:.2f} for the {CURRENT_YEAR} membership year.\n\n")
                f.write(f"Please make your payment as soon as possible.\n\n")
                f.write(f"Best regards,\n")
                f.write(f"The Sports Club Treasurer\n")


def generate_summary(members, member_outstanding, unmatched_payments, output_dir):
    """Generate yearly summary."""
    filepath = os.path.join(output_dir, 'summary.txt')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"Yearly Summary for {CURRENT_YEAR}\n")
        f.write("=" * 40 + "\n\n")
        
        f.write("Income per category:\n")
        categories = {'regular': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'children': 0}
        for m in members:
            fee = calculate_fee(m)
            if m['status'] == 'honorary':
                categories['honorary'] += fee
            elif m['status'] == 'student':
                categories['student'] += fee
            elif m['status'] == 'pensioner':
                categories['pensioner'] += fee
            else:
                age = get_age_at_year(m['birth_date'], CURRENT_YEAR)
                if age < 18:
                    categories['children'] += fee
                else:
                    categories['regular'] += fee
        
        for cat, amount in categories.items():
            f.write(f"  {cat}: {amount:.2f}\n")
        
        f.write("\n")
        
        f.write("Outstanding amounts:\n")
        total_outstanding = sum(member_outstanding.values())
        f.write(f"  Total outstanding: {total_outstanding:.2f}\n")
        
        f.write("\n")
        
        f.write("Unmatched payments:\n")
        for p in unmatched_payments:
            f.write(f"  {p['date']}: {p['amount']:.2f} from {p['sender']} - {p['reference']}\n")


def main():
    if len(sys.argv) != 4:
        print("Usage: python club_fees.py <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    
    members_file = sys.argv[1]
    bank_file = sys.argv[2]
    output_dir = sys.argv[3]
    
    os.makedirs(output_dir, exist_ok=True)
    
    members = load_members(members_file)
    payments = load_bank(bank_file)
    
    member_payments, family_payments, unmatched_payments = assign_payments(members, payments)
    
    member_outstanding = calculate_outstanding(members, member_payments, family_payments)
    
    write_owed_csv(member_outstanding, output_dir)
    generate_reminder_letters(members, member_outstanding, output_dir)
    generate_summary(members, member_outstanding, unmatched_payments, output_dir)
    
    print(f"Processing complete. Output written to {output_dir}")


if __name__ == '__main__':
    main()
