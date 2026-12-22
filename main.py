#!/usr/bin/env python3
"""Club fee management program."""
import csv
import sys
import os
import re
import unicodedata
from datetime import datetime, timedelta

def parse_members(filepath):
    members = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['birth_date'] = datetime.strptime(row['birth_date'], '%Y-%m-%d')
            row['joined'] = datetime.strptime(row['joined'], '%Y-%m-%d')
            members.append(row)
    return members

def parse_bank(filepath):
    payments = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['amount'] = float(row['amount'])
            row['date'] = datetime.strptime(row['date'], '%Y-%m-%d')
            payments.append(row)
    return payments

def calculate_individual_fee(member, fee_year):
    status = member['status'].strip().lower()
    if status == 'honorary':
        return 0.0
    birth = member['birth_date']
    age = fee_year - birth.year
    is_under_18 = age < 18
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    elif is_under_18:
        base_fee = 60.0
    else:
        base_fee = 120.0
    joined = member['joined']
    if joined.month > 6:
        base_fee = base_fee / 2.0
    return base_fee

def normalize_name(name):
    if not name:
        return ''
    name = name.lower().strip()
    name = name.replace('\u00fc', 'ue').replace('\u00f6', 'oe').replace('\u00e4', 'ae')
    name = name.replace('\u00dc', 'UE').replace('\u00d6', 'OE').replace('\u00c4', 'AE')
    name = name.replace('\u00df', 'ss')
    name = unicodedata.normalize('NFD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r'[^a-z\s]', '', name)
    return ' '.join(name.split())

def extract_last_name(name):
    if not name:
        return ''
    parts = name.strip().split()
    if len(parts) >= 2:
        return parts[-1].lower()
    return name.lower()

def try_match_by_member_id(ref, member_payments):
    id_match = re.search(r'(M\d+)', ref)
    if id_match:
        mid = id_match.group(1)
        if mid in member_payments:
            return mid, 'member_id'
    return None, None

def try_match_by_family(ref, member_by_family, norm_ref, norm_sender=None):
    """Try to match a payment to a family."""
    has_family_keyword = 'familie' in norm_ref or 'family' in norm_ref
    # Check if reference contains a family member's last name
    for fid, fam_members in member_by_family.items():
        for m in fam_members:
            last_name = extract_last_name(m['name'])
            if last_name in norm_ref or norm_ref in last_name:
                return fid, fam_members, m
    # If reference has family keyword, check if sender is a family member
    if has_family_keyword and norm_sender:
        for fid, fam_members in member_by_family.items():
            for m in fam_members:
                norm_name = normalize_name(m['name'])
                name_last = extract_last_name(m['name'])
                if norm_sender == norm_name or name_last in norm_sender or norm_sender in name_last:
                    return fid, fam_members, m
    return None, None, None

def try_match_by_sender(sender, members, member_payments):
    norm_sender = normalize_name(sender)
    sender_last = extract_last_name(sender)
    best_match = None
    best_score = 0
    for m in members:
        norm_name = normalize_name(m['name'])
        name_last = extract_last_name(m['name'])
        if sender_last == name_last:
            score = 2
        elif sender_last in name_last or name_last in sender_last:
            score = 1
        else:
            score = 0
        if score > best_score:
            best_score = score
            best_match = m
    if best_score == 0:
        sender_parts = norm_sender.split()
        for m in members:
            norm_name = normalize_name(m['name'])
            name_parts = norm_name.split()
            matches = sum(1 for sp in sender_parts if sp in name_parts)
            if matches >= 2:
                best_match = m
                best_score = matches
    if best_match and best_score > 0:
        return best_match, best_score
    return None, 0

def main():
    if len(sys.argv) != 4:
        print("Usage: python main.py <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    members_file = sys.argv[1]
    bank_file = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)
    members = parse_members(members_file)
    payments = parse_bank(bank_file)
    fee_year = 2026
    member_by_id = {m['member_id']: m for m in members}
    member_by_family = {}
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            member_by_family.setdefault(fid, []).append(m)
    individual_fees = {}
    for m in members:
        individual_fees[m['member_id']] = calculate_individual_fee(m, fee_year)
    for fid, fam_members in member_by_family.items():
        total = sum(individual_fees[m['member_id']] for m in fam_members)
        capped = min(total, 260.0)
        per_member = capped / len(fam_members)
        for m in fam_members:
            individual_fees[m['member_id']] = per_member
    print("Individual fees after family cap:")
    for m in members:
        print(f"  {m['member_id']} ({m['name']}, status={m['status']}): {individual_fees[m['member_id']]:.2f}")
    member_payments = {m['member_id']: 0.0 for m in members}
    member_payment_dates = {m['member_id']: [] for m in members}
    matched_payments = []
    unmatched_payments = []
    for pay in payments:
        matched = False
        ref = pay['reference'].strip()
        sender = pay['sender'].strip()
        norm_ref = normalize_name(ref)
        norm_sender = normalize_name(sender)
        # Try 1: Match by member_id in reference
        mid, method = try_match_by_member_id(ref, member_payments)
        if mid:
            member_payments[mid] += pay['amount']
            member_payment_dates[mid].append(pay['date'])
            matched = True
            matched_payments.append((pay, mid, method))
        if not matched:
            # Try 2: Match by family name in reference
            fid, fam_members, fam_rep = try_match_by_family(ref, member_by_family, norm_ref, norm_sender)
            if fid and fam_members:
                family_total_fee = sum(individual_fees[m['member_id']] for m in fam_members)
                for fm in fam_members:
                    share = (individual_fees[fm['member_id']] / family_total_fee) * pay['amount']
                    member_payments[fm['member_id']] += share
                    member_payment_dates[fm['member_id']].append(pay['date'])
                matched = True
                matched_payments.append((pay, fam_rep['member_id'], f'family_{fid}'))
        if not matched:
            # Try 3: Match by sender name
            best_match, best_score = try_match_by_sender(sender, members, member_payments)
            if best_match and best_score > 0:
                member_payments[best_match['member_id']] += pay['amount']
                member_payment_dates[best_match['member_id']].append(pay['date'])
                matched = True
                matched_payments.append((pay, best_match['member_id'], f'sender(score={best_score})'))
        if not matched:
            unmatched_payments.append(pay)
    print("\nPayments matched:")
    for pay, mid, method in matched_payments:
        print(f"  {pay['amount']:.2f} from {pay['sender']} -> {mid} ({method})")
    print("\nUnmatched payments:")
    for pay in unmatched_payments:
        print(f"  {pay['amount']:.2f} from {pay['sender']}: {pay['reference']}")
    # Calculate amounts owed, considering second reminder fee
    # First reminder is sent at end of fee year (Dec 31 of fee_year)
    # Second reminder is sent 30 days later
    first_reminder_date = datetime(fee_year, 12, 31)
    second_reminder_date = first_reminder_date + timedelta(days=30)
    
    owed = {}
    second_reminder_fee = 10.0
    for m in members:
        mid = m['member_id']
        fee = individual_fees[mid]
        paid = member_payments[mid]
        remaining = fee - paid
        # Check if member has paid any amount by second reminder date
        has_paid_by_second = False
        for pay_date in member_payment_dates[mid]:
            if pay_date <= second_reminder_date:
                has_paid_by_second = True
                break
        # If no payment received by second reminder date, add 10 CHF fee
        if remaining > 0.01:
            if not has_paid_by_second:
                remaining += second_reminder_fee
            owed[mid] = round(remaining, 2)
    print("\nAmounts owed:")
    for mid, amt in sorted(owed.items()):
        m = member_by_id[mid]
        print(f"  {mid} ({m['name']}): fee={individual_fees[mid]:.2f}, paid={member_payments[mid]:.2f}, owed={amt:.2f}")
    owed_path = os.path.join(output_dir, 'owed.csv')
    with open(owed_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid, amt in sorted(owed.items()):
            writer.writerow([mid, amt])
    print(f"\nWrote {owed_path}")
    for m in members:
        mid = m['member_id']
        if mid in owed:
            fee = individual_fees[mid]
            paid = member_payments[mid]
            rem = owed[mid]
            letter_path = os.path.join(output_dir, f'reminder_{mid}.txt')
            with open(letter_path, 'w') as f:
                f.write(f"Dear {m['name']},\n\n")
                f.write(f"This is a reminder that your membership fee for {fee_year} is {fee:.2f} CHF.\n")
                f.write(f"You have paid {paid:.2f} CHF so far.\n")
                f.write(f"You still owe {rem:.2f} CHF.\n\n")
                if rem > fee - paid:
                    f.write(f"Note: A late fee of {second_reminder_fee:.2f} CHF has been added.\n")
                f.write(f"Please send your payment as soon as possible.\n\n")
                f.write(f"Best regards,\n")
                f.write(f"The Club Treasurer\n")
    print("Reminder letters written")
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w') as f:
        f.write(f"Club Fee Summary for {fee_year}\n")
        f.write("=" * 40 + "\n\n")
        f.write("Income by Category:\n")
        categories = {'adult': 0, 'child': 0, 'student': 0, 'pensioner': 0}
        for m in members:
            status = m['status'].strip().lower()
            if status == 'honorary':
                continue
            if status == 'student':
                categories['student'] += individual_fees[m['member_id']]
            elif status == 'pensioner':
                categories['pensioner'] += individual_fees[m['member_id']]
            elif individual_fees[m['member_id']] <= 60:
                categories['child'] += individual_fees[m['member_id']]
            else:
                categories['adult'] += individual_fees[m['member_id']]
        for cat, amt in categories.items():
            f.write(f"  {cat}: {amt:.2f} CHF\n")
        total_expected = sum(individual_fees[m['member_id']] for m in members if m['status'].strip().lower() != 'honorary')
        total_paid = sum(member_payments[m['member_id']] for m in members)
        total_open = sum(owed.values())
        f.write(f"\nTotal expected: {total_expected:.2f} CHF\n")
        f.write(f"Total paid: {total_paid:.2f} CHF\n")
        f.write(f"Total open: {total_open:.2f} CHF\n")
        f.write(f"\nUnmatched Payments:\n")
        for pay in unmatched_payments:
            f.write(f"  {pay['amount']:.2f} from {pay['sender']}: {pay['reference']}\n")
    print(f"Wrote {summary_path}")
    print("\nDone!")

if __name__ == '__main__':
    main()
