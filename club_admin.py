#!/usr/bin/env python3
"""Club administration program - full version."""
import csv
import json
import os
import sys
import re
import math
import hashlib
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
    except:
        return None

def parse_datetime(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')
    except:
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

def get_fee_class(member, date, config):
    status = member.get('status', 'regular')
    birth_date = parse_date(member.get('birth_date', ''))
    if status == 'honorary':
        return 'honorary'
    if birth_date:
        age = date.year - birth_date.year
        if (date.month, date.day) < (birth_date.month, birth_date.day):
            age -= 1
    else:
        age = 999
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

def get_fee_class_with_status(member, date, config, effective_status):
    birth_date = parse_date(member.get("birth_date", ""))
    if effective_status == "honorary":
        return "honorary"
    if birth_date:
        age = date.year - birth_date.year
        if (date.month, date.day) < (birth_date.month, birth_date.day):
            age -= 1
    else:
        age = 999
    if age < 18:
        return "youth"
    if effective_status == "student":
        return "student"
    if effective_status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"

def get_member_status_at_date(member, changes_raw, date):
    status = member.get('_original_status', 'regular')
    for change in changes_raw:
        if change['member_id'] == member['member_id'] and change['field'] == 'status':
            change_date = parse_date(change.get('date', ''))
            if change_date and change_date <= date:
                status = change.get('new_value', status)
    return status

def process_members(members_raw, changes_raw, today, config):
    members = {}
    for row in members_raw:
        mid = row['member_id']
        members[mid] = dict(row)
        members[mid]['_original_status'] = members[mid].get('status', 'regular')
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
    deleted_members = set()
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
        members[mid][field] = new_value
        audit_entries.append({'date': cdate, 'change_id': cid, 'member_id': mid, 'field': field, 'old_value': old_value, 'new_value': new_value})
    return members, audit_entries, rejected_changes, deleted_members

def compute_fees(members, config, year, discounts_raw, changes_raw):
    fee_classes = config['fees']
    family_cap = config['family_cap']
    discounts = {}
    for row in discounts_raw:
        key = (row['member_id'], int(row['year']))
        discounts[key] = float(row['percent'])
    individual_fees = {}
    for mid, member in members.items():
        joined = parse_date(member.get('joined', ''))
        left = parse_date(member.get('left', ''))
        fee_h1 = 0.00
        fee_h2 = 0.00
        class_h1 = ''
        class_h2 = ''
        h1_start = datetime(year, 1, 1).date()
        h1_end = datetime(year, 6, 30).date()
        h2_start = datetime(year, 7, 1).date()
        h2_end = datetime(year, 12, 31).date()
        member_start = joined if joined else h1_start
        member_end = left if left else h2_end
        if member_start <= h1_end and member_end >= h1_start:
            first_h1 = max(member_start, h1_start)
            effective_status = get_member_status_at_date(member, changes_raw, first_h1)
            class_h1 = get_fee_class_with_status(member, first_h1, config, effective_status)
            fee_h1 = round2(fee_classes.get(class_h1, 120) / 2)
        if member_start <= h2_end and member_end >= h2_start:
            first_h2 = max(member_start, h2_start)
            effective_status = get_member_status_at_date(member, changes_raw, first_h2)
            class_h2 = get_fee_class_with_status(member, first_h2, config, effective_status)
            fee_h2 = round2(fee_classes.get(class_h2, 120) / 2)
        total_fee = round2(fee_h1 + fee_h2)
        discount = 0.00
        disc_key = (mid, year)
        if disc_key in discounts:
            pct = discounts[disc_key]
            discount = round2(total_fee * pct / 100)
        individual_fees[mid] = {
            'fee_h1': fee_h1, 'fee_h2': fee_h2,
            'class_h1': class_h1, 'class_h2': class_h2,
            'total': round2(total_fee - discount),
            'discount': discount,
            'family_reduction': 0.00,
            'honorary': (class_h1 == 'honorary' or class_h2 == 'honorary')
        }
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
        if family_total > family_cap:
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
        if left and left < datetime(year, 1, 1).date():
            continue
        fe = individual_fees[mid]
        fee_val = round2(fe['fee_h1'] + fe['fee_h2'] - fe['discount'] - fe['family_reduction'])
        row = {
            'member_id': mid, 'year': str(year),
            'class_h1': fe['class_h1'] if fe['fee_h1'] > 0 else '',
            'class_h2': fe['class_h2'] if fe['fee_h2'] > 0 else '',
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

def process_events(members, events_raw, registrations_raw, config, year, today):
    event_participants = []
    events_summary = []
    income_total = 0.0
    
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
        event_regs = [r for r in registrations_raw if r['event_id'] == eid]
        place_registrations = {}
        
        for reg in sorted(event_regs, key=lambda r: (r.get('registered_at', ''), r.get('reg_id', ''))):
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
                        event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': status, 'fee': fmt(0.0)})
                        del place_registrations[reg_id]
                    else:
                        if reg_id in waitlist:
                            waitlist.remove(reg_id)
                        event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'cancelled', 'fee': fmt(0.0)})
                else:
                    if reg_id in place_registrations and place_registrations[reg_id]:
                        pass
                    elif reg_id in waitlist:
                        pass
            else:
                if places_taken < capacity:
                    place_registrations[reg_id] = True
                    places_taken += 1
                    if member_id and member_id.strip() and member_id in members:
                        member_obj = members[member_id]
                        child_free = False
                        if member_obj.get('status') == 'honorary':
                            pass  # honorary pays full fee
                        else:
                            if member_obj.get('birth_date'):
                                birth = parse_date(member_obj['birth_date'])
                                if birth and event_date and (event_date - birth).days < 12 * 365:
                                    child_free = True
                        
                        if child_free:
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                        else:
                            income_members += fee_member
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(fee_member)})
                    elif guest_name and guest_name.strip():
                        guest_free = False
                        if reg.get('guest_birth_date'):
                            gb = parse_date(reg['guest_birth_date'])
                            if gb and event_date and (event_date - gb).days < 12 * 365:
                                guest_free = True
                        if guest_free:
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                        else:
                            income_guests += fee_guest
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(fee_guest)})
                    else:
                        event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                else:
                    waitlist.append(reg_id)
                    event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'waitlist', 'fee': fmt(0.0)})
        
        income_total += income_members + income_guests
        events_summary.append({'event_id': eid, 'name': event['name'], 'date': event['date'], 'capacity': str(capacity), 'places_taken': str(places_taken), 'waitlist': str(len(waitlist)), 'income_members': fmt(income_members), 'income_guests': fmt(income_guests)})
    
    events_summary.sort(key=lambda x: x['event_id'])
    return event_participants, events_summary, income_total

def match_payment(line, members, config, open_items):
    """Match a bank payment line to member(s). Returns (member_id_or_list, rule_label) or None."""
    reference = line['reference']
    reference_norm = normalize_name(reference)
    sender = line['sender']
    sender_norm = normalize_name(sender)
    sender_iban = line['sender_iban'].replace(' ', '').upper()
    
    # R-40: Member number in reference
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
        return ('R-45', found_member_ids, 'R-40')
    
    # R-41: Family matching - check reference first, then sender
    family_keywords = ['familie', 'family', 'fam']
    matched_members = None
    
    for kw in family_keywords:
        pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
        m = pattern.search(reference)
        if m:
            last_name = m.group(1)
            last_name_norm = normalize_name(last_name)
            matching_members = []
            for mid, member in members.items():
                if member.get('family_id') and member.get('last_name'):
                    if normalize_name(member['last_name']) == last_name_norm:
                        matching_members.append(mid)
            if len(matching_members) >= 1:
                matched_members = matching_members
                break
    
    if not matched_members:
        for kw in family_keywords:
            pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
            m = pattern.search(sender)
            if m:
                last_name = m.group(1)
                last_name_norm = normalize_name(last_name)
                matching_members = []
                for mid, member in members.items():
                    if member.get('family_id') and member.get('last_name'):
                        if normalize_name(member['last_name']) == last_name_norm:
                            matching_members.append(mid)
                if len(matching_members) >= 1:
                    matched_members = matching_members
                    break
    
    if matched_members:
        # Filter: only members with open items, excluding youth-only members
        members_with_open = []
        for mid in matched_members:
            items = open_items.get(mid, [])
            total = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
            if total > 0:
                # Check member fee class - exclude youth-only members
                member = members[mid]
                birth_date = parse_date(member.get('birth_date', ''))
                payment_date = parse_date(line['date'])
                if birth_date and payment_date:
                    age = payment_date.year - birth_date.year
                    if (payment_date.month, payment_date.day) < (birth_date.month, birth_date.day):
                        age -= 1
                    if age < 18:
                        continue  # Skip youth
                members_with_open.append(mid)
        if members_with_open:
            matched_members = members_with_open
        
        families_with_name = set()
        for mid in matched_members:
            families_with_name.add(members[mid].get('family_id', ''))
        
        if len(families_with_name) == 1:
            return (matched_members, 'R-41')
        else:
            # Several families - try R-42 on sender first, then R-43
            for mid, member in members.items():
                member_iban = member.get('iban', '').replace(' ', '').upper()
                if member_iban and member_iban == sender_iban:
                    if member.get('family_id') in families_with_name:
                        return (mid, 'R-42')
            
            for mid in matched_members:
                member = members[mid]
                first_norm = normalize_name(member.get('first_name', ''))
                last_norm = normalize_name(member.get('last_name', ''))
                full_norm = f"{first_norm} {last_norm}".strip()
                sender_words = sender_norm.split()
                full_words = full_norm.split()
                # Match full name against sender sequence
                for i in range(len(sender_words)):
                    for k in range(1, min(len(full_words), len(sender_words) - i) + 1):
                        seq = " ".join(full_words[:k])
                        sender_seq = " ".join(sender_words[i:i+k])
                        if seq and levenshtein(sender_seq, seq) <= 2:
                            return (mid, 'R-43')
    
    # R-42: IBAN matching
    for mid, member in members.items():
        member_iban = member.get('iban', '').replace(' ', '').upper()
        if member_iban and member_iban == sender_iban:
            return (mid, 'R-42')
    
    # R-43: Name matching - match full name against reference sequence
    for mid, member in members.items():
        first_norm = normalize_name(member.get('first_name', ''))
        last_norm = normalize_name(member.get('last_name', ''))
        full_norm = f"{first_norm} {last_norm}".strip()
        
        ref_words = reference_norm.split()
        full_words = full_norm.split()
        
        # Match full name (all words) against a sequence of the same number of words in reference
        for i in range(len(ref_words)):
            for k in range(1, min(len(full_words), len(ref_words) - i) + 1):
                seq = " ".join(full_words[:k])
                ref_seq = " ".join(ref_words[i:i+k])
                if seq and levenshtein(ref_seq, seq) <= 2:
                    return (mid, 'R-43')
    
    return None

def alloc_payment(line, mid, open_items, all_allocations, rule_label):
    remaining = line['amount']
    items = open_items.get(mid, [])
    for item in items:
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
    if remaining > 0:
        all_allocations.append({
            'booking_id': line['booking_id'], 'date': line['date'],
            'member_id': mid, 'rule': rule_label,
            'item_year': str(line['date'][:4]) if len(line['date']) >= 4 else '',
            'item_kind': 'credit',
            'amount': fmt(remaining)
        })

def alloc_family_payment(line, member_ids, open_items, all_allocations, rule_label):
    remaining = line['amount']
    for mid in sorted(member_ids):
        if remaining <= 0:
            break
        alloc_payment(line, mid, open_items, all_allocations, rule_label)

def alloc_r45(line, member_ids, open_items, all_allocations):
    remaining = line['amount']
    for i, mid in enumerate(member_ids):
        items = open_items.get(mid, [])
        for item in items:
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

def process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files):
    all_allocations = []
    unmatched_list = []
    
    # R-47: Use credits before bank lines
    prev_credits = {}
    for row in credits_prev_raw:
        prev_credits[row['member_id']] = float(row['amount'])
    
    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items = open_items[mid]
            remaining_credit = credit_amount
            for item in items:
                if remaining_credit <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(remaining_credit, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining_credit = round2(remaining_credit - pay)
                all_allocations.append({'booking_id': '', 'date': f"{year}-01-01", 'member_id': mid, 'rule': 'R-47', 'item_year': str(item['year']), 'item_kind': item['kind'], 'amount': fmt(pay)})
            prev_credits[mid] = remaining_credit
    
    # Read bank CSV files
    bank_lines = []
    for fname in bank_csv_files:
        path = os.path.join(input_dir, fname)
        for row in read_csv_file(path):
            bank_lines.append({'booking_id': row['booking_id'], 'date': row['date'], 'amount': float(row['amount']), 'sender': row.get('sender', ''), 'sender_iban': row.get('sender_iban', ''), 'reference': row.get('reference', ''), 'source': 'csv'})
    
    # Read CAMT XML files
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
            bank_lines.append({'booking_id': booking_id, 'date': date_str, 'amount': amount, 'sender': sender, 'sender_iban': sender_iban, 'reference': reference, 'source': 'camt'})
    
    # Deduplicate: CAMT wins over CSV
    seen = {}
    for line in bank_lines:
        bid = line['booking_id']
        if bid not in seen:
            seen[bid] = line
        elif line['source'] == 'camt' and seen[bid]['source'] == 'csv':
            seen[bid] = line
    bank_lines = list(seen.values())
    bank_lines.sort(key=lambda b: (parse_date(b['date']) or datetime.min.date(), b['booking_id']))
    
    # Track returned payments
    returned_bookings = {}
    
    for line in bank_lines:
        amount = line['amount']
        
        if amount < 0:
            ret_match = re.search(r'RETURN\s+(M[0-9]{4}|[0-9]+)', line['reference'], re.IGNORECASE)
            if ret_match:
                returned_bid = ret_match.group(1)
                if returned_bid in returned_bookings:
                    for alloc in returned_bookings[returned_bid]:
                        alloc['amount'] = fmt(-float(alloc['amount']))
                        alloc['rule'] = 'R-48'
                        alloc['booking_id'] = line['booking_id']
                    return_fee = config.get('return_fee', 5)
                    involved_members = set()
                    for alloc in returned_bookings[returned_bid]:
                        involved_members.add(alloc['member_id'])
                    if involved_members:
                        lowest_member = min(involved_members)
                        if lowest_member not in open_items:
                            open_items[lowest_member] = []
                        open_items[lowest_member].append({
                            'member_id': lowest_member, 'year': year, 'kind': 'return_fee',
                            'date': line['date'], 'amount_original': return_fee, 'amount_open': return_fee
                        })
                    returned_bookings[returned_bid] = []
                    unmatched_list.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(amount), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'unknown_return'})
                    continue
                else:
                    unmatched_list.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(amount), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'unknown_return'})
                    continue
            else:
                unmatched_list.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(amount), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'unknown_return'})
                continue
        
        # Positive amount - match payment
        result = match_payment(line, members, config, open_items)
        
        if result is None:
            unmatched_list.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(amount), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'no_match'})
        elif isinstance(result, tuple) and len(result) == 3 and isinstance(result[1], list):
            member_ids_list = result[1]
            alloc_r45(line, member_ids_list, open_items, all_allocations)
            returned_bookings[line['booking_id']] = list([a for a in all_allocations if a['booking_id'] == line['booking_id']])
        elif isinstance(result, tuple):
            mid_or_list, rule_label = result
            if isinstance(mid_or_list, list):
                alloc_family_payment(line, mid_or_list, open_items, all_allocations, rule_label)
            else:
                alloc_payment(line, mid_or_list, open_items, all_allocations, rule_label)
            returned_bookings[line['booking_id']] = list([a for a in all_allocations if a['booking_id'] == line['booking_id']])
        else:
            unmatched_list.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(amount), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'no_match'})
    
    # R-47 again after all bank lines
    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items = open_items[mid]
            remaining_credit = credit_amount
            for item in items:
                if remaining_credit <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(remaining_credit, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining_credit = round2(remaining_credit - pay)
                all_allocations.append({'booking_id': '', 'date': today.strftime('%Y-%m-%d'), 'member_id': mid, 'rule': 'R-47', 'item_year': str(item['year']), 'item_kind': item['kind'], 'amount': fmt(pay)})
    
    # Calculate credits: from credits_prev not used + overpayments
    credits = {}
    for mid in prev_credits:
        credits[mid] = prev_credits[mid]
    
    # Also add credits from credit allocations
    for alloc in all_allocations:
        if alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45') and alloc['item_kind'] == 'credit':
            mid = alloc['member_id']
            credits[mid] = round2(credits.get(mid, 0) + float(alloc['amount']))
    
    for mid in open_items:
        for item in open_items[mid]:
            if item['amount_open'] < 0:
                credits[mid] = round2(credits.get(mid, 0) + abs(item['amount_open']))
                item['amount_open'] = 0.0
    
    return all_allocations, unmatched_list, credits

def process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw):
    due_date = parse_date(config['due_date'])
    reminder_fees = config['reminder_fees']
    blocked = set(row['member_id'] for row in reminder_blocks_raw)
    reminders = []
    letters = {}
    
    for mid in sorted(open_items.keys()):
        items = open_items[mid]
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open <= 0:
            continue
        if mid in blocked:
            continue
        member = members.get(mid, {})
        first_name = member.get('first_name', '')
        last_name = member.get('last_name', '')
        zip_code = member.get('zip', '')
        city = member.get('city', '')
        
        fee_amt = 0.00
        level = 0
        if due_date and today >= due_date:
            fee_amt = reminder_fees.get('first', 0)
            level = 1
        for block in reminder_blocks_raw:
            if block['member_id'] == mid:
                start = parse_date(block['start_date'])
                end = parse_date(block.get('end_date', ''))
                if start and today >= start:
                    if end is None or (end and today <= end):
                        fee_amt = reminder_fees.get('second', 0)
                        level = 2
        
        if fee_amt > 0:
            reminders.append({'member_id': mid, 'year': str(year), 'level': str(level), 'open_amount': fmt(total_open), 'fee': fmt(fee_amt)})
            lines = []
            lines.append(f"Sehr geehrte(r) {first_name} {last_name},")
            lines.append("")
            lines.append(f"Wir müssen Sie leider darauf aufmerksam machen, dass Ihr Konto per {today.strftime('%d.%m.%Y')} einen offenen Betrag von {fmt(total_open)} CHF aufweist.")
            lines.append("")
            lines.append(f"Bitte überweisen Sie den Betrag bis zum {due_date.strftime('%d.%m.%Y') if due_date else 'unverzüglich'} auf unser Konto.")
            lines.append("")
            if fee_amt > 0:
                lines.append(f"Wir berechnen Ihnen eine Mahnung in der Höhe von {fmt(fee_amt)} CHF.")
            lines.append("")
            lines.append("Freundliche Grüsse")
            lines.append("SC Example, treasurer")
            letters[mid] = "\n".join(lines) + "\n"
    
    return reminders, letters

def process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year):
    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']
    
    active_mandates = {}
    for row in mandates_raw:
        active_mandates[row['mandate_id']] = row
    
    collections_out = []
    collections_out = []
    for row in collections_prev_raw:
        mid = active_mandates.get(row["mandate_id"], {}).get("member_id", "")
        if mid and mid in open_items:
            items = open_items[mid]
            total_open = sum(i["amount_open"] for i in items if i["amount_open"] > 0)
            if total_open > 0:
                collections_out.append({"mandate_id": row["mandate_id"], "member_id": mid, "sequence": row.get("sequence", "FRST"), "amount": fmt(total_open)})
    
    mand_to_member = defaultdict(list)
    for row in collections_out:
        mand_to_member[row['mandate_id']].append(row)
    
    xml_parts = []
    xml_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    xml_parts.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.02">')
    xml_parts.append('  <CstmrDrctDbtInitn>')
    xml_parts.append('    <GrpHdr>')
    xml_parts.append(f'      <MsgId>SC-{year}-DD</MsgId>')
    xml_parts.append(f'      <CreDtTm>{today.strftime("%Y-%m-%dT%H:%M:%S")}</CreDtTm>')
    xml_parts.append('      <NbOfTxs>' + str(len(collections_out)) + '</NbOfTxs>')
    xml_parts.append('      <CtrlSum>' + fmt(sum(float(c['amount']) for c in collections_out)) + '</CtrlSum>')
    xml_parts.append('      <InitgPty>')
    xml_parts.append(f'        <Nm>{creditor["name"]}</Nm>')
    xml_parts.append('      </InitgPty>')
    xml_parts.append('    </GrpHdr>')
    xml_parts.append('    <PmtInf>')
    xml_parts.append(f'      <PmtInfId>SC-{year}-DD-01</PmtInfId>')
    xml_parts.append(f'      <PmtMtd>DD</PmtMtd>')
    xml_parts.append('      <NbOfTxs>' + str(len(collections_out)) + '</NbOfTxs>')
    xml_parts.append('      <CtrlSum>' + fmt(sum(float(c['amount']) for c in collections_out)) + '</CtrlSum>')
    xml_parts.append(f'      <ReqColltnDt>{collection_date.strftime("%Y-%m-%d") if collection_date else today.strftime("%Y-%m-%d")}</ReqColltnDt>')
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
    xml_parts.append(f'          <BIC>{"XXXXXXXX"}</BIC>')
    xml_parts.append('        </FinInstnId>')
    xml_parts.append('      </CdtrAgt>')
    xml_parts.append('      <CdtrSchmeId>')
    xml_parts.append('        <Id>')
    xml_parts.append('          <PrvtId>')
    xml_parts.append('            <OrgId>')
    xml_parts.append(f'              <Othr>')
    xml_parts.append(f'                <Id>{creditor.get("id", "")}</Id>')
    xml_parts.append('                <SchmeNm>')
    xml_parts.append('                  <Prtry>SEPA</Prtry>')
    xml_parts.append('                </SchmeNm>')
    xml_parts.append('              </Othr>')
    xml_parts.append('            </OrgId>')
    xml_parts.append('          </PrvtId>')
    xml_parts.append('        </Id>')
    xml_parts.append('      </CdtrSchmeId>')
    
    for coll in collections_out:
        mid = coll['member_id']
        member = members.get(mid, {})
        first_name = member.get('first_name', '')
        last_name = member.get('last_name', '')
        street = member.get('street', '')
        zip_code = member.get('zip', '')
        city = member.get('city', '')
        
        xml_parts.append('      <DrctDbtTxInf>')
        xml_parts.append('        <PmtInfId>TX' + mid + '</PmtInfId>')
        xml_parts.append('        <ReqEndToEndId>TX' + mid + '</ReqEndToEndId>')
        xml_parts.append('        <Amt>')
        xml_parts.append(f'          <InstdAmt Ccy="CHF">{coll["amount"]}</InstdAmt>')
        xml_parts.append('        </Amt>')
        xml_parts.append('        <DrctDbtTx>')
        xml_parts.append('          <MndtRefId>' + coll['mandate_id'] + '</MndtRefId>')
        xml_parts.append('          <DtOfSgntr>' + member.get('mandate_date', today.strftime("%Y-%m-%d")) + '</DtOfSgntr>')
        xml_parts.append('          <SvcLvl><Cd>SEPA</Cd></SvcLvl>')
        xml_parts.append('          <SeqType>' + coll['sequence'] + '</SeqType>')
        xml_parts.append('        </DrctDbtTx>')
        xml_parts.append('        <DbtrAgt>')
        xml_parts.append('          <FinInstnId>')
        xml_parts.append('            <BIC>' + member.get('bank_bic', 'XXXXXXXX') + '</BIC>')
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
        xml_parts.append('        <RmtInf>')
        xml_parts.append('          <Ustrd>' + mid + ' - Jahresbeitrag ' + str(year) + '</Ustrd>')
        xml_parts.append('        </RmtInf>')
        xml_parts.append('      </DrctDbtTxInf>')
    
    xml_parts.append('    </PmtInf>')
    xml_parts.append('  </CstmrDrctDbtInitn>')
    xml_parts.append('</Document>')
    
    return collections_out, "\n".join(xml_parts) + "\n"

def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw, opening_balances_raw, config, year, today, event_income_val, collections_out):
    import duckdb
    conn = duckdb.connect()
    conn.execute("CREATE TABLE journal (entry_id VARCHAR, date DATE, debit VARCHAR, credit VARCHAR, amount DECIMAL(12,2), text VARCHAR)")
    conn.execute("CREATE TABLE allocations (booking_id VARCHAR, date DATE, member_id VARCHAR, rule VARCHAR, item_year INTEGER, item_kind VARCHAR, amount DECIMAL(12,2))")
    conn.execute("CREATE TABLE unmatched (booking_id VARCHAR, date DATE, amount DECIMAL(12,2), sender VARCHAR, reference VARCHAR, reason VARCHAR)")
    conn.execute("CREATE TABLE expenses (expense_id VARCHAR, date DATE, category VARCHAR, amount DECIMAL(12,2), text VARCHAR)")
    conn.execute("CREATE TABLE opening_balances (account VARCHAR, amount DECIMAL(12,2))")
    
    for alloc in all_allocations:
        conn.execute("INSERT INTO allocations VALUES (?,?,?,?,?,?,?)", 
            [alloc['booking_id'], alloc['date'], alloc['member_id'], alloc['rule'], 
             int(alloc['item_year']), alloc['item_kind'], alloc['amount']])
    
    for u in unmatched:
        conn.execute("INSERT INTO unmatched VALUES (?,?,?,?,?,?)",
            [u['booking_id'], u['date'], u['amount'], u['sender'], u['reference'], u['reason']])
    
    for row in expenses_raw:
        conn.execute("INSERT INTO expenses VALUES (?,?,?,?,?)",
            [row['receipt_id'], row['date'], row['account'], row['amount'], row.get('text', '')])
    
    for row in opening_balances_raw:
        conn.execute("INSERT INTO opening_balances VALUES (?,?)", [row['account'], row['balance']])
    
    journal_out = []
    entry_id = 0
    
    # Opening balance entries
    for row in opening_balances_raw:
        entry_id += 1
        account = row['account']
        amount = float(row['balance'])
        if amount > 0:
            journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': f"{year}-01-01", 'debit': account, 'credit': '', 'amount': fmt(amount), 'text': 'Opening balance'})
        else:
            journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': f"{year}-01-01", 'debit': '', 'credit': account, 'amount': fmt(abs(amount)), 'text': 'Opening balance'})
    
    # Fee income
    total_fees = sum(float(f['fee']) for f in fees_data)
    if total_fees > 0:
        entry_id += 1
        journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': f"{year}-12-31", 'debit': '2800', 'credit': '4000', 'amount': fmt(total_fees), 'text': 'Membership fees'})
    
    # Event income
    if event_income_val > 0:
        entry_id += 1
        journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': f"{year}-12-31", 'debit': '2800', 'credit': '4100', 'amount': fmt(event_income_val), 'text': 'Event income'})
    
    # Payment allocations
    for alloc in all_allocations:
        if alloc['rule'] == 'R-47':
            entry_id += 1
            journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': alloc['date'], 'debit': '1200', 'credit': f'1200-{alloc["member_id"]}', 'amount': alloc['amount'], 'text': f'Credit R-47'})
    
    # Expenses
    for row in expenses_raw:
        entry_id += 1
        amount = float(row["amount"])
        journal_out.append({'entry_id': f"J{entry_id:04d}", 'date': row['date'], 'debit': row['account'], 'credit': '2800', 'amount': fmt(amount), 'text': row.get('text', '')})
    
    # Trial balance
    accounts = defaultdict(float)
    for row in opening_balances_raw:
        accounts[row['account']] += float(row['balance'])
    for row in journal_out:
        if row['debit']:
            accounts[row['debit']] += float(row['amount'])
        if row['credit']:
            accounts[row['credit']] -= float(row['amount'])
    
    trial_balance = []
    for acc in sorted(accounts.keys()):
        bal = accounts[acc]
        if bal > 0:
            trial_balance.append({'account': acc, 'debit': fmt(bal), 'credit': '0.00', 'balance': fmt(bal)})
        elif bal < 0:
            trial_balance.append({'account': acc, 'debit': '0.00', 'credit': fmt(abs(bal)), 'balance': fmt(abs(bal))})
    
    # Closing
    closing = {
        'year': year,
        'date': today.strftime('%Y-%m-%d'),
        'total_fees': fmt(total_fees),
        'total_event_income': fmt(event_income_val),
        'total_collections': fmt(sum(float(c['amount']) for c in collections_out)),
        'total_expenses': fmt(sum(float(e['amount']) for e in expenses_raw)),
        'balances': dict(accounts)
    }
    
    conn.close()
    return journal_out, trial_balance, closing

def generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income, unmatched_list):
    members_on_today = [m for m in members.values() if not m.get('left') or parse_date(m['left']) is None or parse_date(m['left']) > today]
    members_count = len(members_on_today)
    fees_total = sum(float(f['fee']) for f in fees_data)
    owed_total = 0.0
    for mid, items in open_items.items():
        for item in items:
            if item['amount_open'] > 0:
                owed_total += item['amount_open']
    
    report = {
        'year': year,
        'date': today.strftime('%Y-%m-%d'),
        'members': members_count,
        'fees_collected': fmt(fees_total),
        'event_income': fmt(event_income),
        'total_owed': fmt(owed_total),
        'unmatched_payments': len(unmatched_list),
        'allocations': len(all_allocations),
        'journal_entries': len(journal)
    }
    return report

def process_privacy(members, audit_entries, fees_data, all_allocations, open_items, reminders, event_participants, privacy_requests_raw, config, year, today, deleted_members):
    privacy_log = []
    privacy_files = {}
    deleted = set(deleted_members)
    
    for req in privacy_requests_raw:
        req_id = req['request_id']
        req_date = req.get('date', today.strftime('%Y-%m-%d'))
        mid = req['member_id']
        req_type = req.get('type', 'delete')
        
        if mid not in members:
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'unknown_member'})
            continue
        
        member = members[mid]
        req_dt = parse_date(req_date)
        left = parse_date(member.get('left', ''))
        
        if req_type == 'delete':
            if left and left <= req_dt:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'refused_already_deleted'})
                continue
            if left and left > req_dt:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'refused_member_active'})
                continue
            total_open = sum(i['amount_open'] for i in open_items.get(mid, []) if i['amount_open'] > 0)
            if total_open > 0:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'refused_open_items'})
                continue
            
            deleted.add(mid)
            member_data = {
                'member_id': mid,
                'first_name': member.get('first_name', ''),
                'last_name': member.get('last_name', ''),
                'birth_date': member.get('birth_date', ''),
                'street': member.get('street', ''),
                'zip': member.get('zip', ''),
                'city': member.get('city', ''),
                'email': member.get('email', ''),
                'iban': member.get('iban', ''),
                'family_id': member.get('family_id', ''),
                'status': member.get('status', ''),
                'joined': member.get('joined', ''),
                'left': member.get('left', '')
            }
            privacy_files[mid] = json.dumps(member_data, indent=2)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'deleted'})
        elif req_type == 'extract':
            member_data = {
                'member_id': mid,
                'first_name': member.get('first_name', ''),
                'last_name': member.get('last_name', ''),
                'birth_date': member.get('birth_date', ''),
                'street': member.get('street', ''),
                'zip': member.get('zip', ''),
                'city': member.get('city', ''),
                'email': member.get('email', ''),
                'iban': member.get('iban', ''),
                'family_id': member.get('family_id', ''),
                'status': member.get('status', ''),
                'joined': member.get('joined', ''),
                'left': member.get('left', '')
            }
            privacy_files[mid] = json.dumps(member_data, indent=2)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'extracted'})
    
    return privacy_log, privacy_files, deleted

def compute_owed(open_items):
    owed = defaultdict(float)
    for mid, items in open_items.items():
        for item in items:
            if item['amount_open'] > 0:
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
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates, ['member_id_a', 'member_id_b', 'reason'])
    
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                  ['change_id', 'member_id', 'field', 'reason'])
    
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_entries,
                  ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_data,
                  ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
    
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
            if item['amount_open'] > 0:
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
                  ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'])
    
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
    
    # 1. Process members
    members, audit_entries, rejected_changes, deleted_members = process_members(members_raw, member_changes_raw, today, config)
    
    # 2. Compute fees
    fees_data, individual_fees = compute_fees(members, config, year, discounts_raw, member_changes_raw)
    
    # 3. Create open items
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
    
    # 4. Process events
    event_participants, events_summary, event_income_total = process_events(members, events_raw, registrations_raw, config, year, today)
    
    # 5. Add event open items for charged members
    for ep in event_participants:
        if ep['status'] in ('place', 'cancelled_late') and ep['member_id'] and ep['member_id'] in members:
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
                exists = False
                for item in open_items.get(ep['member_id'], []):
                    if item['year'] == year and item['kind'] == 'event' and item.get('event_id') == ep['event_id']:
                        exists = True
                        break
                if not exists:
                    open_items[ep['member_id']].append({
                        'member_id': ep['member_id'], 'year': year, 'kind': 'event',
                        'date': ep.get('event_date', f"{year}-01-01"),
                        'event_id': ep['event_id'],
                        'amount_original': fee_val,
                        'amount_open': fee_val
                    })
    
    # 6. Process payments
    all_allocations, unmatched, credits = process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files)
    
    # 7. Process reminders
    reminders, letters = process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw)
    
    # 8. Process direct debit
    collections_out, pain008_xml = process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year)
    
    # 9. Bookkeeping
    journal, trial_balance, closing = process_bookkeeping(
        members, fees_data, open_items, all_allocations, unmatched,
        expenses_raw, opening_balances_raw, config, year, today,
        event_income_total, collections_out
    )
    
    # 10. Report
    report = generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income_total, unmatched)
    
    # 11. Privacy
    privacy_log, privacy_files, deleted_members = process_privacy(
        members, audit_entries, fees_data, all_allocations, open_items,
        reminders, event_participants, privacy_requests_raw, config, year, today, deleted_members
    )
    
    # 12. Compute owed
    owed = compute_owed(open_items)
    
    # 13. Write outputs
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        write_outputs(output_dir, members, deleted_members, audit_entries, rejected_changes, fees_data,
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
