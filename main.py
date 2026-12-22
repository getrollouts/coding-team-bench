#!/usr/bin/env python3
"""Sports Club Fee Management System"""
import csv
import os
import sys
import re
from datetime import datetime, date
from collections import defaultdict

REFERENCE_YEAR = 2026
JUNE_30_CUTOFF = date(REFERENCE_YEAR, 6, 30)
FAMILY_CAP = 260

FULL_ADULT = 120
FULL_CHILD = 60
FULL_OTHER = 80
HALF_ADULT = 60
HALF_CHILD = 30
HALF_OTHER = 40
LATE_FEE = 10


def normalize_name(name):
    """Normalize a name for comparison, converting umlauts to ae/oe/ue."""
    if not name:
        return ""
    name = name.lower().strip()
    # Remove titles/prefixes
    name = re.sub(r'^(hr|frau|fr|hrm|se|mr|mrs|ms|dr|prof)\.?\s*', '', name)
    # Replace umlauts with their letter+e equivalents
    name = name.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue')
    name = name.replace('\u00df', 'ss')
    name = name.replace('\u00c4', 'ae').replace('\u00d6', 'oe').replace('\u00dc', 'ue')
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def calc_age(birth_date_str):
    """Calculate age as of December 31 of REFERENCE_YEAR."""
    try:
        bd = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
        end_of_year = date(REFERENCE_YEAR, 12, 31)
        age = end_of_year.year - bd.year - ((end_of_year.month, end_of_year.day) < (bd.month, bd.day))
        return age
    except:
        return 0


def calc_fee(member):
    """Calculate the fee for a member."""
    status = member.get('status', 'regular').strip().lower()

    if status == 'honorary':
        return 0

    joined_str = member.get('joined', '').strip()
    half_rate = False
    if joined_str:
        try:
            joined_date = datetime.strptime(joined_str, '%Y-%m-%d').date()
            if joined_date > JUNE_30_CUTOFF:
                half_rate = True
        except:
            pass

    if status in ('student', 'pensioner'):
        return HALF_OTHER if half_rate else FULL_OTHER

    birth_date_str = member.get('birth_date', '').strip()
    age = calc_age(birth_date_str)

    if age < 18:
        return HALF_CHILD if half_rate else FULL_CHILD
    else:
        return HALF_ADULT if half_rate else FULL_ADULT


def load_csv(path):
    """Load a CSV file and return list of dicts."""
    rows = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def extract_member_id_from_reference(reference):
    """Try to extract a member ID from the reference text."""
    match = re.search(r'(M\d{3})', reference)
    if match:
        return match.group(1)
    return None


def extract_family_from_reference(reference, members_list, members_by_family):
    """Try to extract a family from the reference text using 'Familie <name>' pattern."""
    ref_lower = reference.lower()
    match = re.search(r'(?:familie|family)\s+([a-z\u00e4\u00f6\u00fc\u00df\w]+)', ref_lower)
    if match:
        family_name = match.group(1)
        norm_family = normalize_name(family_name)
        for fid, member_ids in members_by_family.items():
            if member_ids:
                first_member = next((m for m in members_list if m['member_id'] == member_ids[0]), None)
                if first_member:
                    last_name = normalize_name(first_member['name'].split()[-1] if first_member['name'] else '')
                    if norm_family == last_name:
                        return fid
    return None


def name_match(sender_name, member_name):
    """Check if a sender name matches a member name."""
    ns = normalize_name(sender_name)
    nm = normalize_name(member_name)

    if not ns or not nm:
        return False

    # Exact match
    if ns == nm:
        return True

    sender_parts = [p for p in ns.split() if p]
    member_parts = [p for p in nm.split() if p]

    if len(sender_parts) == 0 or len(member_parts) == 0:
        return False

    # Reverse name: "Baumann Kevin" -> "Kevin Baumann"
    if len(sender_parts) >= 2 and len(member_parts) >= 2:
        if ' '.join(reversed(sender_parts)) == nm:
            return True

    # All parts match (with substring matching)
    if len(sender_parts) >= 2 and len(member_parts) >= 2:
        found = 0
        for sp in sender_parts:
            for mp in member_parts:
                if sp in mp or mp in sp:
                    found += 1
                    break
        if found == len(sender_parts):
            return True

    # Initial + last name: "S. Meier" -> "Sandra Meier"
    if len(sender_parts) >= 2:
        is_initial = re.match(r'^[a-z]\.?$', sender_parts[0])
        if is_initial and len(member_parts) >= 2:
            if member_parts[0].startswith(sender_parts[0].rstrip('.')):
                remaining_s = sender_parts[1:]
                remaining_m = member_parts[1:]
                if len(remaining_s) == len(remaining_m):
                    if all(rs in rm or rm in rs or rs == rm for rs, rm in zip(remaining_s, remaining_m)):
                        return True

    # Last name only: "Zimmermann" -> "Peter Zimmermann"
    if len(sender_parts) == 1 and len(member_parts) >= 2:
        if sender_parts[0] in member_parts[-1] or member_parts[-1] in sender_parts[0]:
            return True

    return False


def find_member_by_name(sender_name, members_list):
    """Try to find a member by matching the sender name."""
    for m in members_list:
        if name_match(sender_name, m['name']):
            return m['member_id']
    return None


def match_payment(payment, members_list, members_by_family):
    """Match a bank payment to member(s). Returns list of member_ids or ['unmatched']."""
    ref = payment.get('reference', '')
    sender = payment.get('sender', '')

    # Rule 1: Member ID in reference
    member_id = extract_member_id_from_reference(ref)
    if member_id:
        return [member_id]

    # Rule 2: Family name in reference
    family_id = extract_family_from_reference(ref, members_list, members_by_family)
    if family_id:
        return list(members_by_family.get(family_id, []))

    # Rule 3: Sender name match
    matched = find_member_by_name(sender, members_list)
    if matched:
        return [matched]

    # Rule 4: Unmatched
    return ['unmatched']


def run_program(members_path, bank_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    members_list = load_csv(members_path)
    payments = load_csv(bank_path)

    members_by_id = {m['member_id']: m for m in members_list}
    members_by_family = defaultdict(list)
    for m in members_list:
        fid = m.get('family_id', '').strip()
        if fid:
            members_by_family[fid].append(m['member_id'])

    # Calculate fees
    member_fees = {}
    for m in members_list:
        member_fees[m['member_id']] = calc_fee(m)

    # Apply family cap
    for fid, mids in members_by_family.items():
        total_fee = sum(member_fees.get(mid, 0) for mid in mids)
        if total_fee > FAMILY_CAP:
            if total_fee > 0:
                ratio = FAMILY_CAP / total_fee
                for mid in mids:
                    member_fees[mid] = round(member_fees[mid] * ratio, 2)

    # Track payments per member
    member_payments = defaultdict(float)
    unmatched_payments = []

    for payment in payments:
        matched_ids = match_payment(payment, members_list, members_by_family)
        amount = float(payment.get('amount', 0))

        if matched_ids == ['unmatched']:
            unmatched_payments.append(payment)
        else:
            if len(matched_ids) > 1:
                total_fee = sum(member_fees.get(mid, 0) for mid in matched_ids)
                if total_fee > 0:
                    for mid in matched_ids:
                        share = (member_fees[mid] / total_fee) * amount
                        member_payments[mid] += share
                else:
                    share = amount / len(matched_ids)
                    for mid in matched_ids:
                        member_payments[mid] += share
            else:
                member_payments[matched_ids[0]] += amount

    # Calculate amounts owed
    member_owed = {}
    for m in members_list:
        mid = m['member_id']
        fee = member_fees[mid]
        paid = member_payments.get(mid, 0)
        owed = max(0, round(fee - paid, 2))
        if owed > 0:
            member_owed[mid] = owed

    # Write owed.csv
    with open(os.path.join(output_dir, 'owed.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(member_owed.keys()):
            writer.writerow([mid, member_owed[mid]])

    # Write reminder letters
    for mid, owed_amount in member_owed.items():
        m = members_by_id[mid]
        letter_path = os.path.join(output_dir, f'reminder_{mid}.txt')
        with open(letter_path, 'w', encoding='utf-8') as f:
            f.write(f"Dear {m['name']},\n\n")
            f.write(f"This is a friendly reminder that you still owe {owed_amount:.2f} for the membership fee.\n\n")
            f.write(f"Please make your payment as soon as possible.\n\n")
            f.write(f"Thank you,\n")
            f.write(f"Your Sports Club Treasurer\n")

    # Write summary
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("=== Yearly Summary ===\n\n")

        categories = {'adults': 0, 'children': 0, 'students': 0, 'pensioners': 0}
        for m in members_list:
            status = m.get('status', 'regular').strip().lower()
            if status == 'student':
                categories['students'] += member_fees.get(m['member_id'], 0)
            elif status == 'pensioner':
                categories['pensioners'] += member_fees.get(m['member_id'], 0)
            else:
                age = calc_age(m.get('birth_date', ''))
                if age < 18:
                    categories['children'] += member_fees.get(m['member_id'], 0)
                else:
                    categories['adults'] += member_fees.get(m['member_id'], 0)

        f.write("Income by category:\n")
        for cat, amount in categories.items():
            f.write(f"  {cat}: {amount:.2f}\n")

        total_income = sum(categories.values())
        f.write(f"  total expected: {total_income:.2f}\n\n")

        total_owed = sum(member_owed.values())
        total_paid = sum(member_payments.values())
        f.write(f"Total still open: {total_owed:.2f}\n")
        f.write(f"Total paid: {total_paid:.2f}\n\n")

        f.write("Unmatched payments:\n")
        for p in unmatched_payments:
            f.write(f"  {p['date']}: {p['amount']} from {p['sender']} ({p['reference']})\n")

    print(f"Processing complete. Results written to {output_dir}")
    print(f"Members: {len(members_list)}, Payments: {len(payments)}")
    print(f"Members still owed: {len(member_owed)}")
    print(f"Unmatched payments: {len(unmatched_payments)}")


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    run_program(sys.argv[1], sys.argv[2], sys.argv[3])
