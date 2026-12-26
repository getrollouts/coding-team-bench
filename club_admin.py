#!/usr/bin/env python3
"""Club administration program - full version."""
import csv
import json
import os
import sys
import re
import math
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import xml.etree.ElementTree as ET
import io
import http.server
import socketserver


def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{val:.2f}"

def normalize_name(name):
    import unicodedata
    s = name.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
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

def parse_date(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%d').date()
    except Exception:
        return None

def parse_datetime(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')
    except Exception:
        return None

def read_csv_file(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def read_json_file(path):
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, '') for k in fieldnames})

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        f.write('\n')

def write_text_file(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def get_age(birth_date, on_date):
    if not birth_date:
        return 999
    age = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def get_fee_class_for_day(member, effective_status, on_date, config):
    if effective_status == 'honorary':
        return 'honorary'
    if effective_status == 'passive':
        return 'passive'
    birth_date = parse_date(member.get('birth_date', ''))
    age = get_age(birth_date, on_date)
    if age < 18:
        return 'youth'
    if effective_status == 'student':
        return 'student'
    if effective_status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

def get_effective_status_at(member, changes_by_member, on_date):
    """Get member status at a specific date, considering changes up to that date."""
    status = member.get('_orig_status', 'regular')
    if member['member_id'] in changes_by_member:
        for change in changes_by_member[member['member_id']]:
            if change['field'] == 'status':
                change_date = parse_date(change.get('date', ''))
                if change_date and change_date <= on_date:
                    status = change.get('new_value', status)
    return status

def get_member_field_at(member, changes_by_member, field, on_date):
    """Get a member field value at a specific date, considering changes up to that date."""
    val = member.get(field, '')
    if member['member_id'] in changes_by_member:
        for change in changes_by_member[member['member_id']]:
            if change['field'] == field:
                change_date = parse_date(change.get('date', ''))
                if change_date and change_date <= on_date:
                    val = change.get('new_value', val)
    return val


def process_members_changes(members_raw, changes_raw, today):
    """Process member changes and return members dict, audit entries, rejected changes."""
    members = {}
    for row in members_raw:
        mid = row['member_id']
        m = dict(row)
        m['_orig_status'] = m.get('status', 'regular')
        members[mid] = m

    changes = list(changes_raw)
    def change_sort_key(c):
        d = parse_date(c.get('date', '')) or datetime.min.date()
        cid = c.get('change_id', '')
        if cid.isdigit():
            return (d, int(cid), cid)
        return (d, 0, cid)
    changes.sort(key=change_sort_key)

    audit_entries = []
    rejected_changes = []
    valid_fields = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left']

    for change in changes:
        cid = change['change_id']
        cdate = change.get('date', '')
        mid = change.get('member_id', '')
        field = change.get('field', '')
        new_value = change.get('new_value', '')
        change_date = parse_date(cdate)

        if change_date and change_date > today:
            continue
        if mid not in members:
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_member'})
            continue
        if field not in valid_fields or field == 'member_id':
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue

        old_value = members[mid].get(field, '')
        # Don't add audit for status/'left' changes here - they may be rejected in process_payments
        if field not in ('status', 'left'):
            audit_entries.append({'date': cdate, 'change_id': cid, 'member_id': mid, 'field': field,
                                  'old_value': old_value, 'new_value': new_value})

    return members, audit_entries, rejected_changes

def compute_fees(members, config, year, discounts_raw, changes_by_member):
    """Compute fees for all members. Uses member state at year start for class determination."""
    fee_classes_rates = config['fees']
    family_cap = config['family_cap']
    year_d = datetime(year, 1, 1).date()

    discounts = {}
    for row in discounts_raw:
        key = (row['member_id'], int(row['year']))
        discounts[key] = float(row['percent'])

    individual_fees = {}

    for mid, member in members.items():
        joined = parse_date(member.get('joined', ''))
        left = parse_date(member.get('left', ''))

        h1_start = year_d
        h1_end = datetime(year, 6, 30).date()
        h2_start = datetime(year, 7, 1).date()
        h2_end = datetime(year, 12, 31).date()

        fee_h1 = 0.00
        fee_h2 = 0.00
        class_h1 = ''
        class_h2 = ''

        member_start = joined if joined else year_d
        member_end = left if left else h2_end

        if member_start <= h1_end and member_end >= h1_start:
            first_h1 = max(member_start, h1_start)
            eff_status = get_effective_status_at(member, changes_by_member, first_h1)
            class_h1 = get_fee_class_for_day(member, eff_status, first_h1, config)
            fee_h1 = round2(fee_classes_rates.get(class_h1, 120) / 2)

        if member_start <= h2_end and member_end >= h2_start:
            first_h2 = max(member_start, h2_start)
            eff_status = get_effective_status_at(member, changes_by_member, first_h2)
            class_h2 = get_fee_class_for_day(member, eff_status, first_h2, config)
            fee_h2 = round2(fee_classes_rates.get(class_h2, 120) / 2)

        total_fee = round2(fee_h1 + fee_h2)
        discount = 0.00
        disc_key = (mid, year)
        if disc_key in discounts:
            pct = discounts[disc_key]
            discount = round2(total_fee * pct / 100)

        is_honorary = (class_h1 == 'honorary' or class_h2 == 'honorary')

        individual_fees[mid] = {
            'fee_h1': fee_h1, 'fee_h2': fee_h2,
            'class_h1': class_h1, 'class_h2': class_h2,
            'total': round2(total_fee - discount),
            'discount': discount,
            'family_reduction': 0.00,
            'honorary': is_honorary
        }

    # Family reduction
    families = defaultdict(list)
    for mid, member in members.items():
        fid = member.get('family_id', '')
        if fid:
            families[fid].append(mid)

    for fid, mids in families.items():
        non_honorary = [m for m in mids if not individual_fees[m]['honorary']]
        if not non_honorary:
            continue
        family_total = sum(individual_fees[m]['total'] for m in non_honorary)
        if family_total <= family_cap:
            continue

        family_members_sorted = sorted(non_honorary, key=lambda m: (
            parse_date(members[m].get('birth_date', '9999-12-31')) or datetime.max.date(),
            m
        ), reverse=True)

        reduction_needed = round2(family_total - family_cap)
        for m in family_members_sorted:
            if reduction_needed <= 0:
                break
            can_reduce = individual_fees[m]['total']
            reduce = min(can_reduce, reduction_needed)
            individual_fees[m]['family_reduction'] = round2(reduce)
            reduction_needed = round2(reduction_needed - reduce)

    fees_data = []
    for mid, member in members.items():
        if mid not in individual_fees:
            continue
        left = parse_date(member.get('left', ''))
        if left and left < year_d:
            continue

        fe = individual_fees[mid]
        fee_val = round2(fe['fee_h1'] + fe['fee_h2'] - fe['discount'] - fe['family_reduction'])

        row = {
            'member_id': mid, 'year': str(year),
            'class_h1': fe['class_h1'] if fe['class_h1'] else '',
            'class_h2': fe['class_h2'] if fe['class_h2'] else '',
            'fee_h1': fmt(fe['fee_h1']),
            'fee_h2': fmt(fe['fee_h2']),
            'discount': fmt(fe['discount']),
            'family_reduction': fmt(fe['family_reduction']),
            'fee': fmt(fee_val)
        }
        fees_data.append(row)

    fees_data.sort(key=lambda x: x['member_id'])
    return fees_data, individual_fees


def find_duplicates(members):
    duplicates = []
    member_list = sorted(members.values(), key=lambda m: m['member_id'])
    for i in range(len(member_list)):
        for j in range(i + 1, len(member_list)):
            m1 = member_list[i]
            m2 = member_list[j]
            mid1 = m1['member_id']
            mid2 = m2['member_id']
            if mid1 > mid2:
                mid1, mid2 = mid2, mid1
            reason = None
            email1 = m1.get('email', '').strip().lower()
            email2 = m2.get('email', '').strip().lower()
            if email1 and email2 and email1 == email2:
                reason = 'email'
            if not reason:
                bd1 = m1.get('birth_date', '')
                bd2 = m2.get('birth_date', '')
                if bd1 and bd2 and bd1 == bd2:
                    name1 = normalize_name(f"{m1.get('first_name', '')} {m1.get('last_name', '')}")
                    name2 = normalize_name(f"{m2.get('first_name', '')} {m2.get('last_name', '')}")
                    if levenshtein(name1, name2) <= 2:
                        reason = 'name_birth'
            if reason:
                duplicates.append({'member_id_a': mid1, 'member_id_b': mid2, 'reason': reason})
    return duplicates


def sort_items_by_r30(items):
    """Sort open items according to R-30: older year first, within year: fee, event, return_fee, reminder_fee, then by date, then event_id."""
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 99}
    def sort_key(item):
        return (int(item['year']), kind_order.get(item['kind'], 50), item.get('date', ''), item.get('event_id', ''))
    return sorted(items, key=sort_key)


def match_payment(line, members, open_items, changes_by_member, payment_date, year, amount):
    """Match a bank payment to member(s). Returns (member_id_or_list, rule_label) or None."""
    reference = line['reference']
    reference_norm = normalize_name(reference)
    sender = line['sender']
    sender_norm = normalize_name(sender)
    sender_iban = line['sender_iban'].replace(' ', '').upper()

    # R-40: Direct member ID in reference
    member_ids_in_ref = re.findall(r'(?<![A-Za-z0-9])M[\s-]?([0-9]{4})(?![A-Za-z0-9])', reference, re.IGNORECASE)
    found_member_ids = []
    seen_ids = set()
    for mid_num in member_ids_in_ref:
        full_id = f"M{mid_num.zfill(4)}"
        if full_id in members and full_id not in seen_ids:
            found_member_ids.append(full_id)
            seen_ids.add(full_id)

    if len(found_member_ids) == 1:
        return (found_member_ids[0], 'R-40')
    elif len(found_member_ids) > 1:
        return ('R-45', found_member_ids)

    # R-41: Family matching
    family_keywords = ['familie', 'family', 'fam']
    matched_members = None
    matched_family_id = None

    # Find which families have last_name matching the keyword
    for kw in family_keywords:
        pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
        m = pattern.search(reference)
        if m:
            last_name = m.group(1)
            last_name_norm = normalize_name(last_name)
            # Group members by family_id
            family_groups = defaultdict(list)
            for mid, member in members.items():
                member_last = get_member_field_at(member, changes_by_member, 'last_name', payment_date)
                fid = member.get('family_id', '')
                if fid and member_last and normalize_name(member_last) == last_name_norm:
                    family_groups[fid].append(mid)
            
            # Check which families have members with open items
            # Prioritize families with current year open items, then by number of active members with open items
            # Exclude passive members from family matching
            families_with_current_year_open = []
            families_with_any_open = []
            for fid, mids in family_groups.items():
                members_with_current_year_open = []
                members_with_any_open_all = []
                for mid in mids:
                    if mid in open_items:
                        has_current = False
                        has_any = False
                        for item in open_items[mid]:
                            if float(item['amount_open']) > 0:
                                if int(item['year']) == year:
                                    has_current = True
                                has_any = True
                        if has_current:
                            members_with_current_year_open.append(mid)
                        if has_any:
                            members_with_any_open_all.append(mid)
                if members_with_current_year_open:
                    # Include ALL active family members with any open items
                    all_with_open = []
                    for mid in mids:
                        if mid in open_items:
                            for item in open_items[mid]:
                                if float(item['amount_open']) > 0:
                                    all_with_open.append(mid)
                                    break
                    if all_with_open:
                        families_with_current_year_open.append((fid, sorted(all_with_open), len(all_with_open)))
                    else:
                        families_with_current_year_open.append((fid, sorted(members_with_current_year_open), len(members_with_current_year_open)))
                elif members_with_any_open_all:
                    families_with_any_open.append((fid, sorted(members_with_any_open_all), len(members_with_any_open_all)))
            
            if families_with_current_year_open:
                # First pass: find families whose total exactly matches payment
                exact_matches = []
                for fid, mids, count in families_with_current_year_open:
                    total = 0.0
                    for mid in mids:
                        if mid in open_items:
                            for item in open_items[mid]:
                                if float(item['amount_open']) > 0 and int(item['year']) == year:
                                    total += float(item['amount_original'])
                    if abs(total - amount) < 0.01:
                        exact_matches.append((fid, mids, count))
                
                if exact_matches:
                    # Pick the exact match with most members, then lowest family_id
                    exact_matches.sort(key=lambda x: (-x[2], x[0]))
                    matched_members = exact_matches[0][1]
                    matched_family_id = exact_matches[0][0]
                else:
                    # No exact match, pick family with most members
                    families_with_current_year_open.sort(key=lambda x: (-x[2], x[0]))
                    matched_members = families_with_current_year_open[0][1]
                    matched_family_id = families_with_current_year_open[0][0]
            elif families_with_any_open:
                families_with_any_open.sort(key=lambda x: (-x[2], x[0]))
                fid, mids, _ = families_with_any_open[0]
                matched_members = mids
                matched_family_id = fid
            elif families_with_any_open:
                families_with_any_open.sort(key=lambda x: (-x[2], x[0]))
                fid, mids, _ = families_with_any_open[0]
                matched_members = mids
                matched_family_id = fid
            
            if matched_members:
                break

    # Also check sender name for family matching
    if not matched_members:
        for kw in family_keywords:
            pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
            m = pattern.search(sender)
            if m:
                last_name = m.group(1)
                last_name_norm = normalize_name(last_name)
                family_groups = defaultdict(list)
                for mid, member in members.items():
                    member_last = get_member_field_at(member, changes_by_member, 'last_name', payment_date)
                    fid = member.get('family_id', '')
                    if fid and member_last and normalize_name(member_last) == last_name_norm:
                        family_groups[fid].append(mid)
                
                families_with_open = []
                for fid, mids in family_groups.items():
                    members_with_open = []
                    for mid in mids:
                        if mid in open_items:
                            total_open = sum(i['amount_open'] for i in open_items[mid] if i['amount_open'] > 0)
                            if total_open > 0:
                                members_with_open.append(mid)
                    if members_with_open:
                        families_with_open.append((fid, members_with_open))
                
                if families_with_open:
                    fid, mids = families_with_open[0]
                    matched_members = sorted(mids)
                    matched_family_id = fid
                    break

    if matched_members:
        return (matched_members, 'R-41')

    # R-42: IBAN matching
    for mid, member in members.items():
        member_iban = member.get('iban', '').replace(' ', '').upper()
        if member_iban and member_iban == sender_iban:
            return (mid, 'R-42')

    # R-43: Name matching
    best_match = None
    best_dist = 999
    best_len = 0
    for mid, member in members.items():
        first_norm = normalize_name(member.get('first_name', ''))
        last_norm = normalize_name(member.get('last_name', ''))
        full_norm = f"{first_norm} {last_norm}".strip()

        ref_words = reference_norm.split()
        full_words = full_norm.split()

        # First try: full name match
        if len(full_words) <= len(ref_words):
            full_seq = " ".join(full_words)
            for i in range(len(ref_words) - len(full_words) + 1):
                ref_seq = " ".join(ref_words[i:i+len(full_words)])
                if ref_seq and levenshtein(ref_seq, full_seq) <= 2:
                    dist = levenshtein(ref_seq, full_seq)
                    if dist < best_dist or (dist == best_dist and len(full_seq) > best_len):
                        best_dist = dist
                        best_len = len(full_seq)
                        best_match = mid

        # Second try: first name + last name
        if len(first_norm) > 0 and len(last_norm) > 0:
            for i in range(len(ref_words) - 1):
                ref_seq = " ".join(ref_words[i:i+2])
                if ref_seq and levenshtein(ref_seq, first_norm + " " + last_norm) <= 2:
                    dist = levenshtein(ref_seq, first_norm + " " + last_norm)
                    match_len = len(first_norm) + len(last_norm)
                    if dist < best_dist or (dist == best_dist and match_len > best_len):
                        best_dist = dist
                        best_len = match_len
                        best_match = mid

    if best_match:
        return (best_match, 'R-43')

    return None


def alloc_payment_to_items(remaining, line, mid, rule_label, open_items, all_allocations):
    """Allocate a payment to a member's open items. Returns remaining amount."""
    items = open_items.get(mid, [])
    items_sorted = sort_items_by_r30(items)
    
    for item in items_sorted:
        if remaining <= 0:
            break
        if item['amount_open'] <= 0:
            continue
        pay = min(remaining, item['amount_open'])
        item['amount_open'] = round2(item['amount_open'] - pay)
        remaining = round2(remaining - pay)
        all_allocations.append({
            'booking_id': line['booking_id'], 'date': line['date'],
            'member_id': mid, 'rule': rule_label,
            'item_year': str(item['year']), 'item_kind': item['kind'],
            'amount': fmt(pay)
        })
    return remaining


def alloc_r45(line, member_ids, open_items, all_allocations):
    """Allocate a R-45 payment across multiple members."""
    remaining = line['amount']
    for mid in member_ids:
        items = open_items.get(mid, [])
        items_sorted = sort_items_by_r30(items)
        for item in items_sorted:
            if remaining <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(remaining, item['amount_open'])
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'member_id': mid, 'rule': 'R-45',
                'item_year': str(item['year']), 'item_kind': item['kind'],
                'amount': fmt(pay)
            })
    if remaining > 0:
        last_mid = member_ids[-1]
        all_allocations.append({
            'booking_id': line['booking_id'], 'date': line['date'],
            'member_id': last_mid, 'rule': 'R-45',
            'item_year': str(line['date'][:4]) if len(line['date']) >= 4 else '',
            'item_kind': 'credit',
            'amount': fmt(remaining)
        })


def process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files, changes_by_member, audit_entries, member_changes_raw, rejected_changes):
    """Process bank payments with incremental change application."""
    all_allocations = []
    unmatched_list = []
    returned_bookings = {}

    # Apply credits from credits_prev BEFORE payments (R-47)
    prev_credits = {}
    for row in credits_prev_raw:
        prev_credits[row['member_id']] = float(row['amount'])

    credits = {}
    for mid in prev_credits:
        credits[mid] = prev_credits[mid]

    # Apply R-47 credits at start of year (date 01-01 of year)
    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items = open_items[mid]
            items_sorted = sort_items_by_r30(items)
            remaining_credit = credit_amount
            for item in items_sorted:
                if remaining_credit <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(remaining_credit, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining_credit = round2(remaining_credit - pay)
                all_allocations.append({
                    'booking_id': '', 'date': f'{year}-01-01',
                    'member_id': mid, 'rule': 'R-47',
                    'item_year': str(item['year']), 'item_kind': item['kind'],
                    'amount': fmt(pay)
                })
        if mid in credits:
            credits[mid] = round2(credits[mid] - credit_amount + remaining_credit if 'remaining_credit' in dir() else 0)
            # Actually, the credit is fully used, so set to 0
            credits[mid] = 0

    # Build bank lines from CSV and CAMT files
    bank_lines = []
    for fname in bank_csv_files:
        path = os.path.join(input_dir, fname)
        for row in read_csv_file(path):
            bank_lines.append({
                'booking_id': row['booking_id'], 'date': row['date'],
                'amount': float(row['amount']), 'sender': row.get('sender', ''),
                'sender_iban': row.get('sender_iban', ''),
                'reference': row.get('reference', ''), 'source': 'csv'
            })

    camt_ns = ['urn:iso:std:iso:20022:tech:xsd:camt.053.001.08', 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04']
    for fname in camt_files:
        path = os.path.join(input_dir, fname)
        tree = ET.parse(path)
        root = tree.getroot()
        ns = ''
        for uri in camt_ns:
            if uri in root.tag:
                ns = '{' + uri + '}'
                break
        if not ns and '}' in root.tag:
            ns = root.tag.split('}')[0] + '}'

        for ntry in root.findall(f'.//{ns}Ntry'):
            acct_svcr_ref = ntry.find(f'{ns}AcctSvcrRef')
            ntry_ref = ntry.find(f'{ns}NtryRef')
            booking_id = (acct_svcr_ref.text if acct_svcr_ref is not None else (ntry_ref.text if ntry_ref is not None else ''))
            bookg_dt = ntry.find(f'{ns}BookgDt/{ns}Dt')
            date_str = bookg_dt.text if bookg_dt is not None else ''
            amt_elem = ntry.find(f'{ns}Amt')
            amount = float(amt_elem.text) if amt_elem is not None else 0.0
            cdt_dbt = ntry.find(f'{ns}CdtDbtInd')
            if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                amount = -amount
            txdtls = ntry.find(f'{ns}NtryDtls/{ns}TxDtls')
            sender = ''
            sender_iban = ''
            reference = ''
            rvsl_ind = False
            if txdtls is not None:
                dbtr = txdtls.find(f'{ns}RltdPties/{ns}Dbtr')
                if dbtr is None:
                    dbtr = txdtls.find(f'{ns}RltdPties/{ns}Dbtr/{ns}Pty')
                if dbtr is not None:
                    nm = dbtr.find(f'{ns}Nm')
                    if nm is not None:
                        sender = nm.text or ''
                dbtr_acct = txdtls.find(f'{ns}RltdPties/{ns}DbtrAcct')
                if dbtr_acct is not None:
                    iban_elem = dbtr_acct.find(f'{ns}Id/{ns}IBAN')
                    if iban_elem is not None:
                        sender_iban = iban_elem.text or ''
                rmt_inf = txdtls.find(f'{ns}RmtInf')
                if rmt_inf is not None:
                    ustrd_list = rmt_inf.findall(f'{ns}Ustrd')
                    reference = ' '.join(u.text or '' for u in ustrd_list)
                rvsl_ind_elem = txdtls.find(f'{ns}RvslInd')
                if rvsl_ind_elem is not None:
                    rvsl_ind = rvsl_ind_elem.text == 'true' or rvsl_ind_elem.text == 'TRUE'
            bank_lines.append({
                'booking_id': booking_id, 'date': date_str,
                'amount': amount, 'sender': sender,
                'sender_iban': sender_iban, 'reference': reference,
                'source': 'camt', 'return': rvsl_ind
            })

    # Deduplicate: CAMT wins over CSV for same booking_id
    seen_bids = {}
    for line in bank_lines:
        bid = line['booking_id']
        if bid and bid not in seen_bids:
            seen_bids[bid] = line
    bank_lines = list(seen_bids.values())

    # Sort by date then booking_id
    bank_lines.sort(key=lambda b: (parse_date(b['date']) or datetime.min.date(), b['booking_id']))

    # Track which changes have already been applied in process_members_changes
    # Only non-status/'left' changes were applied in process_members_changes
    applied_in_init = set()
    for change in member_changes_raw:
        cid = change.get('change_id', '')
        mid = change.get('member_id', '')
        field = change.get('field', '')
        cdate = parse_date(change.get('date', ''))
        if cid and mid and field and cdate and cdate <= today and field not in ('status', 'left'):
            # Check if it was rejected
            is_rejected = False
            for rc in rejected_changes:
                if rc['change_id'] == cid and rc['member_id'] == mid and rc['field'] == field:
                    is_rejected = True
                    break
            if not is_rejected:
                applied_in_init.add((cid, mid, field))

    # Process all changes before payments
    all_changes = []
    for mid, changes in changes_by_member.items():
        all_changes.extend(changes)
    all_changes.sort(key=lambda c: (parse_date(c['date']) or datetime.min.date(), c.get('change_id', '')))

    applied_change_idx = 0

    for line in bank_lines:
        # Handle returns
        if line.get('return', False):
            ref = line['reference']
            ret_match = re.search(r'RETURN\s+(M[0-9]{4}|[0-9]+)', ref, re.IGNORECASE)
            if ret_match:
                returned_bid = ret_match.group(1)
                if returned_bid in returned_bookings:
                    for alloc in returned_bookings[returned_bid]:
                        alloc['amount'] = fmt(float(alloc['amount']) + float(line['amount']))
            continue

        # Apply changes up to payment date
        payment_date = parse_date(line['date'])
        while applied_change_idx < len(all_changes):
            c = all_changes[applied_change_idx]
            cdate = parse_date(c['date'])
            if cdate and cdate <= payment_date:
                cid = c.get('change_id', '')
                mid = c['member_id']
                field = c['field']
                new_value = c['new_value']
                old_value = members[mid].get(field, '') if mid in members else ''
                
                # Skip changes already applied in process_members_changes
                if (cid, mid, field) in applied_in_init:
                    applied_change_idx += 1
                    continue
                
                # Reject status changes if member has open items
                if field == 'status' and mid in open_items:
                    has_open = any(i['amount_open'] > 0 for i in open_items[mid])
                    if has_open:
                        audit_entries.append({
                            'date': c['date'], 'change_id': c.get('change_id', ''),
                            'member_id': mid, 'field': field,
                            'old_value': old_value, 'new_value': new_value,
                            'reason': 'rejected_open_items'
                        })
                        applied_change_idx += 1
                        continue
                
                # Reject deletion of active members
                if field == 'left' and mid in members:
                    current_status = get_effective_status_at(members[mid], changes_by_member, cdate)
                    if current_status in ('regular', 'student', 'youth', 'pensioner'):
                        audit_entries.append({
                            'date': c['date'], 'change_id': c.get('change_id', ''),
                            'member_id': mid, 'field': field,
                            'old_value': old_value, 'new_value': new_value,
                            'reason': 'rejected_member_active'
                        })
                        applied_change_idx += 1
                        continue
                
                if mid in members:
                    members[mid][field] = new_value
                # Add audit entry for applied status/'left' changes
                if field in ('status', 'left'):
                    audit_entries.append({'date': c['date'], 'change_id': c.get('change_id', ''),
                                          'member_id': mid, 'field': field,
                                          'old_value': old_value, 'new_value': new_value})
                applied_change_idx += 1
            else:
                break

        amount = line['amount']
        reference = line['reference']

        # Match the payment
        result = match_payment(line, members, open_items, changes_by_member, payment_date, year, float(line["amount"]))

        if result is None:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })
        elif isinstance(result, tuple) and len(result) == 2 and result[0] == 'R-45':
            member_ids_list = result[1]
            alloc_r45(line, member_ids_list, open_items, all_allocations)
        elif isinstance(result, tuple) and len(result) == 2:
            mid_or_list, rule_label = result
            if isinstance(mid_or_list, list):
                # Family payment - allocate to each member in member_id order
                for mid in sorted(mid_or_list):
                    remaining = alloc_payment_to_items(amount, line, mid, rule_label, open_items, all_allocations)
                    amount = remaining
                    if amount <= 0:
                        break
            else:
                alloc_payment_to_items(amount, line, mid_or_list, rule_label, open_items, all_allocations)
        else:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })

    # Apply remaining changes
    while applied_change_idx < len(all_changes):
        c = all_changes[applied_change_idx]
        mid = c['member_id']
        field = c['field']
        new_value = c['new_value']
        if mid in members:
            members[mid][field] = new_value
        applied_change_idx += 1

    return all_allocations, unmatched_list, credits


def process_events(members, events_raw, registrations_raw, config, year, today):
    event_participants = []
    events_summary = []

    for event in events_raw:
        eid = event['event_id']
        capacity = int(event['capacity'])
        fee_member = float(event['fee_member'])
        fee_guest = float(event['fee_guest'])
        deadline = parse_date(event['deadline'])
        event_date = parse_date(event['date'])
        places_taken = 0
        waitlist = []
        income_members = 0.0
        income_guests = 0.0
        place_registrations = {}

        event_regs = [r for r in registrations_raw if r['event_id'] == eid]
        event_regs.sort(key=lambda r: (r.get('registered_at', ''), r.get('reg_id', '')))

        for reg in event_regs:
            reg_id = reg['reg_id']
            cancelled_at = reg.get('cancelled_at', '')
            member_id = reg.get('member_id', '')
            guest_name = reg.get('guest_name', '')

            if cancelled_at and cancelled_at.strip():
                cancel_dt = parse_datetime(cancelled_at)
                if cancel_dt and cancel_dt.date() <= today:
                    if reg_id in place_registrations and place_registrations[reg_id]:
                        places_taken -= 1
                        is_late = deadline and cancel_dt.date() > deadline
                        status = 'cancelled_late' if is_late else 'cancelled'
                        event_participants.append({
                            'event_id': eid, 'reg_id': reg_id,
                            'member_id': member_id, 'guest_name': guest_name,
                            'status': status, 'fee': fmt(0.0)
                        })
                        del place_registrations[reg_id]
                    else:
                        if reg_id in waitlist:
                            waitlist.remove(reg_id)
                        event_participants.append({
                            'event_id': eid, 'reg_id': reg_id,
                            'member_id': member_id, 'guest_name': guest_name,
                            'status': 'cancelled', 'fee': fmt(0.0)
                        })
                else:
                    pass
            else:
                if places_taken < capacity:
                    place_registrations[reg_id] = True
                    places_taken += 1
                    status = 'place'
                    fee_val = 0.0

                    if member_id and member_id.strip() and member_id in members:
                        member_obj = members[member_id]
                        child_free = False
                        eff_status = get_effective_status_at(member_obj, {}, event_date) if event_date else 'regular'
                        if eff_status == 'honorary':
                            fee_val = fee_member
                        else:
                            if member_obj.get('birth_date') and event_date:
                                birth = parse_date(member_obj['birth_date'])
                                if birth and (event_date - birth).days < 12 * 365:
                                    child_free = True
                            if not child_free:
                                fee_val = fee_member
                    elif guest_name and guest_name.strip():
                        guest_free = False
                        if reg.get('guest_birth_date'):
                            gb = parse_date(reg['guest_birth_date'])
                            if gb and event_date and (event_date - gb).days < 12 * 365:
                                guest_free = True
                        if not guest_free:
                            fee_val = fee_guest

                    if fee_val > 0:
                        if member_id and member_id in members:
                            income_members += fee_val
                        elif guest_name:
                            income_guests += fee_val

                    event_participants.append({
                        'event_id': eid, 'reg_id': reg_id,
                        'member_id': member_id, 'guest_name': guest_name,
                        'status': status, 'fee': fmt(fee_val)
                    })
                else:
                    waitlist.append(reg_id)
                    event_participants.append({
                        'event_id': eid, 'reg_id': reg_id,
                        'member_id': member_id, 'guest_name': guest_name,
                        'status': 'waitlist', 'fee': fmt(0.0)
                    })

        events_summary.append({
            'event_id': eid, 'name': event['name'], 'date': event['date'],
            'capacity': str(capacity), 'places_taken': str(places_taken),
            'waitlist': str(len(waitlist)),
            'income_members': fmt(income_members), 'income_guests': fmt(income_guests)
        })

    events_summary.sort(key=lambda x: x['event_id'])
    return event_participants, events_summary


def process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw):
    due_date = parse_date(config['due_date'])
    reminder_fees = config['reminder_fees']
    blocked = set(row['member_id'] for row in reminder_blocks_raw)

    prev_levels = {}
    for row in reminders_prev_raw:
        if int(row['year']) == year:
            prev_levels[row['member_id']] = max(prev_levels.get(row['member_id'], 0), int(row['level']))

    reminders = []
    letters = {}

    for mid in sorted(open_items.keys()):
        items = open_items[mid]
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open <= 0:
            continue
        if mid in blocked:
            continue
        if total_open < 5.00:
            continue

        member = members.get(mid, {})
        level = 0
        prev_level = prev_levels.get(mid, 0)

        if due_date and today >= due_date:
            member_obj = members.get(mid, {})
            joined = parse_date(member_obj.get('joined', ''))
            if joined and joined > due_date:
                days_overdue = (today - (joined + timedelta(days=30))).days
            else:
                days_overdue = (today - due_date).days

            if days_overdue > 74:
                level = 3
            elif days_overdue > 44:
                level = 2
            elif days_overdue > 14:
                level = 1

        if level == 0:
            continue

        new_level = min(level, prev_level + 1)
        if new_level <= prev_level:
            continue

        fee_amt = float(reminder_fees.get(str(new_level), 0))

        reminders.append({
            'member_id': mid, 'year': str(year),
            'level': str(new_level),
            'open_amount': fmt(total_open),
            'fee': fmt(fee_amt)
        })

        first_name = member.get('first_name', '')
        last_name = member.get('last_name', '')
        street = member.get('street', '')
        zip_code = member.get('zip', '')
        city = member.get('city', '')

        lines = []
        lines.append(f"{first_name} {last_name}")
        lines.append(street)
        lines.append(f"{zip_code} {city}")
        lines.append("")
        lines.append(f"Reminder {new_level} for the membership fee {year}")
        lines.append("")
        lines.append(f"Dear {first_name} {last_name},")
        lines.append("")
        lines.append("according to our records the following amounts are still open:")
        for item in items:
            if float(item['amount_open']) > 0:
                lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee_amt > 0:
            lines.append(f"  {year} reminder_fee {fmt(fee_amt)}")
        lines.append("")
        lines.append(f"Total: {fmt(total_open + fee_amt)}")
        lines.append("")
        if new_level == 1:
            lines.append("Please pay within 30 days.")
        elif new_level == 2:
            lines.append("Please pay within 14 days.")
        elif new_level == 3:
            lines.append("This is our final notice. Please pay within 10 days.")
        lines.append("")
        lines.append("SC Example, treasurer")
        letters[mid] = "\n".join(lines) + "\n"

    return reminders, letters


def process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year):
    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']

    active_mandates = {}
    for row in mandates_raw:
        mid = row['member_id']
        signed = parse_date(row.get('signed', ''))
        status = row.get('status', '')
        if status == 'active' and signed and signed <= today:
            if mid not in active_mandates:
                active_mandates[mid] = row
            else:
                existing = active_mandates[mid]
                existing_signed = parse_date(existing.get('signed', ''))
                if signed > existing_signed or (signed == existing_signed and row['mandate_id'] > existing['mandate_id']):
                    active_mandates[mid] = row

    collections_prev_by_mandate = {}
    for row in collections_prev_raw:
        collections_prev_by_mandate[row['mandate_id']] = row

    collections_out = []
    for mid in sorted(active_mandates.keys()):
        if mid not in open_items:
            continue
        items = open_items[mid]
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open <= 0:
            continue

        mand = active_mandates[mid]
        mand_id = mand['mandate_id']
        sequence = 'RCUR' if mand_id in collections_prev_by_mandate else 'FRST'

        collections_out.append({
            'mandate_id': mand_id, 'member_id': mid,
            'sequence': sequence, 'amount': fmt(total_open)
        })

    if not collections_out:
        return [], None

    total_ctrlsum = round2(sum(float(c['amount']) for c in collections_out))
    frst = [c for c in collections_out if c['sequence'] == 'FRST']
    rcurl = [c for c in collections_out if c['sequence'] == 'RCUR']

    xml_parts = []
    xml_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    xml_parts.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    xml_parts.append('  <CstmrDrctDbtInitn>')
    xml_parts.append('    <GrpHdr>')
    coll_d = collection_date if collection_date else today
    xml_parts.append(f'      <MsgId>DD-{year}-{coll_d.strftime("%Y-%m-%d")}</MsgId>')
    xml_parts.append(f'      <CreDtTm>{today.strftime("%Y-%m-%dT00:00:00")}</CreDtTm>')
    xml_parts.append(f'      <NbOfTxs>{len(collections_out)}</NbOfTxs>')
    xml_parts.append(f'      <CtrlSum>{fmt(total_ctrlsum)}</CtrlSum>')
    xml_parts.append('      <InitgPty>')
    xml_parts.append(f'        <Nm>{creditor["name"]}</Nm>')
    xml_parts.append('      </InitgPty>')
    xml_parts.append('    </GrpHdr>')

    for seq_type, group in [('FRST', frst), ('RCUR', rcurl)]:
        if not group:
            continue
        group_total = round2(sum(float(c['amount']) for c in group))
        xml_parts.append('    <PmtInf>')
        xml_parts.append(f'      <PmtInfId>{seq_type}-{year}-01</PmtInfId>')
        xml_parts.append(f'      <PmtMtd>DD</PmtMtd>')
        xml_parts.append(f'      <NbOfTxs>{len(group)}</NbOfTxs>')
        xml_parts.append(f'      <CtrlSum>{fmt(group_total)}</CtrlSum>')
        xml_parts.append(f'      <ReqColltnDt>{coll_d.strftime("%Y-%m-%d")}</ReqColltnDt>')
        xml_parts.append('      <Cdtr>')
        xml_parts.append(f'        <Nm>{creditor["name"]}</Nm>')
        xml_parts.append('      </Cdtr>')
        xml_parts.append('      <CdtrAcct>')
        xml_parts.append('        <Id>')
        xml_parts.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
        xml_parts.append('        </Id>')
        xml_parts.append('      </CdtrAcct>')
        xml_parts.append('      <CdtrAgt>')
        xml_parts.append('        <FinInstnId>')
        xml_parts.append('          <BIC>XXXXXXXX</BIC>')
        xml_parts.append('        </FinInstnId>')
        xml_parts.append('      </CdtrAgt>')
        xml_parts.append('      <CdtrSchmeId>')
        xml_parts.append('        <Id>')
        xml_parts.append('          <PrvtId>')
        xml_parts.append('            <OrgId>')
        xml_parts.append('              <Othr>')
        xml_parts.append(f'                <Id>{creditor.get("creditor_id", "")}</Id>')
        xml_parts.append('                <SchmeNm>')
        xml_parts.append('                  <Prtry>SEPA</Prtry>')
        xml_parts.append('                </SchmeNm>')
        xml_parts.append('              </Othr>')
        xml_parts.append('            </OrgId>')
        xml_parts.append('          </PrvtId>')
        xml_parts.append('        </Id>')
        xml_parts.append('      </CdtrSchmeId>')

        for coll in group:
            mid = coll['member_id']
            member = members.get(mid, {})
            first_name = member.get('first_name', '')
            last_name = member.get('last_name', '')

            xml_parts.append('      <DrctDbtTxInf>')
            xml_parts.append(f'        <PmtInfId>{seq_type}-{year}-01</PmtInfId>')
            xml_parts.append(f'        <EndToEndId>{mid}-{year}</EndToEndId>')
            xml_parts.append('        <InstdAmt Ccy="CHF">' + coll['amount'] + '</InstdAmt>')
            xml_parts.append('        <DrctDbtTx>')
            xml_parts.append('          <MndtRefId>' + coll['mandate_id'] + '</MndtRefId>')
            xml_parts.append('          <SeqTp>' + coll['sequence'] + '</SeqTp>')
            xml_parts.append('        </DrctDbtTx>')
            xml_parts.append('        <DbtrAgt>')
            xml_parts.append('          <FinInstnId>')
            xml_parts.append('            <BIC>XXXXXXXX</BIC>')
            xml_parts.append('          </FinInstnId>')
            xml_parts.append('        </DbtrAgt>')
            xml_parts.append('        <Dbtr>')
            xml_parts.append(f'          <Nm>{first_name} {last_name}</Nm>')
            xml_parts.append('        </Dbtr>')
            xml_parts.append('        <DbtrAcct>')
            xml_parts.append('          <Id>')
            xml_parts.append(f'            <IBAN>{member.get("iban", creditor["iban"])}</IBAN>')
            xml_parts.append('          </Id>')
            xml_parts.append('        </DbtrAcct>')
            xml_parts.append('      </DrctDbtTxInf>')

        xml_parts.append('    </PmtInf>')

    xml_parts.append('  </CstmrDrctDbtInitn>')
    xml_parts.append('</Document>')

    return collections_out, "\n".join(xml_parts) + "\n"


def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw,
                        opening_balances_raw, config, year, today, event_income_val):
    journal_out = []
    entry_id = 0

    for row in opening_balances_raw:
        account = row['account']
        amount = float(row['balance'])
        if amount > 0:
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': f"{year}-01-01",
                'debit': account, 'credit': '9100',
                'amount': fmt(amount), 'text': 'Opening balance'
            })
        elif amount < 0:
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': f"{year}-01-01",
                'debit': '9100', 'credit': account,
                'amount': fmt(abs(amount)), 'text': 'Opening balance'
            })

    for mid, items in open_items.items():
        for item in items:
            if item['kind'] == 'fee' and item['amount_original'] > 0:
                entry_id += 1
                journal_out.append({
                    'entry_id': str(entry_id), 'date': item['date'],
                    'debit': '1100', 'credit': '3000',
                    'amount': fmt(item['amount_original']),
                    'text': f'Fee {item["year"]} {mid}'
                })

    for mid, items in open_items.items():
        for item in items:
            if item['kind'] in ('reminder_fee', 'return_fee') and item['amount_original'] > 0:
                entry_id += 1
                journal_out.append({
                    'entry_id': str(entry_id), 'date': item['date'],
                    'debit': '1100', 'credit': '3100',
                    'amount': fmt(item['amount_original']),
                    'text': f'{item["kind"].replace("_", " ").title()} {mid}'
                })

    for mid, items in open_items.items():
        for item in items:
            if item['kind'] == 'event' and item['amount_original'] > 0:
                entry_id += 1
                journal_out.append({
                    'entry_id': str(entry_id), 'date': item['date'],
                    'debit': '1100', 'credit': '3200',
                    'amount': fmt(item['amount_original']),
                    'text': f'Event {item.get("event_id", "")} {mid}'
                })

    payment_totals = defaultdict(lambda: defaultdict(float))
    for alloc in all_allocations:
        if alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45'):
            key = (alloc['booking_id'], alloc['date'])
            if alloc['item_kind'] == 'credit':
                payment_totals[key]['credit'] += float(alloc['amount'])
            else:
                payment_totals[key]['payment'] += float(alloc['amount'])

    for (bid, date), amounts in sorted(payment_totals.items()):
        if amounts.get('payment', 0) > 0:
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': date,
                'debit': '1020', 'credit': '1100',
                'amount': fmt(amounts['payment']),
                'text': f'Payment {bid}'
            })
        if amounts.get('credit', 0) > 0:
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': date,
                'debit': '1020', 'credit': '2000',
                'amount': fmt(amounts['credit']),
                'text': f'Credit {bid}'
            })

    for alloc in all_allocations:
        if alloc['rule'] == 'R-47':
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': alloc['date'],
                'debit': '2000', 'credit': '1100',
                'amount': alloc['amount'],
                'text': f'Credit used {alloc["member_id"]}'
            })

    for u in unmatched:
        if u['reason'] == 'no_match':
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': u['date'],
                'debit': '1020', 'credit': '2100',
                'amount': u['amount'],
                'text': f'Unassigned {u["booking_id"]}'
            })

    for alloc in all_allocations:
        if alloc['rule'] == 'R-48':
            entry_id += 1
            journal_out.append({
                'entry_id': str(entry_id), 'date': alloc['date'],
                'debit': '1100', 'credit': '1020',
                'amount': alloc['amount'],
                'text': f'Return {alloc["booking_id"]}'
            })

    for row in expenses_raw:
        entry_id += 1
        amount = float(row['amount'])
        paid_from = row.get('paid_from', '')
        credit_account = '1000' if paid_from == 'cash' else '1020'
        journal_out.append({
            'entry_id': str(entry_id), 'date': row['date'],
            'debit': row['account'], 'credit': credit_account,
            'amount': fmt(amount),
            'text': f'Receipt {row["receipt_id"]} {row.get("text", "")}'
        })

    def journal_sort_key(j):
        d = parse_date(j['date']) or datetime.min.date()
        return (d, j['entry_id'])

    journal_out.sort(key=journal_sort_key)
    for i, j in enumerate(journal_out):
        j['entry_id'] = str(i + 1)

    accounts = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
    for j in journal_out:
        if j['debit']:
            accounts[j['debit']]['debit'] += float(j['amount'])
        if j['credit']:
            accounts[j['credit']]['credit'] += float(j['amount'])

    trial_balance = []
    for acc in sorted(accounts.keys()):
        d = accounts[acc]['debit']
        c = accounts[acc]['credit']
        bal = d - c
        trial_balance.append({
            'account': acc,
            'debit': fmt(d),
            'credit': fmt(c),
            'balance': fmt(bal)
        })

    income = 0.0
    for acc in ['3000', '3100', '3200']:
        if acc in accounts:
            income += accounts[acc]['credit'] - accounts[acc]['debit']
    expenses = 0.0
    for acc in accounts:
        if acc.startswith('4'):
            expenses += accounts[acc]['debit'] - accounts[acc]['credit']

    balances = {}
    for acc in ['1000', '1020', '1100', '2000', '2100']:
        if acc in accounts:
            balances[acc] = round2(accounts[acc]['debit'] - accounts[acc]['credit'])
        else:
            balances[acc] = 0.0

    closing = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': round2(income - expenses),
        'balances': balances
    }

    return journal_out, trial_balance, closing, event_income_val

def generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income, unmatched_list, collections_out):
    members_on_today = []
    for m in members.values():
        left = parse_date(m.get('left', ''))
        if not left or left > today:
            members_on_today.append(m)

    members_count = len(members_on_today)

    by_class = defaultdict(int)
    for m in members_on_today:
        eff_status = get_effective_status_at(m, {}, today)
        cls = get_fee_class_for_day(m, eff_status, today, config)
        by_class[cls] += 1

    joined_in_year = 0
    left_in_year = 0
    for m in members.values():
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        if joined and joined.year == year:
            joined_in_year += 1
        if left and left.year == year:
            left_in_year += 1

    fees_billed = round2(sum(float(f['fee']) for f in fees_data))

    fees_collected = 0.0
    for alloc in all_allocations:
        if alloc['item_kind'] == 'fee' and alloc['item_year'] == str(year):
            fees_collected += float(alloc['amount'])

    open_total = 0.0
    open_previous_years = 0.0
    for mid, items in open_items.items():
        for item in items:
            if float(item['amount_open']) > 0:
                open_total += item['amount_open']
                if int(item['year']) < year:
                    open_previous_years += item['amount_open']

    unassigned_receipts = 0.0
    for j in journal:
        if j.get('credit') == '2100':
            unassigned_receipts += float(j['amount'])

    report = {
        'year': year,
        'members_total': members_count,
        'members_by_class': {
            'adult': by_class.get('adult', 0),
            'youth': by_class.get('youth', 0),
            'student': by_class.get('student', 0),
            'pensioner': by_class.get('pensioner', 0),
            'honorary': by_class.get('honorary', 0),
            'passive': by_class.get('passive', 0),
        },
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous_years),
        'event_income': round2(event_income),
        'unassigned_receipts': round2(unassigned_receipts)
    }
    return report


def process_privacy(members, audit_entries, fees_data, all_allocations, open_items, reminders,
                    event_participants, privacy_requests_raw, config, year, today, deleted_members):
    privacy_log = []
    privacy_files = {}
    deleted = set(deleted_members)

    for req in privacy_requests_raw:
        req_id = req['request_id']
        req_date = req.get('date', today.strftime('%Y-%m-%d'))
        mid = req['member_id']
        req_type = req.get('type', 'delete')

        if mid not in members:
            privacy_log.append({
                'request_id': req_id, 'date': req_date,
                'member_id': mid, 'type': req_type, 'result': 'unknown_member'
            })
            continue

        if mid in deleted:
            privacy_log.append({
                'request_id': req_id, 'date': req_date,
                'member_id': mid, 'type': req_type, 'result': 'deleted'
            })
            continue

        member = members[mid]
        req_dt = parse_date(req_date)
        left = parse_date(member.get('left', ''))

        if req_type == 'delete':
            if left and left <= req_dt:
                total_open = sum(
                    i['amount_open'] for i in open_items.get(mid, []) if i['amount_open'] > 0
                )
                has_credit = False
                for alloc in all_allocations:
                    if alloc['member_id'] == mid and alloc['item_kind'] == 'credit':
                        has_credit = True
                        break

                if total_open > 0 or has_credit:
                    privacy_log.append({
                        'request_id': req_id, 'date': req_date,
                        'member_id': mid, 'type': req_type, 'result': 'refused_open_items'
                    })
                    continue

                deleted.add(mid)
                privacy_log.append({
                    'request_id': req_id, 'date': req_date,
                    'member_id': mid, 'type': req_type, 'result': 'done'
                })
            else:
                privacy_log.append({
                    'request_id': req_id, 'date': req_date,
                    'member_id': mid, 'type': req_type, 'result': 'refused_member_active'
                })
        elif req_type == 'access':
            member_data = {
                'member': {k: str(member.get(k, '')) for k in [
                    'member_id', 'first_name', 'last_name', 'birth_date', 'street',
                    'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'
                ]},
                'changes': [],
                'fees': [],
                'allocations': [],
                'open_items': [],
                'reminders': [],
                'events': []
            }
            for a in audit_entries:
                if a['member_id'] == mid:
                    member_data['changes'].append({k: str(a.get(k, '')) for k in ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']})
            for f in fees_data:
                if f['member_id'] == mid:
                    member_data['fees'].append({k: str(f.get(k, '')) for k in [
                        'member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                        'discount', 'family_reduction', 'fee'
                    ]})
            for a in all_allocations:
                if a['member_id'] == mid:
                    member_data['allocations'].append({k: str(a.get(k, '')) for k in [
                        'booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'
                    ]})
            for item in open_items.get(mid, []):
                member_data['open_items'].append({k: str(item.get(k, '')) for k in [
                    'member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'
                ]})
            for r in reminders:
                if r['member_id'] == mid:
                    member_data['reminders'].append({k: str(r.get(k, '')) for k in [
                        'member_id', 'year', 'level', 'open_amount', 'fee'
                    ]})
            for e in event_participants:
                if e['member_id'] == mid:
                    member_data['events'].append({k: str(e.get(k, '')) for k in [
                        'event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'
                    ]})

            privacy_files[mid] = json.dumps(member_data, indent=2)
            privacy_log.append({
                'request_id': req_id, 'date': req_date,
                'member_id': mid, 'type': req_type, 'result': 'done'
            })

    return privacy_log, privacy_files, deleted

def compute_owed(open_items):
    owed = defaultdict(float)
    for mid, items in open_items.items():
        for item in items:
            if float(item['amount_open']) > 0:
                owed[mid] = round2(owed[mid] + item['amount_open'])
    return dict(owed)

def write_outputs(output_dir, members, deleted_members, audit_entries, rejected_changes, fees_data,
                 all_allocations, unmatched, credits, owed, open_items, reminders, letters,
                 journal, trial_balance, closing, pain008_xml, collections_out,
                 event_participants, events_summary, report, privacy_log, privacy_files):

    members_current_fields = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                              'email', 'iban', 'family_id', 'status', 'joined', 'left']
    members_out = []
    for mid in sorted(members.keys()):
        m = members[mid]
        row = {k: m.get(k, '') for k in members_current_fields}
        if mid in deleted_members:
            row['first_name'] = 'deleted'
            row['last_name'] = ''
            row['street'] = ''
            row['zip'] = ''
            row['city'] = ''
            row['email'] = ''
            row['iban'] = ''
        members_out.append(row)
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_out, members_current_fields)

    duplicates = find_duplicates(members)
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates,
                  ['member_id_a', 'member_id_b', 'reason'])

    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                  ['change_id', 'member_id', 'field', 'reason'])

    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_entries,
                  ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_data,
                  ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                   'discount', 'family_reduction', 'fee'])

    write_csv_file(os.path.join(output_dir, 'allocations.csv'), all_allocations,
                  ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched,
                  ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    credits_out = [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(credits.items()) if v > 0]
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_out, ['member_id', 'amount'])

    owed_out = [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(owed.items()) if v > 0]
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_out, ['member_id', 'amount'])

    open_items_out = []
    for mid in sorted(open_items.keys()):
        for item in open_items[mid]:
            if float(item['amount_open']) > 0:
                open_items_out.append({
                    'member_id': mid, 'year': str(item['year']), 'kind': item['kind'],
                    'date': item['date'],
                    'amount_original': fmt(item['amount_original']),
                    'amount_open': fmt(item['amount_open'])
                })
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_out,
                  ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders,
                  ['member_id', 'year', 'level', 'open_amount', 'fee'])

    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for member_id, letter in sorted(letters.items()):
        write_text_file(os.path.join(letters_dir, f'{member_id}.txt'), letter)

    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal,
                  ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                  ['account', 'debit', 'credit', 'balance'])

    write_json_file(os.path.join(output_dir, 'closing.json'), closing)

    if pain008_xml:
        write_text_file(os.path.join(output_dir, 'pain008.xml'), pain008_xml)

    coll_fields = ['mandate_id', 'member_id', 'sequence', 'amount']
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections_out, coll_fields)

    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants,
                  ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                  ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                   'income_members', 'income_guests'])

    write_json_file(os.path.join(output_dir, 'report.json'), report)

    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                  ['request_id', 'date', 'member_id', 'type', 'result'])

    privacy_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(privacy_dir, exist_ok=True)
    for mid, content in sorted(privacy_files.items()):
        write_text_file(os.path.join(privacy_dir, f'{mid}.json'), content)


def main():
    args = sys.argv[1:]
    if len(args) < 1:
        env_input = os.environ.get('INPUT_DIR', '')
        env_output = os.environ.get('OUTPUT_DIR', '')
        if env_input and env_output:
            run_batch(env_input, env_output)
            return
        print("Usage: python club_admin.py <input_dir> <output_dir> [serve <port>]", file=sys.stderr)
        sys.exit(1)
    mode = args[0]
    if mode == 'serve':
        if len(args) < 3:
            print("Usage: python club_admin.py serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        input_dir = args[1]
        port = int(args[2])
        run_batch(input_dir, None)
        serve(input_dir, port)
    else:
        if len(args) < 2:
            print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        input_dir = args[1]
        output_dir = args[2]
        run_batch(input_dir, output_dir)


def run_batch(input_dir, output_dir):
    config_path = os.path.join(input_dir, 'config.json')
    members_path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(config_path):
        print(f"Error: required file config.json not found", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(members_path):
        print(f"Error: required file members.csv not found", file=sys.stderr)
        sys.exit(2)

    config = read_json_file(config_path)
    year = config['year']
    today_str = config['today']
    today = parse_date(today_str)

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    member_changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    open_items_prev_raw = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    credits_prev_raw = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    discounts_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    bank_csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    camt_files = sorted([f for f in os.listdir(input_dir) if f.endswith('.xml')])
    expenses_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    opening_balances_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    reminders_prev_raw = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    reminder_blocks_raw = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    mandates_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    collections_prev_raw = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
    events_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
    registrations_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    privacy_requests_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))

    # Process member changes (apply all changes up to today)
    members_orig, audit_entries, rejected_changes = process_members_changes(members_raw, member_changes_raw, today)
    
    # Create final_members with all changes applied (for output)
    members_final = {mid: dict(m) for mid, m in members_orig.items()}
    for change in member_changes_raw:
        mid = change.get('member_id', '')
        field = change.get('field', '')
        new_value = change.get('new_value', '')
        cdate = parse_date(change.get('date', ''))
        if mid in members_final and field and cdate and cdate <= today:
            members_final[mid][field] = new_value

    # Use members_orig for fee computation and payments (original state)
    members = members_orig

    # Build changes_by_member for incremental application during payments
    changes_by_member = defaultdict(list)
    for change in member_changes_raw:
        mid = change.get('member_id', '')
        if mid and mid in members:
            cdate = parse_date(change.get('date', '')) or datetime.min.date()
            cid = change.get('change_id', '')
            if cid.isdigit():
                changes_by_member[mid].append((cdate, int(cid), cid, change))
            else:
                changes_by_member[mid].append((cdate, 0, cid, change))
    for mid in changes_by_member:
        changes_by_member[mid].sort(key=lambda x: (x[0], x[1], x[2]))
        changes_by_member[mid] = [c[3] for c in changes_by_member[mid]]

    # Compute fees
    fees_data, individual_fees = compute_fees(members, config, year, discounts_raw, changes_by_member)

    # Create open items from previous year + fees
    open_items = defaultdict(list)
    for row in open_items_prev_raw:
        mid = row['member_id']
        item_year = int(row['year'])
        open_items[mid].append({
            'member_id': mid, 'year': item_year, 'kind': row['kind'],
            'date': f"{item_year}-01-01",
            'amount_original': float(row['amount']),
            'amount_open': float(row['amount'])
        })

    for row in fees_data:
        mid = row['member_id']
        fee_val = float(row['fee'])
        if fee_val > 0:
            open_items[mid].append({
                'member_id': mid, 'year': year, 'kind': 'fee',
                'date': f"{year}-01-01",
                'amount_original': fee_val,
                'amount_open': fee_val
            })

    # Process events
    event_participants, events_summary = process_events(members, events_raw, registrations_raw, config, year, today)

    # Add event open items
    event_income_total = 0.0
    for ep in event_participants:
        if ep['status'] not in ('place', 'cancelled_late'):
            continue
        if not ep.get('member_id') or ep['member_id'] not in members:
            if ep.get('guest_name'):
                event_income_total += float(ep['fee'])
            continue
        member = members[ep['member_id']]
        joined = parse_date(member.get('joined', ''))
        left = parse_date(member.get('left', ''))
        event_date = None
        for evt in events_raw:
            if evt['event_id'] == ep['event_id']:
                event_date = parse_date(evt['date'])
                break
        if event_date and joined and joined > event_date:
            continue
        if event_date and left and left <= event_date:
            continue

        fee_val = float(ep['fee'])
        if fee_val > 0:
            event_income_total += fee_val
            exists = False
            for item in open_items.get(ep['member_id'], []):
                if item['year'] == year and item['kind'] == 'event' and item.get('event_id') == ep['event_id']:
                    exists = True
                    break
            if not exists:
                open_items[ep['member_id']].append({
                    'member_id': ep['member_id'], 'year': year, 'kind': 'event',
                    'date': event_date.strftime('%Y-%m-%d') if event_date else f"{year}-01-01",
                    'event_id': ep['event_id'],
                    'amount_original': fee_val,
                    'amount_open': fee_val
                })

    # Process bank payments (with incremental change application)
    all_allocations, unmatched, credits = process_payments(
        members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files, changes_by_member, audit_entries, member_changes_raw, rejected_changes
    )

    # Process reminders (after payments, so open_items reflect post-payment state)
    reminders, letters = process_reminders(
        members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw
    )

    # Add reminder fee items
    for rem in reminders:
        mid = rem['member_id']
        fee_amt = float(rem['fee'])
        if fee_amt > 0:
            open_items[mid].append({
                'member_id': mid, 'year': year, 'kind': 'reminder_fee',
                'date': f'{year}-01-01',
                'amount_original': fee_amt,
                'amount_open': fee_amt
            })

    # Process direct debit
    collections_out, pain008_xml = process_direct_debit(
        members, open_items, mandates_raw, collections_prev_raw, config, today, year
    )

    # Bookkeeping
    journal, trial_balance, closing, event_income_val = process_bookkeeping(
        members, fees_data, open_items, all_allocations, unmatched,
        expenses_raw, opening_balances_raw, config, year, today,
        event_income_total
    )

    # Report
    report = generate_report(
        members, fees_data, open_items, all_allocations, journal, config, year, today,
        event_income_total, unmatched, collections_out
    )

    # Privacy
    privacy_log, privacy_files, deleted_members = process_privacy(
        members, audit_entries, fees_data, all_allocations, open_items,
        reminders, event_participants, privacy_requests_raw, config, year, today, set()
    )

    # Add audit entries for deletions (only first deletion per member)
    deleted_audit = set()
    for req in privacy_log:
        if req['type'] == 'delete' and req['result'] in ('done', 'deleted'):
            mid = req['member_id']
            if mid not in deleted_audit:
                deleted_audit.add(mid)
                audit_entries.append({
                    'date': req['date'], 'change_id': req['request_id'],
                    'member_id': mid, 'field': '*',
                    'old_value': '', 'new_value': 'deleted'
                })
    
    # Owed
    owed = compute_owed(open_items)

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        write_outputs(output_dir, members_final, deleted_members, audit_entries, rejected_changes, fees_data,
                     all_allocations, unmatched, credits, owed, open_items, reminders, letters,
                     journal, trial_balance, closing, pain008_xml, collections_out,
                     event_participants, events_summary, report, privacy_log, privacy_files)


def serve(input_dir, port):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
            else:
                self.send_response(404)
                self.end_headers()

    with socketserver.TCPServer(('127.0.0.1', port), Handler) as httpd:
        httpd.serve_forever()


if __name__ == '__main__':
    main()
