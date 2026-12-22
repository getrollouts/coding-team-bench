#!/usr/bin/env python3
"""Sports Club Fee Management System"""

import sys
import os
import re
import unicodedata
from collections import defaultdict

import pandas as pd


def load_members(path):
    df = pd.read_csv(path)
    df['birth_date'] = pd.to_datetime(df['birth_date'])
    df['joined'] = pd.to_datetime(df['joined'])
    return df


def load_bank(path):
    df = pd.read_csv(path)
    df['date'] = pd.to_datetime(df['date'])
    return df


def determine_year(bank_df):
    years = bank_df['date'].dt.year.unique()
    if len(years) > 0:
        return int(max(years))
    return 2026


def normalize_name(name):
    if pd.isna(name):
        return ""
    name = str(name).strip()
    name = re.sub(r'^(Hr|Hr\.\.|Frau|Fr\.)\.?\s*', '', name, flags=re.IGNORECASE)
    name = ' '.join(name.lower().split())
    name = unicodedata.normalize('NFD', name)
    name = name.encode('ascii', 'ignore').decode('ascii')
    return name


def extract_member_id_from_reference(reference):
    if pd.isna(reference):
        return None
    match = re.search(r'M\d{3}', str(reference))
    if match:
        return match.group(0)
    return None


def find_family_by_name(family_name, members_df):
    for _, member in members_df.iterrows():
        if pd.notna(member['family_id']) and str(member['family_id']).strip():
            family_members = members_df[members_df['family_id'] == member['family_id']]
            for fm in family_members.itertuples():
                names = normalize_name(fm.name).split()
                if names and names[-1] == family_name.lower():
                    return list(family_members['member_id'])
    return []


def match_payment_to_member(payment, members_df, year):
    """Match a bank payment to a member or family.
    Returns:
        - member_id string if matched to an individual
        - list of member_ids if matched to a family
        - None if unmatched
    """
    reference = str(payment['reference']) if pd.notna(payment['reference']) else ''
    sender = str(payment['sender']) if pd.notna(payment['sender']) else ''

    # Step 1: Try to extract member ID from reference (M###)
    member_id = extract_member_id_from_reference(reference)
    if member_id:
        mask = members_df['member_id'] == member_id
        if mask.any():
            return member_id

    # Step 2: Try to match family name from reference ("Familie XXX")
    family_name_match = re.search(r'Familie\s+(\w+)', reference, re.IGNORECASE)
    if family_name_match:
        family_name = family_name_match.group(1).lower()
        family_members = find_family_by_name(family_name, members_df)
        if family_members:
            return family_members

    # Step 3: If reference contains "Familie" and sender is a known family member,
    # treat as family payment
    normalized_sender = normalize_name(sender)
    if normalized_sender and 'familie' in reference.lower():
        for _, m in members_df.iterrows():
            mname = normalize_name(m['name'])
            if normalized_sender == mname and pd.notna(m['family_id']):
                fid = str(m['family_id'])
                family_members = members_df[members_df['family_id'] == m['family_id']]
                return list(family_members['member_id'])

    # Step 4: Try name matching
    best_match = None
    best_score = 0
    sender_parts = normalized_sender.split()

    for _, member in members_df.iterrows():
        if pd.notna(member['status']) and str(member['status']).strip().lower() == 'honorary':
            continue
        member_name = normalize_name(member['name'])
        member_parts = member_name.split()

        # Exact match
        if normalized_sender == member_name:
            score = 100
            if score > best_score:
                best_score = score
                best_match = member['member_id']
            continue

        # Last name matching
        if sender_parts and member_parts:
            last_name_sender = sender_parts[-1]
            last_name_member = member_parts[-1]

            # First name check (if sender has 2+ parts)
            if len(sender_parts) >= 2 and len(member_parts) >= 2:
                first_name_sender = sender_parts[0]
                first_name_member = member_parts[0]
                if len(first_name_sender) == 1 and first_name_member.startswith(first_name_sender):
                    score = 30
                    if score > best_score:
                        best_score = score
                        best_match = member['member_id']
                elif first_name_sender == first_name_member:
                    score = 80
                    if score > best_score:
                        best_score = score
                        best_match = member['member_id']

                # First name == last name of sender (e.g., "Baumann Kevin" -> Kevin Baumann)
                if len(sender_parts) == 2 and len(member_parts) >= 2:
                    if sender_parts[0] == member_parts[-1]:
                        score = 50
                        if score > best_score:
                            best_score = score
                            best_match = member['member_id']

            # Last name match
            if last_name_sender == last_name_member:
                score = 50
                if len(sender_parts) == 1:
                    score = 40
                if score > best_score:
                    best_score = score
                    best_match = member['member_id']

            # Common words
            common = set(sender_parts) & set(member_parts)
            if len(common) >= 2:
                score = 60
                if score > best_score:
                    best_score = score
                    best_match = member['member_id']

    if best_match:
        return best_match

    # Step 5: Try matching from reference words (e.g., "Beitrag Urs" -> match "Urs")
    ref_words = reference.split()
    for word in reversed(ref_words):
        word_clean = normalize_name(word)
        if len(word_clean) > 2 and word_clean.isalpha():
            for _, member in members_df.iterrows():
                member_name = normalize_name(member['name'])
                member_parts = member_name.split()
                if member_parts and member_parts[-1] == word_clean:
                    return member['member_id']

    return None


def calculate_fee(member, year):
    status = member['status'].strip().lower() if pd.notna(member['status']) else 'regular'

    if status == 'honorary':
        return 0.0

    birth_date = member['birth_date']
    jan1 = pd.Timestamp(f"{year}-01-01")
    age = (jan1 - birth_date).days // 365

    if age < 18:
        base_fee = 60.0
    elif status == 'student':
        base_fee = 80.0
    elif status == 'pensioner':
        base_fee = 80.0
    else:
        base_fee = 120.0

    joined_date = member['joined']
    june30 = pd.Timestamp(f"{year}-06-30")
    if joined_date > june30:
        base_fee = base_fee / 2.0

    return base_fee


def get_family_id(member_fees, mid):
    info = member_fees.get(mid, {})
    fid = info.get('family_id')
    if fid and pd.notna(fid):
        return str(fid)
    return None


def process_payments(members_df, bank_df, year):
    member_fees = {}
    for _, member in members_df.iterrows():
        mid = member['member_id']
        fee = calculate_fee(member, year)
        fid = member.get('family_id', None)
        if pd.notna(fid):
            fid = str(fid)
        else:
            fid = None
        member_fees[mid] = {'fee': fee, 'family_id': fid}

    member_payments = defaultdict(float)
    family_payments = defaultdict(float)
    unmatched_payments = []
    matched_payments = []

    for _, payment in bank_df.iterrows():
        amount = float(payment['amount'])
        result = match_payment_to_member(payment, members_df, year)

        if isinstance(result, list):
            family_id = None
            for mid in result:
                fid = get_family_id(member_fees, mid)
                if fid:
                    family_id = fid
                    break
            if family_id:
                family_payments[family_id] += amount
                for mid in result:
                    matched_payments.append({
                        'member_id': mid,
                        'amount': amount,
                        'type': 'family'
                    })
            else:
                unmatched_payments.append({
                    'date': payment['date'],
                    'amount': amount,
                    'sender': payment['sender'],
                    'reference': payment['reference']
                })
        elif result:
            member_payments[result] += amount
            matched_payments.append({
                'member_id': result,
                'amount': amount,
                'type': 'individual'
            })
        else:
            unmatched_payments.append({
                'date': payment['date'],
                'amount': amount,
                'sender': payment['sender'],
                'reference': payment['reference']
            })

    # Calculate owed amounts
    member_owed = {}

    # Process family members
    family_ids = set()
    for mid, info in member_fees.items():
        if get_family_id(member_fees, mid):
            family_ids.add(get_family_id(member_fees, mid))

    for fid in family_ids:
        family_members_list = [mid for mid, info in member_fees.items() if get_family_id(member_fees, mid) == fid]
        total_individual_fees = sum(member_fees[m]['fee'] for m in family_members_list)
        family_cap = min(total_individual_fees, 260.0)
        family_total_paid = family_payments.get(fid, 0.0)

        for mid in family_members_list:
            fee = member_fees[mid]['fee']
            if total_individual_fees > 0:
                proportion = fee / total_individual_fees
            else:
                proportion = 0

            effective_fee = min(fee, family_cap * proportion)
            effective_paid = min(family_total_paid * proportion, family_cap * proportion)

            owed = max(0, effective_fee - effective_paid)
            if owed > 0:
                member_owed[mid] = round(owed, 2)

    # Process non-family members
    for mid, info in member_fees.items():
        if get_family_id(member_fees, mid):
            continue
        fee = info['fee']
        payments = member_payments.get(mid, 0.0)
        owed = max(0, fee - payments)
        if owed > 0:
            member_owed[mid] = round(owed, 2)

    return member_owed, unmatched_payments, matched_payments, family_payments, member_fees


def generate_reminders(members_df, member_owed, output_dir):
    for mid, amount in member_owed.items():
        member = members_df[members_df['member_id'] == mid].iloc[0]
        name = member['name']
        letter_lines = [
            "Reminder Letter",
            "",
            f"Dear {name},",
            "",
            "We hope this letter finds you well. We are writing to remind you that your membership",
            "fee for the year 2026 is still outstanding.",
            "",
            f"Amount owed: {amount:.2f}",
            "",
            "Please make your payment as soon as possible to avoid any additional fees.",
            "",
            "Thank you for your membership in our sports club!",
            "",
            "Best regards,",
            "The Club Treasurer",
            ""
        ]
        letter_content = "\n".join(letter_lines)
        letter_path = os.path.join(output_dir, f"reminder_{mid}.txt")
        with open(letter_path, 'w') as f:
            f.write(letter_content)


def generate_summary(members_df, member_owed, unmatched_payments, matched_payments, member_fees, output_dir):
    categories = {'regular': 0, 'student': 0, 'pensioner': 0, 'honorary': 0}
    for _, member in members_df.iterrows():
        status = member['status'].strip().lower() if pd.notna(member['status']) else 'regular'
        if status in categories:
            categories[status] += calculate_fee(member, 2026)

    total_income = sum(float(p['amount']) for p in matched_payments)
    total_outstanding = sum(member_owed.values())
    total_expected = sum(info['fee'] for info in member_fees.values())

    summary_lines = [
        "Yearly Summary Report",
        "",
        f"Total expected income: {total_expected:.2f}",
        f"Total income received: {total_income:.2f}",
        f"Total outstanding: {total_outstanding:.2f}",
        "",
        "Income by category:",
        f"- Regular: {categories['regular']:.2f}",
        f"- Students: {categories['student']:.2f}",
        f"- Pensioners: {categories['pensioner']:.2f}",
        f"- Honorary: {categories['honorary']:.2f}",
        "",
        f"Unmatched payments: {len(unmatched_payments)}",
    ]

    if unmatched_payments:
        summary_lines.append("")
        summary_lines.append("Unmatched payments:")
        for p in unmatched_payments:
            summary_lines.append(
                f"  {p['date'].strftime('%Y-%m-%d')}: {p['amount']:.2f} from {p['sender']} - {p['reference']}"
            )

    summary_content = "\n".join(summary_lines)
    summary_path = os.path.join(output_dir, "summary.txt")
    with open(summary_path, 'w') as f:
        f.write(summary_content)


def main():
    if len(sys.argv) != 4:
        print("Usage: python club_manager.py <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]

    os.makedirs(output_dir, exist_ok=True)

    members_df = load_members(members_path)
    bank_df = load_bank(bank_path)

    year = determine_year(bank_df)
    print(f"Processing year: {year}")

    member_owed, unmatched_payments, matched_payments, family_payments, member_fees = process_payments(
        members_df, bank_df, year
    )

    owed_df = pd.DataFrame(list(member_owed.items()), columns=['member_id', 'amount'])
    owed_df.to_csv(os.path.join(output_dir, 'owed.csv'), index=False)
    print(f"Wrote owed.csv with {len(owed_df)} members")

    generate_reminders(members_df, member_owed, output_dir)
    generate_summary(members_df, member_owed, unmatched_payments, matched_payments, member_fees, output_dir)

    print("Done!")


if __name__ == '__main__':
    main()
