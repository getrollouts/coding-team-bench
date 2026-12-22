#!/usr/bin/env python3
"""Sports Club Membership Fee Manager."""

import csv
import os
import sys
import re
from datetime import datetime, date
from collections import defaultdict


def normalize_for_match(name):
    """Normalize name for matching - aggressive, removes umlauts and German variants."""
    if not name:
        return ""
    name = name.lower().strip()
    # Remove umlauts and German variants
    name = name.replace('\u00fc', 'u').replace('\u00e4', 'a').replace('\u00f6', 'o')
    name = name.replace('\u00df', 'ss')
    name = name.replace('\u00c4', 'A').replace('\u00d6', 'O').replace('\u00dc', 'U')
    # Also normalize ue->u, ae->a, oe->o for German names
    name = name.replace('ue', 'u').replace('ae', 'a').replace('oe', 'o')
    # Remove special chars, keep letters, digits, spaces
    name = re.sub(r'[^a-z0-9\s]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def get_fee(member, year):
    """Calculate the fee for a member for a given year."""
    status = member.get('status', 'regular').strip().lower()
    
    if status == 'honorary':
        return 0.0
    
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d').date()
    joined_after_june = joined_date.year == year and joined_date.month > 6
    
    base_fee = 0.0
    
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    else:
        birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d').date()
        age_on_jan1 = year - birth_date.year - ((birth_date.month, birth_date.day) > (1, 1))
        if age_on_jan1 < 18:
            base_fee = 60.0
        else:
            base_fee = 120.0
    
    if joined_after_june:
        base_fee = base_fee / 2.0
    
    return base_fee


def load_members(path):
    members = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(row)
    return members


def load_bank(path):
    payments = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payments.append(row)
    return payments


def extract_member_id_from_reference(reference):
    if not reference:
        return None
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None


def find_member_by_id(members, member_id):
    for m in members:
        if m['member_id'] == member_id:
            return m
    return None


def find_family_by_last_name(members, last_name_norm):
    """Find family members by matching last name (normalized)."""
    if not last_name_norm:
        return []
    
    family_ids = set()
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            family_ids.add(fid)
    
    for fid in family_ids:
        family_members = [m for m in members if m.get('family_id', '').strip() == fid]
        for m in family_members:
            m_name = normalize_for_match(m['name'])
            m_last = m_name.split()[-1] if m_name else ""
            if last_name_norm == m_last:
                return family_members
    
    return []


def get_last_name_norm(name):
    if not name:
        return ""
    norm = normalize_for_match(name)
    return norm.split()[-1] if norm else ""


def match_payment(payment, members):
    """Try to match a bank payment to one or more members."""
    reference = payment.get('reference', '')
    sender = payment.get('sender', '')
    amount = float(payment.get('amount', 0))
    
    # Strategy 1: Look for member ID in reference
    member_id = extract_member_id_from_reference(reference)
    if member_id:
        member = find_member_by_id(members, member_id)
        if member:
            return [member], [], 'member_id'
    
    # Strategy 2: Look for family name in reference
    family_match = re.search(r'familie\s+(\w+)', reference, re.IGNORECASE)
    if family_match:
        family_name_raw = family_match.group(1)
        family_name_norm = normalize_for_match(family_name_raw)
        family_members = find_family_by_last_name(members, family_name_norm)
        if family_members:
            return family_members, [], 'family_name'
    
    # Strategy 3: Look for member name in sender or reference
    norm_sender = normalize_for_match(sender)
    norm_ref = normalize_for_match(reference)
    
    best_match = None
    best_match_score = 0
    best_match_type = None
    
    for m in members:
        m_name = normalize_for_match(m['name'])
        m_last = get_last_name_norm(m['name'])
        
        score = 0
        match_type = None
        
        # Full name match in reference or sender
        if norm_ref and m_name in norm_ref:
            score += 10
            match_type = 'full_name_ref'
        if norm_sender and m_name in norm_sender:
            score += 10
            match_type = 'full_name_sender'
        
        # Last name match in both reference AND sender
        if m_last and m_last in norm_ref and m_last in norm_sender:
            score += 8
            if match_type is None:
                match_type = 'last_name_both'
        # Last name match in reference only
        elif m_last and m_last in norm_ref:
            score += 4
            if match_type is None:
                match_type = 'last_name_ref'
        # Last name match in sender only
        elif m_last and m_last in norm_sender:
            score += 4
            if match_type is None:
                match_type = 'last_name_sender'
        
        # First initial + last name pattern (e.g., "S. Meier")
        if norm_sender and m_last in norm_sender:
            if re.match(r'^[a-z]\.\s', norm_sender):
                score += 3
                if match_type is None:
                    match_type = 'initial_last'
        
        # If last name matches in sender, boost score significantly
        if m_last and m_last in norm_sender:
            # Check if the sender is primarily a name-like string
            sender_words = norm_sender.split()
            if len(sender_words) <= 3:  # Likely a name
                score += 5
                if match_type is None:
                    match_type = 'last_name_sender_name'
        
        if score > best_match_score:
            best_match_score = score
            best_match = [m]
            best_match_type = match_type
    
    if best_match and best_match_score >= 5:
        return best_match, [], best_match_type
    
    # Strategy 4: Check if sender is a family last name
    norm_sender_parts = norm_sender.split()
    if norm_sender_parts:
        for part in norm_sender_parts:
            if len(part) > 3:
                family_members = find_family_by_last_name(members, part)
                if family_members:
                    return family_members, [], 'sender_last_name'
    
    # Check if reference contains a family last name
    ref_parts = norm_ref.split()
    for part in ref_parts:
        if len(part) > 3:
            family_members = find_family_by_last_name(members, part)
            if family_members:
                return family_members, [], 'ref_last_name'
    
    return [], [payment], None


def process_club(members_path, bank_path, output_dir):
    """Main processing function."""
    os.makedirs(output_dir, exist_ok=True)
    
    members = load_members(members_path)
    payments = load_bank(bank_path)
    
    if not members:
        print("No members found")
        return
    
    # Determine the year from bank data
    years = []
    for p in payments:
        try:
            d = datetime.strptime(p['date'], '%Y-%m-%d')
            years.append(d.year)
        except:
            pass
    if years:
        year = max(years)
    else:
        year = datetime.now().year
    
    print(f"Processing for year {year}")
    
    member_by_id = {m['member_id']: m for m in members}
    
    # Calculate individual fees
    member_fees = {}
    for m in members:
        fee = get_fee(m, year)
        member_fees[m['member_id']] = fee
    
    # Calculate family fees with cap
    family_members_map = defaultdict(list)
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            family_members_map[fid].append(m)
    
    family_total = {}
    family_capped = {}
    for fid, fam_members in family_members_map.items():
        total = sum(member_fees[m['member_id']] for m in fam_members)
        capped = min(total, 260.0)
        family_total[fid] = total
        family_capped[fid] = capped
    
    # Initialize amounts owed per member
    amounts_owed = {}
    for m in members:
        mid = m['member_id']
        fid = m.get('family_id', '').strip()
        if fid and fid in family_capped:
            total = family_total[fid]
            if total > 0:
                individual_fee = member_fees[mid]
                amounts_owed[mid] = individual_fee * (family_capped[fid] / total)
            else:
                amounts_owed[mid] = 0
        else:
            amounts_owed[mid] = member_fees[mid]
    
    # Track payments
    family_payments = defaultdict(float)
    member_paid = defaultdict(float)
    
    # Match and apply payments
    matched_payments = []
    unmatched_payments = []
    payment_details = []
    
    for p in payments:
        matched_members, unmatched, match_type = match_payment(p, members)
        if matched_members:
            matched_payments.append(p)
            amount = float(p['amount'])
            
            is_family = len(matched_members) > 1
            
            if is_family:
                fid = matched_members[0].get('family_id', '')
                if fid:
                    family_payments[fid] += amount
                    total_fee = family_total.get(fid, 0)
                    if total_fee > 0:
                        for m in matched_members:
                            individual_fee = member_fees[m['member_id']]
                            proportion = individual_fee / total_fee
                            member_paid[m['member_id']] += amount * proportion
                    else:
                        per_member = amount / len(matched_members)
                        for m in matched_members:
                            member_paid[m['member_id']] += per_member
            else:
                member_paid[matched_members[0]['member_id']] += amount
            
            payment_details.append(f"  {p['date']}: {amount} -> {[m['member_id'] for m in matched_members]} ({match_type})")
        else:
            unmatched_payments.append(p)
            payment_details.append(f"  {p['date']}: {amount} UNMATCHED - {p['sender']} / {p['reference']}")
    
    # Calculate remaining owed
    for m in members:
        mid = m['member_id']
        amounts_owed[mid] = max(0, amounts_owed[mid] - member_paid[mid])
    
    # Print details
    print("\nPayment matching details:")
    for d in payment_details:
        print(d)
    
    print("\nMember fees and payments:")
    for m in members:
        mid = m['member_id']
        fid = m.get('family_id', '')
        print(f"  {mid} {m['name']}: fee={member_fees[mid]}, paid={member_paid[mid]:.2f}, owed={amounts_owed[mid]:.2f}{f' (family {fid})' if fid else ''}")
    
    print(f"\nMatched {len(matched_payments)} payments, {len(unmatched_payments)} unmatched")
    
    # Write owed.csv
    owed_path = os.path.join(output_dir, 'owed.csv')
    with open(owed_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for m in members:
            mid = m['member_id']
            if amounts_owed[mid] > 0.001:
                writer.writerow([mid, round(amounts_owed[mid], 2)])
    
    print(f"\nWrote {owed_path}")
    
    # Generate reminder letters
    for m in members:
        mid = m['member_id']
        if amounts_owed[mid] > 0.001:
            letter_path = os.path.join(output_dir, f'reminder_{mid}.txt')
            with open(letter_path, 'w', encoding='utf-8') as f:
                f.write(f"Dear {m['name']},\n\n")
                f.write(f"This is a friendly reminder that you still owe {round(amounts_owed[mid], 2)} CHF for the year {year}.\n\n")
                f.write(f"Please send your payment as soon as possible.\n\n")
                f.write(f"Thank you!\n")
                f.write(f"Sports Club Treasurer\n")
    
    # Write yearly summary
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(f"Yearly Summary for {year}\n")
        f.write("=" * 40 + "\n\n")
        
        f.write("Income per category:\n")
        adult_income = sum(member_fees[m['member_id']] for m in members if m['status'] == 'regular' and not m.get('family_id', ''))
        student_income = sum(member_fees[m['member_id']] for m in members if m['status'] == 'student')
        pensioner_income = sum(member_fees[m['member_id']] for m in members if m['status'] == 'pensioner')
        child_income = sum(member_fees[m['member_id']] for m in members if m['status'] == 'regular' and m.get('family_id', ''))
        f.write(f"  Adults: {round(adult_income, 2)}\n")
        f.write(f"  Students: {round(student_income, 2)}\n")
        f.write(f"  Pensioners: {round(pensioner_income, 2)}\n")
        f.write(f"  Children/teens: {round(child_income, 2)}\n\n")
        
        total_open = sum(amounts_owed[m['member_id']] for m in members)
        f.write(f"Total outstanding: {round(total_open, 2)}\n\n")
        
        f.write("Unmatched payments:\n")
        for p in unmatched_payments:
            f.write(f"  {p['date']}: {p['amount']} from {p['sender']} - {p['reference']}\n")
    
    print(f"Wrote {summary_path}")


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    
    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    
    process_club(members_path, bank_path, output_dir)
