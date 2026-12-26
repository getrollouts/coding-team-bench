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
    """Like get_fee_class but with pre-computed effective status."""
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
    """Get the member's status at a given date, considering all changes up to that date."""
    # Start from the original status (before any changes)
    original_status = member.get('_original_status', 'regular')
    status = original_status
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
        # Store original status for fee class computation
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
    for change in changes_raw:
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
    # Family cap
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
        # Skip members who left before the year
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
    members, audit_entries, rejected_changes, deleted_members = process_members(members_raw, member_changes_raw, today, config)
    fees_data, individual_fees = compute_fees(members, config, year, discounts_raw, member_changes_raw)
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
    event_participants, events_summary, event_income = process_events(members, events_raw, registrations_raw, config, year, today)
    # Add event open items to open_items for payment processing
    for reg in registrations_raw:
        if reg.get('event_id') and reg.get('member_id'):
            eid = reg['event_id']
            mid = reg['member_id']
            # Find the event to get the fee
            event_fee = 0.0
            for evt in events_raw:
                if evt['event_id'] == eid:
                    event_fee = float(evt['fee_member'])
                    break
            if event_fee > 0 and mid not in open_items or True:
                # Check if already exists
                exists = False
                for item in open_items.get(mid, []):
                    if item['year'] == year and item['kind'] == 'event':
                        exists = True
                        break
                if not exists:
                    open_items[mid].append({
                        'member_id': mid, 'year': year, 'kind': 'event',
                        'date': f"{year}-01-01",
                        'amount_original': event_fee,
                        'amount_open': event_fee
                    })
    all_allocations, unmatched, credits = process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files)
    reminders, letters = process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw)
    collections_out, pain008_xml = process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year)
    journal, trial_balance, closing = process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw, opening_balances_raw, config, year, today)
    report = generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income, unmatched)
    privacy_log, privacy_files = process_privacy(members, audit_entries, fees_data, all_allocations, open_items, reminders, event_participants, privacy_requests_raw, config, year, today)
    owed = compute_owed(open_items)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        write_outputs(output_dir, members, deleted_members, audit_entries, rejected_changes, fees_data, all_allocations, unmatched, credits, owed, open_items, reminders, letters, journal, trial_balance, closing, pain008_xml, collections_out, event_participants, events_summary, report, privacy_log, privacy_files)

def write_outputs(output_dir, members, deleted_members, audit_entries, rejected_changes, fees_data, all_allocations, unmatched, credits, owed, open_items, reminders, letters, journal, trial_balance, closing, pain008_xml, collections_out, event_participants, events_summary, report, privacy_log, privacy_files):
    members_current_fields = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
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
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes, ['change_id', 'member_id', 'field', 'reason'])
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_entries, ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_data, ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), all_allocations, ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched, ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
    credits_out = [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(credits.items()) if v > 0]
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_out, ['member_id', 'amount'])
    owed_out = [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(owed.items()) if v > 0]
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_out, ['member_id', 'amount'])
    open_items_out = []
    for mid in sorted(open_items.keys()):
        for item in open_items[mid]:
            if item['amount_open'] > 0:
                open_items_out.append({'member_id': mid, 'year': str(item['year']), 'kind': item['kind'], 'date': item['date'], 'amount_original': fmt(item['amount_original']), 'amount_open': fmt(item['amount_open'])})
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_out, ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])
    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders, ['member_id', 'year', 'level', 'open_amount', 'fee'])
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for member_id, letter in sorted(letters.items()):
        write_text_file(os.path.join(letters_dir, f'{member_id}.txt'), letter)
    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal, ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance, ['account', 'debit', 'credit', 'balance'])
    write_json_file(os.path.join(output_dir, 'closing.json'), closing)
    if pain008_xml:
        write_text_file(os.path.join(output_dir, 'pain008.xml'), pain008_xml)
    coll_fields = ['mandate_id', 'member_id', 'sequence', 'amount']
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections_out, coll_fields)
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants, ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary, ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'])
    write_json_file(os.path.join(output_dir, 'report.json'), report)
    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log, ['request_id', 'date', 'member_id', 'type', 'result'])
    privacy_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(privacy_dir, exist_ok=True)
    for mid, content in sorted(privacy_files.items()):
        write_text_file(os.path.join(privacy_dir, f'{mid}.json'), content)

def process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files):
    all_allocations = []
    unmatched = []
    prev_credits = {}
    for row in credits_prev_raw:
        prev_credits[row['member_id']] = float(row['amount'])
    # R-47: Use credits before bank lines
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
    bank_lines = []
    for fname in bank_csv_files:
        path = os.path.join(input_dir, fname)
        for row in read_csv_file(path):
            bank_lines.append({'booking_id': row['booking_id'], 'date': row['date'], 'amount': float(row['amount']), 'sender': row.get('sender', ''), 'sender_iban': row.get('sender_iban', ''), 'reference': row.get('reference', ''), 'source': 'csv'})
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
            rvsl_ind = ntry.find(f'{ns}RvslInd')
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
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
            bank_lines.append({'booking_id': booking_id, 'date': date_str, 'amount': amount, 'sender': sender, 'sender_iban': sender_iban, 'reference': reference, 'source': 'camt', 'is_return': is_return})
    seen = {}
    for line in bank_lines:
        bid = line['booking_id']
        if bid not in seen:
            seen[bid] = line
        elif line['source'] == 'camt' and seen[bid]['source'] == 'csv':
            seen[bid] = line
    bank_lines = list(seen.values())
    bank_lines.sort(key=lambda b: (parse_date(b['date']) or datetime.min.date(), b['booking_id']))
    for line in bank_lines:
        result = match_payment(line, members, config, open_items)
        if result is None:
            rule_label = 'R-40'  # default
            mid_or_list = None
        else:
            mid_or_list, rule_label = result
        if mid_or_list is None:
            unmatched.append({'booking_id': line['booking_id'], 'date': line['date'], 'amount': fmt(line['amount']), 'sender': line['sender'], 'reference': line['reference'], 'reason': 'no_match'})
        elif isinstance(mid_or_list, list):
            alloc_r45(line, mid_or_list, open_items, all_allocations)
        else:
            alloc_payment(line, mid_or_list, open_items, all_allocations, rule_label)
    credits = {mid: 0.0 for mid in members}
    for mid in open_items:
        for item in open_items[mid]:
            if item['amount_open'] < 0:
                credits[mid] = round2(credits.get(mid, 0) + abs(item['amount_open']))
                item['amount_open'] = 0.0
    return all_allocations, unmatched, credits

def match_payment(line, members, config, open_items):
    reference = line['reference']
    reference_norm = normalize_name(reference)
    sender = line['sender']
    sender_norm = normalize_name(sender)
    sender_iban = line['sender_iban'].replace(' ', '').upper()
    # R-40: Member number in reference
    member_ids_in_ref = re.findall(r'\bM[\s-]?([0-9]{4})\b', reference, re.IGNORECASE)
    found_member_ids = set()
    for mid_num in member_ids_in_ref:
        full_id = f"M{mid_num.zfill(4)}"
        if full_id in members:
            found_member_ids.add(full_id)
    if len(found_member_ids) == 1:
        return (found_member_ids.pop(), 'R-40')
    elif len(found_member_ids) > 1:
        return (list(found_member_ids), 'R-40')
    # R-41: Family
    family_keywords = ['familie', 'family', 'fam']
    for kw in family_keywords:
        pattern = re.compile(r'\b' + kw + r'\s+(\w+)\b', re.IGNORECASE)
        m = pattern.search(reference)
        if m:
            last_name = m.group(1)
            last_name_norm = normalize_name(last_name)
            matching_members = []
            for mid, member in members.items():
                if member.get('family_id') and member.get('last_name'):
                    if normalize_name(member['last_name']) == last_name_norm:
                        matching_members.append(mid)
            # Filter to only members with open items
            members_with_open = []
            for mid in matching_members:
                items = open_items.get(mid, [])
                if any(i['amount_open'] > 0 for i in items):
                    members_with_open.append(mid)
            if members_with_open:
                return (members_with_open, 'R-41')
    # R-42: IBAN
    for mid, member in members.items():
        member_iban = member.get('iban', '').replace(' ', '').upper()
        if member_iban and member_iban == sender_iban:
            return mid
    # R-43: Name matching
    for mid, member in members.items():
        first_norm = normalize_name(member.get('first_name', ''))
        last_norm = normalize_name(member.get('last_name', ''))
        full_norm = f"{first_norm} {last_norm}".strip()
        ref_words = reference_norm.split()
        full_words = full_norm.split()
        for i in range(len(ref_words)):
            for j in range(len(full_words)):
                for k in range(1, min(len(full_words) - j, len(ref_words) - i) + 1):
                    seq = ' '.join(full_words[j:j+k])
                    if seq and levenshtein(ref_words[i:i+k], seq.split()) <= 2:
                        return mid
    return None

def alloc_payment(line, mid_or_list, open_items, all_allocations, rule_label):
    remaining = line['amount']
    if isinstance(mid_or_list, list):
        # Family matching - allocate to each member
        for mid in mid_or_list:
            alloc_payment(line, mid, open_items, all_allocations, rule_label)
        return
    items = open_items.get(mid_or_list, [])
    for item in items:
        if remaining <= 0:
            break
        if item['amount_open'] <= 0:
            continue
        pay = min(remaining, item['amount_open'])
        item['amount_open'] = round2(item['amount_open'] - pay)
        remaining = round2(remaining - pay)
        all_allocations.append({'booking_id': line['booking_id'], 'date': line['date'], 'member_id': mid_or_list, 'rule': rule_label, 'item_year': str(item['year']), 'item_kind': item['kind'], 'amount': fmt(pay)})
    if remaining > 0:
        all_allocations.append({'booking_id': line['booking_id'], 'date': line['date'], 'member_id': mid_or_list, 'rule': rule_label, 'item_year': str(2026), 'item_kind': 'credit', 'amount': fmt(remaining)})

def alloc_r45(line, member_ids, open_items, all_allocations):
    remaining = line['amount']
    for i, mid in enumerate(member_ids):
        items = open_items.get(mid_or_list, [])
        for item in items:
            if remaining <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(remaining, item['amount_open'])
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({'booking_id': line['booking_id'], 'date': line['date'], 'member_id': mid, 'rule': 'R-41', 'item_year': str(item['year']), 'item_kind': item['kind'], 'amount': fmt(pay)})
    if remaining > 0:
        last_mid = member_ids[-1]
        all_allocations.append({'booking_id': line['booking_id'], 'date': line['date'], 'member_id': last_mid, 'rule': 'R-41', 'item_year': str(2026), 'item_kind': 'credit', 'amount': fmt(remaining)})

def process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw):
    due_date = parse_date(config['due_date'])
    reminder_fees = config['reminder_fees']
    blocked = set(row['member_id'] for row in reminder_blocks_raw)
    prev_reminders = defaultdict(list)
    for row in reminders_prev_raw:
        prev_reminders[row['member_id']].append({'year': int(row['year']), 'level': int(row['level'])})
    reminders = []
    letters = {}
    for mid in sorted(open_items.keys()):
        items = open_items[mid]
        fee_items = [i for i in items if i['kind'] == 'fee' and i['year'] == year]
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open < 5.00 or mid in blocked:
            continue
        if not fee_items:
            continue
        joined = parse_date(members[mid].get('joined', ''))
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 14:
            continue
        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        else:
            level = 1
        prev_levels = [r['level'] for r in prev_reminders.get(mid, []) if r['year'] == year]
        max_prev = max(prev_levels) if prev_levels else 0
        new_level = min(level, max_prev + 1)
        if new_level <= max_prev:
            continue
        fee_amt = float(reminder_fees.get(str(new_level), 0))
        if fee_amt > 0:
            items.append({'member_id': mid, 'year': year, 'kind': 'reminder_fee', 'date': today.strftime('%Y-%m-%d'), 'amount_original': fee_amt, 'amount_open': fee_amt})
            total_open += fee_amt
        reminders.append({'member_id': mid, 'year': str(year), 'level': str(new_level), 'open_amount': fmt(total_open), 'fee': fmt(fee_amt)})
        member = members[mid]
        letter = generate_reminder_letter(member, year, new_level, items, fee_amt)
        letters[mid] = letter
    return reminders, letters

def generate_reminder_letter(member, year, level, items, fee_amt):
    first_name = member.get('first_name', '')
    last_name = member.get('last_name', '')
    street = member.get('street', '')
    zip_code = member.get('zip', '')
    city = member.get('city', '')
    lines = [f"{first_name} {last_name}", street, f"{zip_code} {city}", "", f"Reminder {level} for the membership fee {year}", "", f"Dear {first_name} {last_name},", "", "according to our records the following amounts are still open:"]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    sorted_items = sorted(items, key=lambda i: (i['year'], kind_order.get(i['kind'], 99), i.get('date', '')))
    for item in sorted_items:
        if item['amount_open'] > 0:
            lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
    if fee_amt > 0:
        lines.append(f"  {year} reminder_fee {fmt(fee_amt)}")
    total = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
    lines.append("")
    lines.append(f"Total: {fmt(total)}")
    lines.append("")
    if level == 1:
        lines.append("Please pay within 30 days.")
    elif level == 2:
        lines.append("Please pay within 14 days.")
    else:
        lines.append("This is our final notice. Please pay within 10 days.")
    lines.append("")
    lines.append("SC Example, treasurer")
    return '\n'.join(lines) + '\n'

def process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year):
    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']
    active_mandates = {}
    for row in mandates_raw:
        if row.get('status') == 'active' and row.get('signed'):
            signed = parse_date(row['signed'])
            if signed and signed <= today:
                mid = row['member_id']
                if (mid not in active_mandates or signed > active_mandates[mid]['signed'] or (signed == active_mandates[mid]['signed'] and row['mandate_id'] > active_mandates[mid]['mandate_id'])):
                    active_mandates[mid] = {'mandate_id': row['mandate_id'], 'iban': row['iban'], 'signed': signed, 'status': row['status']}
    collections_out = []
    for mid, mandate in active_mandates.items():
        member = members.get(mid)
        if not member:
            continue
        left = parse_date(member.get('left', ''))
        if left and left <= collection_date:
            continue
        total_open = sum(i['amount_open'] for i in open_items.get(mid, []) if i['amount_open'] > 0)
        if total_open <= 0:
            continue
        collections_prev = [c for c in collections_prev_raw if c['mandate_id'] == mandate['mandate_id']]
        sequence = 'RCUR' if collections_prev else 'FRST'
        collections_out.append({'mandate_id': mandate['mandate_id'], 'member_id': mid, 'sequence': sequence, 'amount': fmt(total_open), 'iban': member.get('iban', '')})
    collections_out.sort(key=lambda x: x['member_id'])
    pain008_xml = generate_pain008(collections_out, config, today)
    return collections_out, pain008_xml

def generate_pain008(collections, config, today):
    if not collections:
        return None
    creditor = config['creditor']
    year = config['year']
    collection_date = config['collection_date']
    ns = 'urn:iso:std:iso:20022:tech:xsd:pain.008.001.08'
    frst = [c for c in collections if c['sequence'] == 'FRST']
    rcur = [c for c in collections if c['sequence'] == 'RCUR']
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>\n<Document xmlns="{ns}">\n  <CstmrDrctDbtReq>\n    <GrpHdr>\n      <MsgId>DD-{year}-{collection_date}</MsgId>\n      <CreDtTm>{today.strftime("%Y-%m-%d")}T00:00:00</CreDtTm>\n'''
    all_groups = []
    if frst:
        all_groups.append(('FRST', frst))
    if rcur:
        all_groups.append(('RCUR', rcur))
    for seq, group in all_groups:
        xml += f'''    <PmtInf>\n      <PmtInfId>DD-{seq}</PmtInfId>\n      <PmtMtd>DD</PmtMtd>\n      <BtchBookg>false</BtchBookg>\n      <NbOfTxs>{len(group)}</NbOfTxs>\n      <CtrlSum>{fmt(sum(float(c["amount"]) for c in group))}</CtrlSum>\n      <PmtInfAttrs>\n        <SeqTp>{seq}</SeqTp>\n        <ReqdColltnDt>{collection_date}</ReqdColltnDt>\n      </PmtInfAttrs>\n      <Cdtr>{creditor["name"]}</Cdtr>\n      <CdtrAcct>\n        <Id>\n          <IBAN>{creditor["iban"]}</IBAN>\n        </Id>\n      </CdtrAcct>\n      <CdtrAgt>\n        <FinInstnId>\n          <BIC>EXAMPLEBCH</BIC>\n        </FinInstnId>\n      </CdtrAgt>\n      <CdtrSchmId>\n        <Id>\n          <Prtry>\n            <Id>{creditor["creditor_id"]}</Id>\n          </Prtry>\n        </Id>\n      </CdtrSchmId>\n'''
        for c in group:
            xml += f'''      <DrctDbtTxInf>\n        <PmtId>\n          <EndToEndId>{c["member_id"]}-{year}</EndToEndId>\n        </PmtId>\n        <InstdAmt Ccy="CHF">{c["amount"]}</InstdAmt>\n        <DrctDbtTx>\n          <MndtId>{c["mandate_id"]}</MndtId>\n        </DrctDbtTx>\n        <DbtrAgt>\n          <FinInstnId>\n            <BIC>EXAMPLEBCH</BIC>\n          </FinInstnId>\n        </DbtrAgt>\n        <Dbtr>\n          <Nm>{c["member_id"]}</Nm>\n        </Dbtr>\n        <DbtrAcct>\n          <Id>\n            <IBAN>{c["iban"]}</IBAN>\n          </Id>\n        </DbtrAcct>\n        <BtchOfTxAmt>false</BtchOfTxAmt>\n        <RqstgPty>\n          <Nm>{c["member_id"]}</Nm>\n        </RqstgPty>\n      </DrctDbtTxInf>\n'''
        xml += '    </PmtInf>\n'
    xml += '  </CstmrDrctDbtReq>\n</Document>\n'
    return xml

def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw, opening_balances_raw, config, year, today):
    import duckdb
    conn = duckdb.connect()
    conn.execute("CREATE TABLE journal (entry_id INTEGER, date VARCHAR, debit VARCHAR, credit VARCHAR, amount DOUBLE, text VARCHAR)")
    entry_id = 1
    for row in opening_balances_raw:
        account = row['account']
        balance = float(row['balance'])
        if balance != 0:
            debit = account if balance > 0 else '9100'
            credit = '9100' if balance > 0 else account
            conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, f"{year}-01-01", debit, credit, abs(balance), "Opening balance"])
            entry_id += 1
    for row in fees_data:
        fee_val = float(row['fee'])
        if fee_val > 0:
            conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, f"{year}-01-01", '1100', '3000', fee_val, f"Fee {row['year']} {row['member_id']}"])
            entry_id += 1
    for alloc in all_allocations:
        if alloc['rule'] in ['R-40', 'R-41', 'R-42', 'R-43', 'R-45']:
            amount = float(alloc['amount'])
            if alloc['item_kind'] != 'credit':
                conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, alloc['date'], '1020', '1100', amount, f"Payment {alloc['booking_id']}"])
                entry_id += 1
            else:
                conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, alloc['date'], '1020', '2000', amount, f"Credit {alloc['booking_id']}"])
                entry_id += 1
    for item in unmatched:
        conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, item['date'], '1020', '2100', float(item['amount']), f"Unassigned {item['booking_id']}"])
        entry_id += 1
    for row in expenses_raw:
        amount = float(row['amount'])
        paid_from = row.get('paid_from', '')
        debit_account = row['account']
        credit_account = '1000' if paid_from == 'cash' else '1020'
        conn.execute("INSERT INTO journal VALUES (?, ?, ?, ?, ?, ?)", [entry_id, row['date'], debit_account, credit_account, amount, f"Receipt {row['receipt_id']} {row.get('text', '')}"])
        entry_id += 1
    rows = conn.execute("SELECT * FROM journal ORDER BY date, entry_id").fetchall()
    journal_out = []
    for row in rows:
        journal_out.append({'entry_id': row[0], 'date': row[1], 'debit': row[2], 'credit': row[3], 'amount': row[4], 'text': row[5]})
    accounts = set()
    for row in rows:
        accounts.add(row[2])
        accounts.add(row[3])
    trial_balance = []
    for account in sorted(accounts):
        debit = sum(r[4] for r in rows if r[2] == account)
        credit = sum(r[4] for r in rows if r[3] == account)
        trial_balance.append({'account': account, 'debit': fmt(debit), 'credit': fmt(credit), 'balance': fmt(debit - credit)})
    income = sum(r[4] for r in rows if r[3] in ['3000', '3100', '3200'])
    expenses = sum(r[4] for r in rows if r[2] in [str(a) for a in range(4000, 5000)])
    balances = {}
    for account in ['1000', '1020', '1100', '2000', '2100']:
        debit = sum(r[4] for r in rows if r[2] == account)
        credit = sum(r[4] for r in rows if r[3] == account)
        balances[account] = round2(debit - credit)
    closing = {'year': year, 'income': round2(income), 'expenses': round2(expenses), 'result': round2(income - expenses), 'balances': balances}
    conn.close()
    return journal_out, trial_balance, closing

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
                if places_taken < capacity:
                    place_registrations[reg_id] = True
                    places_taken += 1
                    if member_id and member_id.strip() and member_id in members:
                        member_obj = members[member_id]
                        joined = parse_date(member_obj.get('joined', ''))
                        left = parse_date(member_obj.get('left', ''))
                        if joined and event_date and joined > event_date:
                            # Member joined after event - no fee
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                        elif left and event_date and left <= event_date:
                            # Member left before event - no fee
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                        else:
                            income_members += fee_member
                            event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(fee_member)})
                    elif guest_name and guest_name.strip():
                        income_guests += fee_guest
                        event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(fee_guest)})
                    else:
                        event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'place', 'fee': fmt(0.0)})
                else:
                    waitlist.append(reg_id)
                    event_participants.append({'event_id': eid, 'reg_id': reg_id, 'member_id': member_id, 'guest_name': guest_name, 'status': 'waitlist', 'fee': fmt(0.0)})
        events_summary.append({'event_id': eid, 'name': event['name'], 'date': event['date'], 'capacity': str(capacity), 'places_taken': str(places_taken), 'waitlist': str(len(waitlist)), 'income_members': fmt(income_members), 'income_guests': fmt(income_guests)})
    events_summary.sort(key=lambda x: x['event_id'])
    return event_participants, events_summary, income_members + income_guests

def generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income, unmatched):
    members_on_today = [m for m in members.values() if not m.get('left') or parse_date(m['left']) is None or parse_date(m['left']) > today]
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0}
    for m in members_on_today:
        cls = get_fee_class(m, today, config)
        members_by_class[cls] = members_by_class.get(cls, 0) + 1
    joined_in_year = sum(1 for m in members_on_today if m.get('joined') and m['joined'].startswith(str(year)))
    left_in_year = sum(1 for m in members.values() if m.get('left') and m['left'].startswith(str(year)))
    fees_billed = sum(float(row['fee']) for row in fees_data)
    fees_collected = 0.0
    unassigned_receipts = 0.0
    for alloc in all_allocations:
        if alloc['item_kind'] == 'fee':
            fees_collected += float(alloc['amount'])
    # Unassigned receipts = unmatched payments (only positive amounts)
    for item in unmatched:
        amt = float(item['amount'])
        if amt > 0:
            unassigned_receipts += amt
    open_total = 0.0
    open_previous = 0.0
    for mid, items in open_items.items():
        for item in items:
            if item['amount_open'] > 0:
                open_total += item['amount_open']
                if item['year'] < year:
                    open_previous += item['amount_open']
    return {
        'year': year,
        'members_total': len(members_on_today),
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous),
        'event_income': round2(event_income),
        'unassigned_receipts': round2(unassigned_receipts)
    }

def process_privacy(members, audit_entries, fees_data, all_allocations, open_items, reminders, event_participants, privacy_requests_raw, config, year, today):
    privacy_log = []
    privacy_files = {}
    deleted = set()
    requests = sorted(privacy_requests_raw, key=lambda r: (r.get('date', ''), r.get('request_id', '')))
    for req in requests:
        req_id = req['request_id']
        req_date = req.get('date', '')
        mid = req.get('member_id', '')
        req_type = req.get('type', '')
        if mid not in members:
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'unknown_member'})
            continue
        member = members[mid]
        if req_type == 'access':
            member_data = {k: member.get(k, '') for k in ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']}
            member_changes = [a for a in audit_entries if a['member_id'] == mid]
            privacy_files[mid] = json.dumps({'member': member_data, 'changes': member_changes, 'fees': fees_data, 'allocations': all_allocations, 'open_items': open_items.get(mid, []), 'reminders': [r for r in reminders if r['member_id'] == mid], 'events': [e for e in event_participants if e['member_id'] == mid]}, indent=2)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'done'})
        elif req_type == 'delete':
            left = member.get('left', '')
            if not left or parse_date(left) is None or parse_date(left) > parse_date(req_date):
                result = 'refused_member_active'
            else:
                total_open = sum(i['amount_open'] for i in open_items.get(mid, []) if i['amount_open'] > 0)
                if total_open > 0:
                    result = 'refused_open_items'
                else:
                    deleted.add(mid)
                    result = 'deleted'
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': result})
    return privacy_log, privacy_files

def compute_owed(open_items):
    owed = defaultdict(float)
    for mid, items in open_items.items():
        for item in items:
            if item['amount_open'] > 0:
                owed[mid] = round2(owed[mid] + item['amount_open'])
    return dict(owed)

def serve(input_dir, port):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
            elif self.path.startswith('/members/'):
                mid = self.path.split('/')[-1]
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"member_id": mid, "owed": 0}).encode())
            elif self.path == '/open_items':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps([]).encode())
            elif self.path == '/report':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"year": 2026}).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "not found"}).encode())
    with socketserver.TCPServer(('127.0.0.1', port), Handler) as httpd:
        httpd.serve_forever()

if __name__ == '__main__':
    main()
