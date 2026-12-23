#!/usr/bin/env python3
"""Club fee management system.

Reads members.csv and bank.csv, calculates what each member owes,
and writes owed.csv to the output directory.
"""

import csv
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, date, timedelta


def normalize_german(s):
    """Normalize German umlauts and special chars to ASCII equivalents."""
    s = s.lower().strip()
    s = s.replace('ä', 'ae')
    s = s.replace('ö', 'oe')
    s = s.replace('ü', 'ue')
    s = s.replace('Ä', 'Ae')
    s = s.replace('Ö', 'Oe')
    s = s.replace('Ü', 'Ue')
    s = s.replace('ß', 'ss')
    return s


def parse_date(s):
    """Parse a date string in YYYY-MM-DD format."""
    return datetime.strptime(s.strip(), "%Y-%m-%d").date()


def read_members(path):
    """Read members from CSV file."""
    members = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(row)
    return members


def read_bank(path):
    """Read bank payments from CSV file."""
    payments = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payments.append(row)
    return payments


def determine_reference_year(bank_payments):
    """Determine the reference year from bank payments."""
    if bank_payments:
        first_payment = bank_payments[0]
        return parse_date(first_payment['date']).year
    return 2026


def calculate_individual_fee(member, reference_year):
    """Calculate the fee for a single member."""
    status = member['status'].strip().lower()

    if status == 'honorary':
        return 0.0

    birth = parse_date(member['birth_date'])
    age = reference_year - birth.year

    if status == 'pensioner':
        base_fee = 80.0
    elif status == 'student':
        base_fee = 80.0
    elif age < 18:
        base_fee = 60.0
    else:
        base_fee = 120.0

    # Check if joined after end of June
    joined = parse_date(member['joined'])
    if joined.year == reference_year and joined.month > 6:
        base_fee = base_fee / 2.0

    return base_fee


def build_family_map(members):
    """Build a mapping of family_id to list of member_ids."""
    families = defaultdict(list)
    for m in members:
        fid = m.get('family_id', '').strip()
        if fid:
            families[fid].append(m['member_id'])
    return families


def find_family_by_name(families, members_by_id, family_name):
    """Find a family by a name fragment. Returns family_id and member_ids or None."""
    family_name_norm = normalize_german(family_name)
    for fid, mids in families.items():
        for mid in mids:
            m = members_by_id[mid]
            member_name_norm = normalize_german(m['name'])
            if family_name_norm in member_name_norm:
                return fid, mids
    return None


def match_payment_to_member(payment, members_by_id, families, reference_year):
    """Try to match a bank payment to member(s).

    Returns a list of member_ids that this payment should be credited to.
    Returns empty list if unmatched.
    """
    ref = payment['reference'].strip()
    sender = payment['sender'].strip()
    ref_lower = ref.lower()
    sender_lower = sender.lower()

    # 1. Check for member number in reference
    mid_match = re.search(r'(M\d+)', ref)
    if mid_match:
        mid = mid_match.group(1)
        if mid in members_by_id:
            return [mid]

    # 2. Check for family payment patterns
    # Pattern A: "Familie XXX" where XXX is a name
    familie_match = re.search(r'familie\s+(.+?)(?:\s|$)', ref_lower)
    if familie_match:
        family_name = familie_match.group(1).strip()
        # Remove year suffixes and common words
        family_name = re.sub(r'\s*(\d{4})$', '', family_name).strip()
        family_name = re.sub(r'\s*(teilzahlung|rest|zahlung|beitrag|mitgliedschaft|teil)$', '', family_name, flags=re.IGNORECASE).strip()
        family_name = re.sub(r'\s*(kuchen|spende|grillfest|dorffest)$', '', family_name, flags=re.IGNORECASE).strip()

        result = find_family_by_name(families, members_by_id, family_name)
        if result:
            return result[1]

    # Pattern B: "Familie" appears but at the end or as a keyword (e.g., "Rest Familie", "Familie ABC Teilzahlung")
    if 'familie' in ref_lower:
        # Try to find family by sender's surname
        sender_parts = sender_lower.split()
        if sender_parts:
            # Get the last name part from sender
            sender_surname = sender_parts[-1].lower()
            sender_surname_norm = normalize_german(sender_surname)
            for fid, mids in families.items():
                for mid in mids:
                    m = members_by_id[mid]
                    member_name_norm = normalize_german(m['name'])
                    if sender_surname_norm in member_name_norm:
                        return mids

    # 3. Try name matching with scoring
    best_matches = []
    best_score = 0

    for mid, m in members_by_id.items():
        name = m['name'].lower()
        name_norm = normalize_german(name)
        name_parts = name_norm.split()

        sender_norm = normalize_german(sender)
        sender_parts = sender_norm.split()

        ref_norm = normalize_german(ref)
        ref_parts = ref_norm.split()

        score = 0

        # Score each name part against sender and reference
        for np in name_parts:
            if len(np) <= 2:
                continue
            for sp in sender_parts + ref_parts:
                if np in sp or sp in np:
                    score += 2

        # Check for reversed name order (sender is "Last First" instead of "First Last")
        if len(name_parts) >= 2 and len(sender_parts) >= 2:
            if name_parts[-1] in sender_parts and name_parts[0] in sender_parts:
                score += 3

        # Check for initial matching (e.g., "s. meier" matches "sandra meier")
        if len(sender_parts) >= 2:
            first_initial = sender_parts[0].rstrip('.').lower()
            last_name = sender_parts[-1].lower()
            if len(first_initial) == 1 and first_initial in name_parts[0]:
                if last_name in name_parts[-1] or last_name == name_parts[-1]:
                    score += 4

        # Check for "Hr." or "Fr." honorifics
        if sender_parts and sender_parts[0] in ('hr.', 'fr.'):
            for sp in sender_parts[1:]:
                for np in name_parts:
                    if np in sp or sp in np:
                        score += 2

        if score > best_score:
            best_score = score
            best_matches = [mid]
        elif score == best_score and score > 0:
            best_matches.append(mid)

    # If we have a good match (score >= 4), return it
    if best_score >= 4 and best_matches:
        return best_matches

    return []


def calculate_owed(members, bank_payments, output_dir):
    """Calculate what each member owes and write owed.csv."""
    reference_year = determine_reference_year(bank_payments)

    members_by_id = {m['member_id']: m for m in members}
    families = build_family_map(members)

    # Calculate individual fees
    individual_fees = {}
    for mid, m in members_by_id.items():
        individual_fees[mid] = calculate_individual_fee(m, reference_year)

    # Process payments
    payments_by_member = defaultdict(float)  # member_id -> total paid
    unmatched_payments = []

    for p in bank_payments:
        amount = float(p['amount'])
        matched = match_payment_to_member(p, members_by_id, families, reference_year)

        if matched:
            # For family payments, distribute proportionally
            if len(matched) > 1:
                total_fee = sum(individual_fees[mid] for mid in matched)
                if total_fee > 0:
                    for mid in matched:
                        share = amount * (individual_fees[mid] / total_fee)
                        payments_by_member[mid] += share
                else:
                    unmatched_payments.append(p)
            else:
                payments_by_member[matched[0]] += amount
        else:
            unmatched_payments.append(p)

    # Calculate family totals
    family_totals_paid = defaultdict(float)
    for mid, paid in payments_by_member.items():
        m = members_by_id[mid]
        fid = m.get('family_id', '').strip()
        if fid:
            family_totals_paid[fid] += paid

    # Calculate owed per member, respecting family cap
    owed = {}
    for mid, m in members_by_id.items():
        fee = individual_fees[mid]
        paid = payments_by_member.get(mid, 0.0)

        # Check if this member is in a family
        fid = m.get('family_id', '').strip()

        if fid and fid in families:
            # Family member - apply family cap
            total_family_fee = sum(individual_fees[fmid] for fmid in families[fid])
            total_family_paid = family_totals_paid[fid]

            # The family's effective obligation is capped at 260
            effective_family_fee = min(total_family_fee, 260.0)
            family_remaining = max(0.0, effective_family_fee - total_family_paid)

            # Distribute family remaining proportionally
            if total_family_fee > 0:
                member_share = fee / total_family_fee
                member_owed = family_remaining * member_share
            else:
                member_owed = 0.0

            # Also check individual overpayment
            individual_remaining = fee - paid
            if individual_remaining < 0:
                individual_remaining = 0.0

            # The member owes the minimum of individual remaining and proportional family share
            member_owed = min(individual_remaining, member_owed)
            member_owed = max(0.0, member_owed)
        else:
            # Single member
            member_owed = fee - paid
            if member_owed < 0:
                member_owed = 0.0

        if member_owed > 0.01:  # Still owes something
            owed[mid] = round(member_owed, 2)

    # Write owed.csv
    os.makedirs(output_dir, exist_ok=True)
    owed_path = os.path.join(output_dir, 'owed.csv')
    with open(owed_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, owed[mid]])

    return owed, unmatched_payments


def main():
    if len(sys.argv) != 4:
        print("Usage: python club_fees.py <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]

    members = read_members(members_path)
    bank_payments = read_bank(bank_path)

    owed, unmatched = calculate_owed(members, bank_payments, output_dir)

    # Print summary
    print(f"Processed {len(members)} members and {len(bank_payments)} payments")
    print(f"Members still owing: {len(owed)}")
    print(f"Unmatched payments: {len(unmatched)}")

    for mid in sorted(owed.keys()):
        print(f"  {mid}: {owed[mid]}")


if __name__ == '__main__':
    main()
