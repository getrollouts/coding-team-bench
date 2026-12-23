#!/usr/bin/env python3
"""Club fee calculator program."""

import csv
import os
import re
import sys
from datetime import date


def simple_edit_distance(s1, s2):
    """Simple Levenshtein edit distance."""
    if len(s1) < len(s2):
        return simple_edit_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def compute_fee(member, fee_year=2026):
    """Compute the individual fee for a member (before family cap)."""
    birth = date.fromisoformat(member['birth_date'])
    joined = date.fromisoformat(member['joined'])
    status = member['status'].strip()

    age = fee_year - birth.year
    if (birth.month, birth.day) > (7, 1):
        age -= 1

    if status == 'honorary':
        fee = 0
    elif status == 'student':
        fee = 80
    elif status == 'pensioner':
        fee = 80
    else:
        if age < 18:
            fee = 60
        else:
            fee = 120

    if joined > date(fee_year, 6, 30):
        fee = fee / 2

    return fee


def name_match(sender, members):
    """Try to match sender name to a member."""
    sender_lower = sender.lower()

    for mid, m in members.items():
        if sender_lower == m['name'].lower():
            return mid

    sender_parts = sender_lower.split()
    best_match = None
    best_score = 0

    for mid, m in members.items():
        name_lower = m['name'].lower()
        name_parts = name_lower.split()
        score = 0

        for sp in sender_parts:
            if len(sp) <= 1:
                continue
            for np in name_parts:
                if sp == np:
                    score += 15
                elif np.startswith(sp) or sp.startswith(np):
                    score += 8
                elif len(np) >= 3 and len(sp) >= 3:
                    dist = simple_edit_distance(sp, np)
                    max_len = max(len(sp), len(np))
                    if max_len >= 3 and dist <= max(1, max_len // 4):
                        score += 5
                if len(sender_parts) == 2 and len(name_parts) == 2:
                    if sp == name_parts[1] and sender_parts[1] == name_parts[0]:
                        score += 10
            if len(sp) == 2 and sp[1] == '.':
                initial = sp[0]
                for np in name_parts:
                    if np.startswith(initial):
                        score += 3

        if score > best_score:
            best_score = score
            best_match = mid

    if best_score >= 5:
        return best_match
    return None


def match_payment(payment, members, families):
    """Match a bank payment to a member or family."""
    ref = payment['reference']
    sender = payment['sender']
    matched_member = None
    matched_family = None

    mid_match = re.search(r'M(\d{3})', ref)
    if mid_match:
        mid = 'M' + mid_match.group(1)
        if mid in members:
            matched_member = mid

    if not matched_member:
        ref_lower = ref.lower()
        if re.search(r'familie|fam[.]?', ref_lower):
            fam_match = re.search(r'(?:familie|fam[.]?)\s+(\w+)', ref_lower)
            if fam_match:
                fam_name = fam_match.group(1)
                for fid, mids in families.items():
                    for mid in mids:
                        name_lower = members[mid]['name'].lower()
                        if fam_name in name_lower or name_lower.endswith(fam_name):
                            matched_family = fid
                            break
                    if matched_family:
                        break

    if not matched_member and not matched_family:
        matched_member = name_match(sender, members)

    return matched_member, matched_family


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_file = sys.argv[1]
    bank_file = sys.argv[2]
    output_dir = sys.argv[3]

    os.makedirs(output_dir, exist_ok=True)

    members = {}
    with open(members_file, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            members[row['member_id'].strip()] = row

    payments = []
    with open(bank_file, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            payments.append(row)

    # Build family groups
    families = {}
    for mid, m in members.items():
        fid = m.get('family_id', '').strip()
        if fid:
            if fid not in families:
                families[fid] = []
            families[fid].append(mid)

    # Compute individual fees (before family cap)
    individual_fees = {}
    for mid, m in members.items():
        individual_fees[mid] = compute_fee(m)

    # Compute family owed (capped at 260)
    family_owed = {}
    for fid, mids in families.items():
        total = sum(individual_fees[mid] for mid in mids)
        family_owed[fid] = min(total, 260)

    # Compute effective individual fees after family cap
    # If family total > 260, reduce proportionally
    effective_fees = {}
    for mid, m in members.items():
        fid = m.get('family_id', '').strip()
        if fid and fid in families:
            total_individual = sum(individual_fees[m] for m in families[fid])
            if total_individual > 260:
                effective_fees[mid] = (individual_fees[mid] / total_individual) * 260
            else:
                effective_fees[mid] = individual_fees[mid]
        else:
            effective_fees[mid] = individual_fees[mid]

    # Match payments
    member_paid = {}
    family_paid = {}

    for p in payments:
        amount = float(p['amount'])
        matched_member, matched_family = match_payment(p, members, families)

        if matched_member:
            member_paid[matched_member] = member_paid.get(matched_member, 0) + amount
        elif matched_family:
            family_paid[matched_family] = family_paid.get(matched_family, 0) + amount

    # Compute owed amounts using effective fees
    results = []
    for mid in sorted(members.keys()):
        fee = effective_fees[mid]
        if fee == 0:
            continue

        paid_individual = member_paid.get(mid, 0)
        fid = members[mid].get('family_id', '').strip()

        if fid and fid in family_paid:
            total_individual_fee = sum(individual_fees[m] for m in families[fid])
            total_family_fee = family_owed[fid]
            family_paid_total = family_paid[fid]

            member_share = (individual_fees[mid] / total_individual_fee) * total_family_fee
            member_paid_share = (individual_fees[mid] / total_individual_fee) * family_paid_total

            owed = round(max(0, member_share - member_paid_share), 2)
        else:
            owed = round(max(0, fee - paid_individual), 2)

        if owed > 0.005:
            results.append((mid, owed))

    owed_file = os.path.join(output_dir, 'owed.csv')
    with open(owed_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid, amount in results:
            writer.writerow([mid, f"{amount:.2f}"])

    print(f"Wrote {len(results)} members with outstanding balance to {owed_file}")


if __name__ == '__main__':
    main()
