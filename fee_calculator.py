import csv
import sys
import os
import re
from datetime import datetime
from collections import defaultdict

CURRENT_YEAR = 2026


def read_members(path):
    members = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for key in row:
                row[key] = row[key].strip()
            row['member_id'] = row['member_id']
            row['name'] = row['name']
            row['birth_date'] = row['birth_date']
            row['status'] = row.get('status', 'regular').lower()
            row['family_id'] = row.get('family_id', '')
            row['joined'] = row['joined']
            members.append(row)
    return members


def read_bank(path):
    payments = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for key in row:
                row[key] = row[key].strip()
            row['amount'] = float(row['amount'])
            payments.append(row)
    return payments


def calculate_fee(member, year=CURRENT_YEAR):
    status = member['status']
    if status == 'honorary':
        return 0.0
    joined = datetime.strptime(member['joined'], '%Y-%m-%d')
    joined_year = joined.year
    joined_month = joined.month
    if joined_year > year:
        return 0.0
    half = (joined_year == year and joined_month > 6)
    if status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    else:
        birth = datetime.strptime(member['birth_date'], '%Y-%m-%d')
        age = year - birth.year
        birth_month_day = (birth.month, birth.day)
        year_end = (12, 31)
        if birth_month_day > year_end:
            age -= 1
        if age < 18:
            base_fee = 60.0
        else:
            base_fee = 120.0
    if half:
        base_fee = base_fee / 2.0
    return base_fee


def normalize_for_matching(name):
    name = name.lower().strip()
    name = name.replace('ä', 'a').replace('ö', 'o').replace('ü', 'u').replace('ß', 's')
    name = name.replace('Ä', 'a').replace('Ö', 'o').replace('Ü', 'u')
    name = name.replace('ae', 'a').replace('oe', 'o').replace('ue', 'u')
    name = name.replace('Ae', 'a').replace('Oe', 'o').replace('Ue', 'u')
    name = re.sub(r'[^a-z0-9\s]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def extract_member_id_from_reference(reference):
    match = re.search(r'\b(M\d{3})\b', reference, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return None


def get_family_members(member_id, members):
    for m in members:
        if m['member_id'] == member_id:
            if m.get('family_id'):
                fid = m['family_id']
                return [m2 for m2 in members if m2.get('family_id') == fid]
            break
    return []


def is_family_payment(reference):
    ref_lower = reference.lower()
    for kw in ['familie', 'family', 'familia']:
        if kw in ref_lower:
            return True
    return False


def find_family_for_payment(payment, members):
    """Find which family a payment belongs to, if any."""
    ref = payment['reference']
    sender = payment['sender']
    ref_lower = ref.lower()

    # Try to extract family name from "Familie X" pattern
    familie_match = re.search(r'familie\s+(\w+)', ref_lower)
    if familie_match:
        family_name_norm = normalize_for_matching(familie_match.group(1))
        for m in members:
            if m.get('family_id'):
                family_members = get_family_members(m['member_id'], members)
                for fm in family_members:
                    fname_norm = normalize_for_matching(fm['name'])
                    fname_parts = fname_norm.split()
                    if fname_parts and fname_parts[-1] == family_name_norm:
                        return family_members

    # Check if sender is a family member
    sender_norm = normalize_for_matching(sender)
    sender_parts = sender_norm.split()
    for m in members:
        if m.get('family_id'):
            family_members = get_family_members(m['member_id'], members)
            for fm in family_members:
                fname_norm = normalize_for_matching(fm['name'])
                fname_parts = fname_norm.split()
                if fname_parts:
                    fname_last = fname_parts[-1]
                    fname_first = fname_parts[0]
                    if fname_last == sender_norm or fname_first == sender_norm:
                        return family_members

    # Check if sender last name matches a family member's last name
    if sender_parts:
        sender_last = sender_parts[-1]
        for m in members:
            if m.get('family_id'):
                family_members = get_family_members(m['member_id'], members)
                for fm in family_members:
                    fname_norm = normalize_for_matching(fm['name'])
                    fname_parts = fname_norm.split()
                    if fname_parts and fname_parts[-1] == sender_last:
                        return family_members

    return None


def match_payment_to_members(payment, members):
    ref = payment['reference']
    sender = payment['sender']

    # Strategy 1: Check for member ID in reference
    mid = extract_member_id_from_reference(ref)
    if mid:
        for m in members:
            if m['member_id'] == mid:
                return [mid]

    # Strategy 2: Check for family payment
    if is_family_payment(ref):
        family_members = find_family_for_payment(payment, members)
        if family_members:
            result = []
            for fm in family_members:
                if fm['status'] != 'honorary':
                    result.append(fm['member_id'])
            return result

    # Strategy 3: Match by name (individual payment)
    sender_norm = normalize_for_matching(sender)
    sender_parts = sender_norm.split()

    best_match = None
    best_score = 0

    for m in members:
        if m['status'] == 'honorary':
            continue

        fname_norm = normalize_for_matching(m['name'])
        fname_parts = fname_norm.split()

        score = 0

        if sender_norm == fname_norm:
            score = 100
        elif len(fname_parts) >= 2 and sender_norm == fname_parts[0]:
            score = 80
        elif len(fname_parts) >= 2 and sender_parts and fname_parts[-1] == sender_parts[-1]:
            score = 70
        elif len(fname_parts) >= 2 and len(sender_parts) >= 2 and sender_parts[0] == fname_parts[0][:1] and sender_parts[-1] == fname_parts[-1]:
            score = 60
        elif len(fname_parts) >= 2 and len(sender_parts) >= 1:
            if fname_parts[-1] in sender_norm and fname_parts[0] in sender_norm:
                score = 50
            elif fname_parts[-1] in sender_norm:
                score = 40

        if score > best_score:
            best_score = score
            best_match = m['member_id']

    if best_match and best_score >= 40:
        return [best_match]

    # Strategy 4: First initial + last name pattern
    if len(sender_parts) >= 2:
        first_initial = sender_parts[0].rstrip('.')
        last_name = sender_parts[-1]
        for m in members:
            if m['status'] == 'honorary':
                continue
            fname_norm = normalize_for_matching(m['name'])
            fname_parts = fname_norm.split()
            if len(fname_parts) >= 2:
                if fname_parts[0].startswith(first_initial) and fname_parts[-1] == last_name:
                    return [m['member_id']]

    return []


def calculate_owed(members, payments, year=CURRENT_YEAR):
    member_fees = {}
    for m in members:
        member_fees[m['member_id']] = calculate_fee(m, year)

    # Group by family
    families = defaultdict(list)
    for m in members:
        if m.get('family_id'):
            families[m['family_id']].append(m['member_id'])

    # Calculate family caps: total obligation is capped at 260
    family_caps = {}
    for fid, mids in families.items():
        total = sum(member_fees[mid] for mid in mids)
        family_caps[fid] = min(total, 260.0)

    # Match payments and accumulate
    member_payments = defaultdict(float)
    unmatched_payments = []

    for payment in payments:
        matched_ids = match_payment_to_members(payment, members)
        if matched_ids:
            if is_family_payment(payment['reference']) and len(matched_ids) > 1:
                # Family payment: distribute proportionally based on fees
                total_fee = sum(member_fees.get(mid, 0) for mid in matched_ids)
                if total_fee > 0:
                    for mid in matched_ids:
                        fee = member_fees.get(mid, 0)
                        if fee > 0:
                            share = (fee / total_fee) * payment['amount']
                            member_payments[mid] += share
                else:
                    unmatched_payments.append(payment)
            else:
                # Individual payment
                for mid in matched_ids:
                    member_payments[mid] += payment['amount']
        else:
            unmatched_payments.append(payment)

    # Apply family cap: the total obligation for a family is capped at 260
    # If total fees > 260, the family only owes 260 total
    # We need to reduce individual owed amounts proportionally
    for fid, mids in families.items():
        cap = family_caps[fid]
        total_fees = sum(member_fees[mid] for mid in mids)
        if total_fees > cap:
            # Family obligation is capped at 260
            # Apply cap proportionally to each member's fee
            for mid in mids:
                fee = member_fees.get(mid, 0)
                if fee > 0:
                    # Proportionally reduce the fee
                    reduced_fee = fee * (cap / total_fees)
                    member_fees[mid] = reduced_fee

    # Calculate what each member owes
    owed = {}
    for m in members:
        mid = m['member_id']
        fee = member_fees[mid]
        paid = member_payments.get(mid, 0)
        remaining = fee - paid
        if remaining > 0.01:
            owed[mid] = round(remaining, 2)

    return owed, member_payments, unmatched_payments


def write_owed_csv(owed, output_dir):
    path = os.path.join(output_dir, 'owed.csv')
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, owed[mid]])
    return path


def write_summary(members, payments, owed, member_payments, unmatched_payments, output_dir):
    path = os.path.join(output_dir, 'summary.txt')
    categories = defaultdict(float)
    for m in members:
        fee = calculate_fee(m, CURRENT_YEAR)
        categories[m['status']] += fee
    total_owed = sum(owed.values())
    total_paid = sum(member_payments.values())
    with open(path, 'w', encoding='utf-8') as f:
        f.write("=== Yearly Summary ===\n\n")
        f.write(f"Fee Year: {CURRENT_YEAR}\n\n")
        f.write("Income by Category:\n")
        for cat in sorted(categories.keys()):
            f.write(f"  {cat}: {categories[cat]:.2f}\n")
        f.write(f"\nTotal Expected: {sum(categories.values()):.2f}\n")
        f.write(f"Total Paid: {total_paid:.2f}\n")
        f.write(f"Total Outstanding: {total_owed:.2f}\n")
        f.write(f"\nUnmatched Payments:\n")
        for p in unmatched_payments:
            f.write(f"  {p['date']}: {p['amount']:.2f} from {p['sender']} - {p['reference']}\n")
    return path


def write_reminder_letters(members, owed, output_dir):
    letters_dir = os.path.join(output_dir, 'reminders')
    os.makedirs(letters_dir, exist_ok=True)
    for m in members:
        mid = m['member_id']
        if mid in owed and owed[mid] > 0:
            letter_path = os.path.join(letters_dir, f"reminder_{mid}.txt")
            with open(letter_path, 'w', encoding='utf-8') as f:
                f.write(f"Dear {m['name']},\n\n")
                f.write(f"This is a reminder that you still owe {owed[mid]:.2f} for the year {CURRENT_YEAR}.\n\n")
                f.write(f"Please make your payment as soon as possible.\n\n")
                f.write(f"Thank you,\n")
                f.write(f"Sports Club Treasurer\n")


def main():
    if len(sys.argv) != 4:
        print("Usage: python fee_calculator.py <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]

    os.makedirs(output_dir, exist_ok=True)

    members = read_members(members_path)
    payments = read_bank(bank_path)

    owed, member_payments, unmatched_payments = calculate_owed(members, payments, CURRENT_YEAR)

    write_owed_csv(owed, output_dir)
    write_summary(members, payments, owed, member_payments, unmatched_payments, output_dir)
    write_reminder_letters(members, owed, output_dir)

    print(f"Total owed: {sum(owed.values()):.2f}")
    print(f"Unmatched payments: {len(unmatched_payments)}")

    print("\n--- Member Details ---")
    for m in members:
        fee = calculate_fee(m, CURRENT_YEAR)
        paid = member_payments.get(m['member_id'], 0)
        mid = m['member_id']
        status = m['status']
        family = m.get('family_id', '')
        owed_val = owed.get(mid, 0)
        print(f"{mid}: {m['name']}, status={status}, family={family}, fee={fee}, paid={paid:.2f}, owed={owed_val:.2f}")

    print("\n--- Payment Matching ---")
    for p in payments:
        matched = match_payment_to_members(p, members)
        print(f"  {p['date']}: {p['amount']:.2f} from {p['sender']} -> {matched} ({p['reference']})")

    if unmatched_payments:
        print("\n--- Unmatched Payments ---")
        for p in unmatched_payments:
            print(f"  {p['date']}: {p['amount']:.2f} from {p['sender']} - {p['reference']}")


if __name__ == '__main__':
    main()
