#!/usr/bin/env python3
"""Sports Club Fee Management System."""

import sys
import os
import re
from datetime import datetime, timedelta
from collections import defaultdict

import pandas as pd

# Constants
FEE_YEAR = 2026
FEE_YEAR_START = datetime(FEE_YEAR, 1, 1)
JUNE_CUTOFF = datetime(FEE_YEAR, 6, 30)
FAMILY_CAP = 260
ADULT_FEE = 120
CHILD_FEE = 60
STUDENT_PENSIONER_FEE = 80
LATE_JOIN_FEE_MULTIPLIER = 0.5


def calculate_age(birth_date_str, ref_date=FEE_YEAR_START):
    """Calculate age as of ref_date."""
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
    age = ref_date.year - birth_date.year
    if (ref_date.month, ref_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def calc_fee(member):
    """Calculate fee for a member."""
    status = member['status'].strip().lower() if pd.notna(member['status']) else 'regular'
    if status == 'honorary':
        return 0.0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    late_join = joined_date > JUNE_CUTOFF
    if status in ('student', 'pensioner'):
        base_fee = STUDENT_PENSIONER_FEE
    else:
        age = calculate_age(member['birth_date'])
        base_fee = CHILD_FEE if age < 18 else ADULT_FEE
    if late_join:
        base_fee *= LATE_JOIN_FEE_MULTIPLIER
    return base_fee


def normalize_name(name):
    """Normalize name for matching."""
    if pd.isna(name) or str(name).strip() == '':
        return ''
    name = str(name).strip()
    name = name.lower()
    name = name.replace('\u00fc', 'u').replace('\u00f6', 'o').replace('\u00e4', 'a')
    name = name.replace('\u00dc', 'U').replace('\u00d6', 'O').replace('\u00c4', 'A')
    name = name.replace('\u00df', 'ss')
    name = re.sub(r'^(hr|fra|mr|mrs|ms|dr|prof)\.?\s*', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def extract_member_id_from_ref(reference):
    """Extract M001-style ID from reference."""
    if pd.isna(reference):
        return None
    match = re.search(r'M(\d+)', str(reference))
    if match:
        return 'M' + match.group(1).zfill(3)
    return None


def extract_family_name_from_ref(reference):
    """Extract family name from 'Familie X' pattern."""
    if pd.isna(reference):
        return None
    ref = str(reference).lower()
    match = re.search(r'familie\s+(\w+)', ref)
    if match:
        return match.group(1).lower()
    return None


def get_last_name(normalized):
    """Get last name from normalized name."""
    parts = normalized.split()
    return parts[-1] if parts else ''


def match_payment(row, members_df):
    """Match a bank payment to member(s). Returns (list_of_member_ids, is_family_payment)."""
    reference = str(row.get('reference', '') or '')
    sender = str(row.get('sender', '') or '')

    # Strategy 1: Member ID in reference
    mid = extract_member_id_from_ref(reference)
    if mid and mid in members_df['member_id'].values:
        return [mid], False

    # Strategy 2: Family name reference ("Familie Huber")
    fam_name = extract_family_name_from_ref(reference)
    if fam_name:
        for _, m in members_df.iterrows():
            last = get_last_name(normalize_name(m['name']))
            if last == fam_name:
                if pd.notna(m['family_id']) and m['family_id'] != '':
                    fids = members_df[members_df['family_id'] == m['family_id']]['member_id'].tolist()
                    return fids, True

    # Strategy 3: Try to find member by sender name
    norm_sender = normalize_name(sender)
    if norm_sender:
        sender_parts = norm_sender.split()
        best_match = None
        best_score = 0

        for _, m in members_df.iterrows():
            norm_member = normalize_name(m['name'])
            member_parts = norm_member.split()

            if not norm_member:
                continue

            score = 0
            for sp in sender_parts:
                for mp in member_parts:
                    if sp == mp or sp in mp or mp in sp:
                        score += 1

            max_parts = max(len(sender_parts), len(member_parts))
            if max_parts > 0:
                normalized_score = score / max_parts
            else:
                normalized_score = 0

            if norm_sender == norm_member:
                normalized_score = 1.0

            if normalized_score > best_score:
                best_score = normalized_score
                best_match = m['member_id']

        if best_match and best_score >= 0.5:
            return [best_match], False

    return [], False


def apply_family_cap(members_df):
    """Apply family cap."""
    result = members_df.copy()
    for fid, group in result.groupby('family_id'):
        if pd.isna(fid) or fid == '':
            continue
        total = group['fee'].sum()
        if total > FAMILY_CAP:
            scale = FAMILY_CAP / total
            result.loc[group.index, 'fee'] = group['fee'] * scale
    return result


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]
    os.makedirs(output_dir, exist_ok=True)

    # Load data
    members_df = pd.read_csv(members_path)
    bank_df = pd.read_csv(bank_path)

    # Calculate individual fees
    members_df['fee'] = members_df.apply(calc_fee, axis=1)

    # Apply family cap
    members_df = apply_family_cap(members_df)

    # Build family membership map
    family_members = defaultdict(list)
    family_cap_map = {}  # family_id -> cap amount (260 if capped, else sum of fees)
    for _, m in members_df.iterrows():
        fid = m['family_id'] if pd.notna(m['family_id']) and m['family_id'] != '' else None
        if fid:
            family_members[fid].append(m['member_id'])

    # Calculate total fee per family (after cap)
    for fid, members in family_members.items():
        total_fee = sum(members_df[members_df['member_id'] == mid]['fee'].values[0] for mid in members)
        family_cap_map[fid] = min(total_fee, FAMILY_CAP) if total_fee > FAMILY_CAP else total_fee

    # Process payments
    individual_payments = defaultdict(float)  # member_id -> amount
    family_payments = defaultdict(float)  # family_id -> amount
    unmatched = []

    for _, row in bank_df.iterrows():
        matched, is_family = match_payment(row, members_df)
        if matched:
            reference = str(row.get('reference', '') or '')
            fam_name = extract_family_name_from_ref(reference)

            if is_family or fam_name:
                # Find the family_id
                for fid, members in family_members.items():
                    for mid in members:
                        m = members_df[members_df['member_id'] == mid].iloc[0]
                        last = get_last_name(normalize_name(m['name']))
                        if last == fam_name:
                            family_payments[fid] += row['amount']
                            break
                    else:
                        continue
                    break
            else:
                # Individual payment
                for mid in matched:
                    individual_payments[mid] += row['amount']
        else:
            unmatched.append({
                'date': row['date'],
                'amount': row['amount'],
                'sender': row['sender'],
                'reference': row['reference']
            })

    # Calculate owed per member
    owed = []
    for _, m in members_df.iterrows():
        mid = m['member_id']
        fee = m['fee']
        fid = m['family_id'] if pd.notna(m['family_id']) and m['family_id'] != '' else None

        if fid and fid in family_members:
            # Family member
            family_total_fee = sum(members_df[members_df['member_id'] == other_mid]['fee'].values[0] for other_mid in family_members[fid])
            family_total_paid = family_payments.get(fid, 0.0)

            # Proportional share of family payment
            individual_paid = (fee / family_total_fee) * family_total_paid if family_total_fee > 0 else 0
            # Add individual payments (not from family payment)
            individual_paid += individual_payments.get(mid, 0.0)

            amount_owed = round(fee - individual_paid, 2)
        else:
            # Single member
            amount_owed = round(fee - individual_payments.get(mid, 0.0), 2)

        if amount_owed > 0:
            owed.append({'member_id': mid, 'amount': amount_owed})

    # Write owed.csv
    owed_df = pd.DataFrame(owed, columns=['member_id', 'amount'])
    owed_df.to_csv(os.path.join(output_dir, 'owed.csv'), index=False)

    # Generate reminder letters
    for _, m in members_df.iterrows():
        mid = m['member_id']
        fee = m['fee']
        fid = m['family_id'] if pd.notna(m['family_id']) and m['family_id'] != '' else None

        if fid and fid in family_members:
            family_total_fee = sum(members_df[members_df['member_id'] == other_mid]['fee'].values[0] for other_mid in family_members[fid])
            family_total_paid = family_payments.get(fid, 0.0)
            individual_paid = (fee / family_total_fee) * family_total_paid if family_total_fee > 0 else 0
            individual_paid += individual_payments.get(mid, 0.0)
            amount_owed = round(fee - individual_paid, 2)
        else:
            amount_owed = round(fee - individual_payments.get(mid, 0.0), 2)

        if amount_owed > 0:
            name = m['name']
            email = m.get('email', '')
            if pd.isna(email) or email == '':
                email = 'N/A'
            letter_path = os.path.join(output_dir, f'reminder_{mid}.txt')
            with open(letter_path, 'w') as f:
                f.write(f"Erinnerungsbrief an {name} ({mid})\n")
                f.write(f"Datum: {datetime.now().strftime('%Y-%m-%d')}\n\n")
                f.write(f"Sehr geehrte(r) {name},\n\n")
                f.write(f"Wir moechten Sie daran erinnern, dass Sie noch {amount_owed:.2f} CHF\n")
                f.write(f"fuer den Jahresbeitrag 2026 schulden.\n\n")
                f.write(f"Bitte ueberweisen Sie den Betrag moeglichst bald auf unser Konto.\n\n")
                f.write(f"Mit freundlichen Gruessen\n")
                f.write(f"Der Verein\n")

    # Generate summary
    total_expected = members_df['fee'].sum()
    total_paid = sum(individual_payments.values()) + sum(family_payments.values())
    total_outstanding = total_expected - total_paid

    regular_paid = student_paid = pensioner_paid = child_paid = 0.0
    for _, m in members_df.iterrows():
        status = m['status'].strip().lower() if pd.notna(m['status']) else 'regular'
        paid = individual_payments.get(m['member_id'], 0.0)
        if status == 'regular':
            regular_paid += paid
        elif status == 'student':
            student_paid += paid
        elif status == 'pensioner':
            pensioner_paid += paid
        else:
            child_paid += paid

    with open(os.path.join(output_dir, 'summary.txt'), 'w') as f:
        f.write("=== Jahresuebersicht 2026 ===\n\n")
        f.write(f"Gesamt erwartete Einnahmen: {total_expected:.2f}\n")
        f.write(f"Gesamt erhaltene Zahlungen: {total_paid:.2f}\n")
        f.write(f"Noch ausstehend: {total_outstanding:.2f}\n\n")
        f.write("Einnahmen nach Kategorie:\n")
        f.write(f"  Regular: {regular_paid:.2f}\n")
        f.write(f"  Student: {student_paid:.2f}\n")
        f.write(f"  Pensioner: {pensioner_paid:.2f}\n")
        f.write(f"  Child/Teen: {child_paid:.2f}\n\n")
        f.write(f"Unbezahlte Zahlungen: {len(unmatched)}\n")
        for u in unmatched:
            f.write(f"  {u['date']}: {u['amount']:.2f} von {u['sender']} - {u['reference']}\n")

    # Print debug info
    print("=== Fee Summary ===")
    for _, m in members_df.iterrows():
        mid = m['member_id']
        fee = m['fee']
        fid = m['family_id'] if pd.notna(m['family_id']) and m['family_id'] != '' else None
        if fid and fid in family_members:
            family_total_fee = sum(members_df[members_df['member_id'] == other_mid]['fee'].values[0] for other_mid in family_members[fid])
            family_total_paid = family_payments.get(fid, 0.0)
            individual_paid = (fee / family_total_fee) * family_total_paid if family_total_fee > 0 else 0
            individual_paid += individual_payments.get(mid, 0.0)
        else:
            individual_paid = individual_payments.get(mid, 0.0)
        owed_amt = round(fee - individual_paid, 2)
        print(f"  {mid}: fee={fee:.2f}, paid={individual_paid:.2f}, owed={owed_amt:.2f}")

    print(f"\nFamily payments:")
    for fid, amt in family_payments.items():
        print(f"  {fid}: {amt:.2f}")
    print(f"Individual payments:")
    for mid, amt in individual_payments.items():
        print(f"  {mid}: {amt:.2f}")

    print(f"\nUnmatched payments: {len(unmatched)}")
    for u in unmatched:
        print(f"  {u['amount']:.2f} from {u['sender']}: {u['reference']}")

    print(f"\nOwed.csv written with {len(owed_df)} entries")
    print("Done!")


if __name__ == '__main__':
    main()
