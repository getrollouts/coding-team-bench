# fees.py - Fee computation

import csv
import os
from utils import round2, format_amount, parse_date, date_to_str, member_id_sort_key


def load_discounts(path):
    """Load discounts from CSV file."""
    discounts = {}
    if not path or not os.path.exists(path):
        return discounts
    with open(path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            member_id = row['member_id']
            year = int(row['year'])
            percent = int(row['percent'])
            key = (member_id, year)
            discounts[key] = percent
    return discounts


def get_fee_class_for_date(member, date_tuple, config, changes):
    """Determine fee class for a member on a given date (R-20).
    date_tuple: (year, month, day)
    Changes are considered only if the change date <= date_tuple.
    Uses the member's ORIGINAL status (before any changes).
    """
    member_id = member['member_id']
    status = member.get('_original_status', member['status'])

    # Check for status changes on or before the given date
    for change in changes:
        if change['member_id'] == member_id and change['field'] == 'status':
            change_date = parse_date(change['date'])
            if change_date is not None and change_date <= date_tuple:
                status = change['new_value']

    if status == 'honorary':
        return 'honorary'

    birth = parse_date(member['birth_date'])
    if birth:
        age = date_tuple[0] - birth[0]
        if (date_tuple[1], date_tuple[2]) < (birth[1], birth[2]):
            age -= 1
    else:
        age = 0

    if age < 18:
        return 'youth'

    if status == 'student':
        return 'student'

    if status == 'pensioner' or age >= 65:
        return 'pensioner'

    return 'adult'


def compute_fee_for_half(member, config, half_start, half_end, changes=None):
    """Compute fee for a half-year period.
    half_start, half_end: (year, month, day) tuples
    Returns (class_name, fee_amount) or ('', 0.0) if no fee owed
    """
    if changes is None:
        changes = []

    joined = parse_date(member.get('joined', ''))
    left = parse_date(member.get('left', ''))

    if joined is None:
        joined = (1900, 1, 1)  # Default: joined long ago

    overlap_start = max(joined, half_start)
    if left:
        overlap_end = min(left, half_end)
    else:
        overlap_end = half_end

    if overlap_end is None or overlap_start > overlap_end:
        return ('', 0.0)

    fee_class = get_fee_class_for_date(member, overlap_start, config, changes)
    if fee_class == 'honorary':
        return ('honorary', 0.0)

    annual_fee = config.get('fees', {}).get(fee_class, 120)
    half_fee = round2(annual_fee / 2)

    return (fee_class, half_fee)


def compute_fees(members, config, discounts, changes=None):
    """Compute fees for all members (R-20, R-21, R-22, R-23).
    Returns list of fee records.
    """
    year = config['year']
    today = config['today']
    today_tuple = parse_date(today)

    h1_start = (year, 1, 1)
    h1_end = (year, 6, 30)
    h2_start = (year, 7, 1)
    h2_end = (year, 12, 31)

    if changes is None:
        changes = []

    member_ids = sorted([m['member_id'] for m in members], key=member_id_sort_key)
    members_by_id = {m['member_id']: m for m in members}

    # Preserve original statuses
    for m in members:
        if 'status' in m:
            m['_original_status'] = m.get('_original_status', m['status'])

    # Step 1: Compute raw fees for each member
    raw_fees = {}
    for mid in member_ids:
        m = members_by_id[mid]

        class_h1, fee_h1 = compute_fee_for_half(m, config, h1_start, h1_end, changes)
        class_h2, fee_h2 = compute_fee_for_half(m, config, h2_start, h2_end, changes)

        # Skip only if there is truly no fee obligation (no overlap with year)
        if fee_h1 == 0.0 and fee_h2 == 0.0:
            joined = parse_date(m.get('joined', ''))
            left = parse_date(m.get('left', ''))
            if joined is None or joined > h2_end:
                continue
            if left is not None and left < h1_start:
                continue

        total_before = round2(fee_h1 + fee_h2)

        discount_pct = discounts.get((mid, year), 0)
        discount = round2(total_before * discount_pct / 100)

        fee_after_discount = round2(total_before - discount)

        raw_fees[mid] = {
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.0,
            'total': fee_after_discount,
            'fee_h1_str': format_amount(fee_h1),
            'fee_h2_str': format_amount(fee_h2),
            'discount_str': format_amount(discount),
        }

    # Step 2: Apply family cap (R-23)
    families = {}
    for mid in member_ids:
        m = members_by_id[mid]
        fid = m.get('family_id', '') or ''
        if fid and mid in raw_fees:
            if fid not in families:
                families[fid] = []
            families[fid].append(mid)

    family_cap = config['family_cap']
    for fid, mids in families.items():
        mids.sort(key=lambda mid: (
            members_by_id[mid].get('birth_date', ''),
            -member_id_sort_key(mid)
        ), reverse=True)

        total_family_fee = 0.0
        for mid in mids:
            rf = raw_fees.get(mid)
            if rf:
                total_family_fee += rf['total']

        if total_family_fee > family_cap:
            remaining_reduction = round2(total_family_fee - family_cap)
            for mid in mids:
                if remaining_reduction <= 0:
                    break
                rf = raw_fees.get(mid)
                if not rf:
                    continue
                max_reduction = rf['total']
                actual_reduction = min(remaining_reduction, max_reduction)
                rf['family_reduction'] = round2(rf['family_reduction'] + actual_reduction)
                rf['total'] = round2(rf['total'] - actual_reduction)
                remaining_reduction = round2(remaining_reduction - actual_reduction)

    # Build final fee records
    fee_records = []
    for mid in member_ids:
        rf = raw_fees.get(mid)
        if not rf:
            continue

        fee_records.append({
            'member_id': mid,
            'year': year,
            'class_h1': rf['class_h1'],
            'class_h2': rf['class_h2'],
            'fee_h1': rf['fee_h1_str'],
            'fee_h2': rf['fee_h2_str'],
            'discount': rf['discount_str'],
            'family_reduction': format_amount(rf['family_reduction']),
            'fee': format_amount(rf['total'])
        })

    fee_records.sort(key=lambda r: member_id_sort_key(r['member_id']))

    return fee_records


def write_fees_csv(fees, path):
    """Write fees.csv (F-10)."""
    with open(path, 'w', encoding='utf-8', newline='') as f:
        fieldnames = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                      'discount', 'family_reduction', 'fee']
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for fee in fees:
            writer.writerow(fee)
