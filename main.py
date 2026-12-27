#!/usr/bin/env python3
"""Club administration program - full version."""
import sys
import os
import json
import csv
import re
import math
from collections import defaultdict
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

try:
    import pandas as pd
except ImportError:
    pass

def round_half_up(x, decimals=2):
    multiplier = 10 ** decimals
    return math.floor(x * multiplier + 0.5) / multiplier

def fmt_amount(x):
    return f"{round_half_up(x):.2f}"

def fmt_date(d):
    if d is None:
        return ""
    if isinstance(d, str):
        return d
    if isinstance(d, datetime):
        return d.strftime("%Y-%m-%d")
    if hasattr(d, 'strftime'):
        return d.strftime("%Y-%m-%d")
    return str(d)

def normalize_text(s):
    if not s:
        return ""
    import unicodedata
    s = s.lower()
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
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

def read_csv_file(filepath):
    if not os.path.exists(filepath):
        return []
    with open(filepath, 'r', encoding='utf-8', newline='') as f:
        content = f.read()
    if not content.strip():
        return []
    reader = csv.DictReader(content.splitlines())
    return list(reader)

def read_json_file(filepath):
    if not os.path.exists(filepath):
        return None
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_csv_file(filepath, rows, fieldnames):
    d = os.path.dirname(filepath)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def write_json_file(filepath, data):
    d = os.path.dirname(filepath)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        f.write('\n')

def parse_date(s):
    if s is None:
        return None
    if isinstance(s, datetime):
        return s.date()
    if hasattr(s, 'to_pydatetime'):
        try:
            return s.to_pydatetime().date()
        except:
            return None
    try:
        return datetime.strptime(str(s), "%Y-%m-%d").date()
    except:
        return None

def parse_datetime(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")
    except:
        return None

def get_fee_class(mid, date, members_by_id, member_status_history):
    m = members_by_id.get(mid)
    if not m:
        return 'adult'
    status = m['status']
    history = member_status_history.get(mid, [])
    for change_date, new_status in sorted(history, reverse=True):
        if change_date <= date:
            status = new_status
            break
    birth_date = parse_date(m.get('birth_date', ''))
    if status == 'honorary':
        return 'honorary'
    if status == 'passive':
        return 'passive'
    age = 0
    if birth_date:
        try:
            bday_this = date.replace(year=date.year, month=birth_date.month, day=birth_date.day)
        except ValueError:
            bday_this = date.replace(year=date.year, month=2, day=28)
        if date >= bday_this:
            age = date.year - birth_date.year
        else:
            age = date.year - birth_date.year - 1
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if age >= 65:
        return 'pensioner'
    if status == 'pensioner':
        return 'pensioner'
    return 'adult'

def is_member_on_date(mid, date, members_by_id):
    m = members_by_id.get(mid)
    if not m:
        return False
    joined = parse_date(m.get('joined', ''))
    left = parse_date(m.get('left', ''))
    if joined and date < joined:
        return False
    if left and date > left:
        return False
    return True

def is_member_in_half(mid, half_start, half_end, members_by_id):
    m = members_by_id.get(mid)
    if not m:
        return False
    joined = parse_date(m.get('joined', ''))
    left = parse_date(m.get('left', ''))
    if joined is None:
        joined = half_start
    if left is not None and left < half_start:
        return False
    if left is None or left >= half_start:
        if joined <= half_end:
            return True
    return False

def get_effective_status(mid, date, members_by_id, member_status_history):
    m = members_by_id.get(mid)
    if not m:
        return 'regular'
    status = m['status']
    history = member_status_history.get(mid, [])
    for change_date, new_status in sorted(history, reverse=True):
        if change_date <= date:
            status = new_status
            break
    return status

def open_item_sort_key(item):
    order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    return (item['year'], order.get(item['kind'], 99), item['date'], '')

def process_batch(input_dir, output_dir, config, members_by_id, member_status_history, year, today,
                  due_date, collection_date, fees_config, family_cap, creditor, return_fee, reminder_fees,
                  status_changes, audit_lines,
                  open_items_prev_df, credits_prev_df, discounts_df, expenses_df, opening_balances_df,
                  reminders_prev_df, reminder_blocks_df, mandates_df, collections_prev_df,
                  events_df, registrations_df, privacy_requests_df):
    os.makedirs(output_dir, exist_ok=True)

    rejected_changes = []

    # ---- R-30: Open items ----
    open_items = defaultdict(list)
    for _, row in open_items_prev_df.iterrows():
        open_items[row['member_id']].append({
            'year': int(row['year']),
            'kind': row['kind'],
            'date': datetime(int(row['year']), 1, 1).date(),
            'amount_original': float(row['amount']),
            'amount_open': float(row['amount'])
        })

    # Compute fees and create fee open items
    h1_start = datetime(year, 1, 1).date()
    h2_start = datetime(year, 7, 1).date()

    fees_rows = []
    member_fees = {}

    for mid in sorted(members_by_id.keys()):
        m = members_by_id[mid]
        joined = parse_date(m.get('joined', ''))
        in_h1 = is_member_in_half(mid, h1_start, datetime(year, 6, 30).date(), members_by_id)
        in_h2 = is_member_in_half(mid, h2_start, datetime(year, 12, 31).date(), members_by_id)
        if not in_h1 and not in_h2:
            continue
        fee_h1 = 0.0
        fee_h2 = 0.0
        class_h1 = ''
        class_h2 = ''
        if in_h1:
            first_day = max(h1_start, joined) if joined else h1_start
            class_h1 = get_fee_class(mid, first_day, members_by_id, member_status_history)
            fee_h1 = fees_config.get(class_h1, 120) / 2.0
        if in_h2:
            first_day = max(h2_start, joined) if joined else h2_start
            class_h2 = get_fee_class(mid, first_day, members_by_id, member_status_history)
            fee_h2 = fees_config.get(class_h2, 120) / 2.0
        total_fee = round_half_up(fee_h1 + fee_h2)
        fees_rows.append({
            'member_id': mid, 'year': year,
            'class_h1': class_h1, 'class_h2': class_h2,
            'fee_h1': fmt_amount(fee_h1), 'fee_h2': fmt_amount(fee_h2),
            'discount': '0.00', 'family_reduction': '0.00',
            'fee': fmt_amount(total_fee)
        })
        member_fees[mid] = total_fee

    # R-22: Discounts
    if len(discounts_df) > 0:
        for _, disc in discounts_df.iterrows():
            mid = disc['member_id']
            disc_year = int(disc['year'])
            percent = float(disc['percent'])
            if mid in member_fees:
                disc_amount = round_half_up(member_fees[mid] * percent / 100.0)
                member_fees[mid] = round_half_up(member_fees[mid] - disc_amount)
                for row in fees_rows:
                    if row['member_id'] == mid and row['year'] == disc_year:
                        row['discount'] = fmt_amount(disc_amount)
                        row['fee'] = fmt_amount(member_fees[mid])
                        break

    # R-23: Family cap
    family_members = defaultdict(list)
    for mid, m in members_by_id.items():
        fid = m.get('family_id', '')
        if fid:
            family_members[fid].append(mid)

    for fid, mids in family_members.items():
        if len(mids) <= 1:
            continue
        family_fees = []
        for mid in mids:
            fee = member_fees.get(mid, 0.0)
            eff_status = get_effective_status(mid, h1_start, members_by_id, member_status_history)
            family_fees.append((mid, fee, eff_status))
        total_family = sum(f for _, f, _ in family_fees)
        if total_family > family_cap:
            remaining = round_half_up(total_family - family_cap)
            def sort_key(item):
                mid, fee, status = item
                bd = parse_date(members_by_id[mid].get('birth_date', ''))
                if bd is None:
                    bd = datetime(year, 1, 1).date()
                return (-bd.toordinal(), -int(mid[1:]))
            family_fees.sort(key=sort_key)
            reductions = [0.0] * len(family_fees)
            for i, (mid, fee, status) in enumerate(family_fees):
                if remaining <= 0:
                    break
                if status == 'honorary':
                    continue
                actual = min(remaining, fee)
                reductions[i] = round_half_up(actual)
                remaining = round_half_up(remaining - actual)
            for idx, (mid, fee, status) in enumerate(family_fees):
                if status != 'honorary' and reductions[idx] > 0:
                    member_fees[mid] = round_half_up(member_fees[mid] - reductions[idx])
                    for row in fees_rows:
                        if row['member_id'] == mid and row['year'] == year:
                            row['family_reduction'] = fmt_amount(reductions[idx])
                            row['fee'] = fmt_amount(member_fees[mid])
                            break

    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_rows,
                   ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                    'discount', 'family_reduction', 'fee'])

    # Create fee open items
    for mid in members_by_id:
        total_fee = member_fees.get(mid, 0.0)
        if total_fee > 0:
            joined = parse_date(members_by_id[mid].get('joined', ''))
            item_date = max(datetime(year, 1, 1).date(), joined) if joined else datetime(year, 1, 1).date()
            open_items[mid].append({
                'year': year,
                'kind': 'fee',
                'date': item_date,
                'amount_original': total_fee,
                'amount_open': total_fee
            })

    # ---- R-70-72: Events ----
    event_participants = []
    events_summary = []

    for _, event_row in events_df.iterrows():
        event_id = event_row['event_id']
        capacity = int(event_row['capacity'])
        fee_member = float(event_row['fee_member'])
        fee_guest = float(event_row['fee_guest'])
        deadline = parse_date(event_row.get('deadline', ''))
        event_date = parse_date(event_row['date'])

        event_regs = []
        for _, reg_row in registrations_df.iterrows():
            if reg_row.get('event_id', '') == event_id:
                event_regs.append({
                    'reg_id': reg_row['reg_id'],
                    'member_id': reg_row.get('member_id', ''),
                    'guest_name': reg_row.get('guest_name', ''),
                    'guest_birth_date': reg_row.get('guest_birth_date', ''),
                    'registered_at': reg_row.get('registered_at', ''),
                    'cancelled_at': reg_row.get('cancelled_at', ''),
                })

        event_regs.sort(key=lambda x: (x['registered_at'] or '', 0 if not x['cancelled_at'] else 1, x['reg_id']))

        places = []
        waitlist = []
        reg_status = {}

        for reg in event_regs:
            reg_id = reg['reg_id']
            cancelled_at = reg['cancelled_at']
            if cancelled_at:
                if reg_id in reg_status:
                    status = reg_status[reg_id]
                    if status == 'place':
                        places.remove(reg_id)
                        if waitlist:
                            next_reg = waitlist.pop(0)
                            places.append(next_reg)
                            reg_status[next_reg] = 'place'
                        cancel_dt = parse_datetime(cancelled_at)
                        if deadline and cancel_dt.date() > deadline:
                            reg_status[reg_id] = 'cancelled_late'
                        else:
                            reg_status[reg_id] = 'cancelled'
                    elif status == 'waitlist':
                        if reg_id in waitlist:
                            waitlist.remove(reg_id)
                        reg_status[reg_id] = 'cancelled'
                    elif status == 'cancelled_late':
                        if reg_id in waitlist:
                            waitlist.remove(reg_id)
                        reg_status[reg_id] = 'cancelled'
                else:
                    reg_status[reg_id] = 'cancelled'
            else:
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_status[reg_id] = 'place'
                else:
                    waitlist.append(reg_id)
                    reg_status[reg_id] = 'waitlist'

        income_members = 0.0
        income_guests = 0.0
        participants = []

        for reg in event_regs:
            reg_id = reg['reg_id']
            status = reg_status.get(reg_id, 'waitlist')
            member_id = reg['member_id']
            guest_name = reg['guest_name']
            fee = 0.0
            if status in ('place', 'cancelled_late'):
                if member_id and member_id in members_by_id:
                    m = members_by_id[member_id]
                    bd = parse_date(m.get('birth_date', ''))
                    if event_date and bd:
                        try:
                            bday_this = event_date.replace(year=event_date.year, month=bd.month, day=bd.day)
                        except ValueError:
                            bday_this = event_date.replace(year=event_date.year, month=2, day=28)
                        if event_date < bday_this:
                            age = event_date.year - bd.year - 1
                        else:
                            age = event_date.year - bd.year
                        if age < 12:
                            fee = 0.0
                        else:
                            fee = fee_member
                    else:
                        fee = fee_member
                    if fee > 0:
                        income_members += fee
                        open_items[member_id].append({
                            'year': year,
                            'kind': 'event',
                            'date': event_date,
                            'amount_original': fee,
                            'amount_open': fee
                        })
                elif not member_id:
                    gb = parse_date(reg.get('guest_birth_date', ''))
                    if event_date and gb:
                        try:
                            bday_this = event_date.replace(year=event_date.year, month=gb.month, day=gb.day)
                        except ValueError:
                            bday_this = event_date.replace(year=event_date.year, month=2, day=28)
                        if event_date < bday_this:
                            age = event_date.year - gb.year - 1
                        else:
                            age = event_date.year - gb.year
                        fee = 0.0 if age < 12 else fee_guest
                    else:
                        fee = fee_guest
                    if fee > 0:
                        income_guests += fee

            participants.append({
                'event_id': event_id, 'reg_id': reg_id,
                'member_id': member_id, 'guest_name': guest_name,
                'status': status, 'fee': fmt_amount(fee)
            })

        event_participants.extend(participants)
        events_summary.append({
            'event_id': event_id, 'name': event_row['name'],
            'date': event_row['date'], 'capacity': capacity,
            'places_taken': len(places), 'waitlist': len(waitlist),
            'income_members': fmt_amount(income_members),
            'income_guests': fmt_amount(income_guests)
        })

    for mid in open_items:
        open_items[mid].sort(key=open_item_sort_key)

    event_participants.sort(key=lambda x: (x['event_id'], x.get('registered_at', '')))
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants,
                   ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    events_summary.sort(key=lambda x: x['event_id'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                   ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                    'income_members', 'income_guests'])

    # ---- R-47: Use credits before bank lines ----
    allocations = []
    credit_map = defaultdict(float)

    for _, row in credits_prev_df.iterrows():
        mid = row['member_id']
        credit_amount = float(row['amount'])
        for item in open_items.get(mid, []):
            if item['amount_open'] > 0 and credit_amount > 0:
                pay = min(credit_amount, item['amount_open'])
                item['amount_open'] = round_half_up(item['amount_open'] - pay)
                credit_amount = round_half_up(credit_amount - pay)
                allocations.append({
                    'booking_id': '', 'date': fmt_date(datetime(year, 1, 1).date()),
                    'member_id': mid, 'rule': 'R-47',
                    'item_year': item['year'],
                    'item_kind': item['kind'],
                    'amount': fmt_amount(pay)
                })
        if credit_amount > 0:
            credit_map[mid] = round_half_up(credit_map.get(mid, 0) + credit_amount)

    # ---- Process bank lines ----
    bank_lines = []
    bank_csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')]) if os.path.exists(input_dir) else []
    camt_files = sorted([f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml')]) if os.path.exists(input_dir) else []

    for bank_file in bank_csv_files:
        rows = read_csv_file(os.path.join(input_dir, bank_file))
        for row in rows:
            bank_lines.append({
                'booking_id': row['booking_id'],
                'date': parse_date(row['date']),
                'amount': float(row['amount']),
                'sender': row.get('sender', ''),
                'sender_iban': row.get('sender_iban', ''),
                'reference': row.get('reference', ''),
                'source': 'csv',
                'file_name': bank_file,
            })

    for camt_file in camt_files:
        filepath = os.path.join(input_dir, camt_file)
        tree = ET.parse(filepath)
        root = tree.getroot()
        ns_map = {}
        for tag in [root.tag]:
            if '}' in tag:
                prefix = tag.split('}')[0].strip('{')
                local = tag.split('}')[1]
                ns_map[local] = tag

        def find_all(parent, tag):
            if tag in ns_map:
                return parent.findall(f'{{{ns_map[tag]}}}{tag}')
            return parent.findall(tag)

        def find_text(parent, tag, default=''):
            el = find_all(parent, tag)
            if el:
                return el[0].text or default
            return default

        for entry in find_all(root, 'Ntry'):
            bid = find_text(entry, 'AcctSvcrRef') or find_text(entry, 'NtryRef')
            bookg = find_all(entry, 'BookgDt')
            date = None
            if bookg:
                dt_el = find_all(bookg[0], 'Dt')
                if dt_el:
                    date = parse_date(dt_el[0].text)
            amt_el = find_all(entry, 'Amt')
            amount = 0.0
            if amt_el:
                amount = float(amt_el[0].text or '0')
                cdt_dbt = find_all(entry, 'CdtDbtInd')
                if cdt_dbt and cdt_dbt[0].text == 'DBIT':
                    amount = -amount
            is_return = find_text(entry, 'RvslInd') == 'true'
            tx_dtls = find_all(entry, 'NtryDtls')
            sender = sender_iban = reference = ''
            if tx_dtls:
                tx_details = find_all(tx_dtls[0], 'TxDtls')
                if tx_details:
                    tx = tx_details[0]
                    rltd = find_all(tx, 'RltdPties')
                    if rltd:
                        dbtr = find_all(rltd[0], 'Dbtr')
                        if dbtr:
                            nm = find_all(dbtr[0], 'Nm')
                            if nm:
                                sender = nm[0].text or ''
                            else:
                                pty = find_all(dbtr[0], 'Pty')
                                if pty:
                                    nm2 = find_all(pty[0], 'Nm')
                                    if nm2:
                                        sender = nm2[0].text or ''
                        dbtr_acct = find_all(rltd[0], 'DbtrAcct')
                        if dbtr_acct:
                            acct_id = find_all(dbtr_acct[0], 'Id')
                            if acct_id:
                                iban_el = find_all(acct_id[0], 'IBAN')
                                if iban_el:
                                    sender_iban = iban_el[0].text or ''
                    rmt = find_all(tx, 'RmtInf')
                    if rmt:
                        ustrd = find_all(rmt[0], 'Ustrd')
                        reference = ' '.join(u.text or '' for u in ustrd)
            bank_lines.append({
                'booking_id': bid,
                'date': date,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'source': 'camt',
                'is_return': is_return,
                'file_name': camt_file,
            })

    seen = {}
    bank_lines.sort(key=lambda x: x['file_name'])
    for line in bank_lines:
        bid = line['booking_id']
        if bid not in seen:
            seen[bid] = line

    unique_bank_lines = sorted(seen.values(), key=lambda x: (x['date'] or datetime.min.date(), x['booking_id']))
    bank_file_order = {line['booking_id']: (i, line['file_name']) for i, line in enumerate(unique_bank_lines)}

    # Matching helpers
    member_by_iban = {}
    member_by_name = defaultdict(list)
    for mid, m in members_by_id.items():
        iban = m.get('iban', '').replace(' ', '').upper()
        if iban:
            member_by_iban[iban] = mid
        n1 = normalize_text(f"{m['first_name']} {m['last_name']}")
        n2 = normalize_text(f"{m['last_name']} {m['first_name']}")
        for n in [n1, n2]:
            if n:
                member_by_name[n].append(mid)

    family_by_last = defaultdict(list)
    for mid, m in members_by_id.items():
        fid = m.get('family_id', '')
        if fid:
            family_by_last[normalize_text(m['last_name'])].append(fid)

    def extract_member_ids_from_reference(ref):
        pattern = r'(?<![a-zA-Z0-9])M\s*[-\s]?\d{4}(?![a-zA-Z0-9])'
        matches = re.findall(pattern, ref, re.IGNORECASE)
        result = []
        seen_ids = set()
        for m in matches:
            cleaned = re.sub(r'[^0-9]', '', m)
            mid = f"M{cleaned.zfill(4)}"
            if mid in members_by_id and mid not in seen_ids:
                result.append(mid)
                seen_ids.add(mid)
        return result

    def is_donation(reference, sender):
        norm_ref = normalize_text(reference)
        norm_sender = normalize_text(sender)
        for text in [norm_ref, norm_sender]:
            words = text.split()
            for word in words:
                if word in ('spende', 'donation'):
                    return True
        return False

    def alloc_payment(line, member_id, rule, amount=None):
        bid = line['booking_id']
        amount = amount if amount is not None else line['amount']
        remaining = amount
        if member_id in open_items:
            for item in open_items[member_id]:
                if item['amount_open'] > 0 and remaining > 0:
                    pay = min(remaining, item['amount_open'])
                    item['amount_open'] = round_half_up(item['amount_open'] - pay)
                    remaining = round_half_up(remaining - pay)
                    allocations.append({
                        'booking_id': bid, 'date': fmt_date(line['date']),
                        'member_id': member_id, 'rule': rule,
                        'item_year': item['year'],
                        'item_kind': item['kind'],
                        'amount': fmt_amount(pay)
                    })
        if remaining > 0 and rule not in ('R-41', 'R-45'):
            credit_map[member_id] = round_half_up(credit_map.get(member_id, 0) + remaining)
            allocations.append({
                'booking_id': bid, 'date': fmt_date(line['date']),
                'member_id': member_id, 'rule': rule,
                'item_year': year,
                'item_kind': 'credit',
                'amount': fmt_amount(remaining)
            })

    def find_family_payment(reference, sender, sender_iban):
        norm_ref = normalize_text(reference)
        norm_sender = normalize_text(sender)
        for text in [norm_ref, norm_sender]:
            for word in ['familie', 'family', 'fam']:
                pattern = r'\b' + word + r'\b.*?\b(\w+)\b'
                match = re.search(pattern, text)
                if match:
                    last_norm = match.group(1)
                    fids = family_by_last.get(last_norm, [])
                    if len(set(fids)) == 1:
                        fid = set(fids).pop()
                        return [mid for mid, m in members_by_id.items() if m.get('family_id', '') == fid]
                    elif len(set(fids)) > 1:
                        iban_clean = sender_iban.replace(' ', '').upper() if sender_iban else ''
                        if iban_clean in member_by_iban:
                            iban_mid = member_by_iban[iban_clean]
                            iban_fid = members_by_id[iban_mid].get('family_id', '')
                            if iban_fid in set(fids):
                                return [mid for mid, m in members_by_id.items() if m.get('family_id', '') == iban_fid]
                        matched = find_name_match_for_family_single(norm_sender, set(fids))
                        if matched:
                            fid = members_by_id[matched].get('family_id', '')
                            if fid in set(fids):
                                return [mid for mid, m in members_by_id.items() if m.get('family_id', '') == fid]
        return None

    def find_name_match_for_family(norm_text, family_ids):
        matches = set()
        words = norm_text.split()
        for i in range(len(words)):
            for j in range(i + 1, len(words) + 1):
                seq = ' '.join(words[i:j])
                for name, mids in member_by_name.items():
                    if name == seq and len(name.split()) == len(seq.split()):
                        for mid in mids:
                            if members_by_id[mid].get('family_id', '') in family_ids:
                                matches.add(mid)
                    seq_words = seq.split()
                    name_words = name.split()
                    if len(seq_words) == len(name_words) and len(seq_words) <= 3:
                        total_diff = sum(levenshtein(s, n) for s, n in zip(seq_words, name_words))
                        max_len = max(len(s) for s in seq_words) if seq_words else 1
                        if total_diff <= 2 and total_diff < max_len:
                            for mid in mids:
                                if members_by_id[mid].get('family_id', '') in family_ids:
                                    matches.add(mid)
        return list(matches)

    def find_name_match_for_family_single(norm_text, family_ids):
        matches = find_name_match_for_family(norm_text, family_ids)
        if len(matches) == 1:
            return matches[0]
        return None

    def find_name_matches(norm_ref, norm_sender):
        matches = set()
        for text in [norm_ref, norm_sender]:
            words = text.split()
            for i in range(len(words)):
                for j in range(i + 1, len(words) + 1):
                    seq = ' '.join(words[i:j])
                    for name, mids in member_by_name.items():
                        if name == seq and len(name.split()) == len(seq.split()):
                            for mid in mids:
                                matches.add(mid)
                        seq_words = seq.split()
                        name_words = name.split()
                        if len(seq_words) == len(name_words) and len(seq_words) <= 3:
                            total_diff = sum(levenshtein(s, n) for s, n in zip(seq_words, name_words))
                            max_len = max(len(s) for s in seq_words) if seq_words else 1
                            if total_diff <= 2 and total_diff < max_len:
                                for mid in mids:
                                    matches.add(mid)
        return list(matches)

    def find_name_match(norm_ref, norm_sender):
        matches = find_name_matches(norm_ref, norm_sender)
        if len(matches) == 1:
            return matches[0]
        return None

    # Process payments
    returned_bookings = set()
    unmatched = []
    donations = []

    for line in unique_bank_lines:
        if line['amount'] <= 0:
            continue
        bid = line['booking_id']
        amount = line['amount']
        reference = line.get('reference', '')
        sender = line.get('sender', '')
        sender_iban = line.get('sender_iban', '')

        # R-39: Check for donation FIRST
        if is_donation(reference, sender):
            donations.append({
                'booking_id': bid, 'date': fmt_date(line['date']),
                'amount': fmt_amount(amount), 'sender': sender
            })
            continue

        member_ids_in_ref = extract_member_ids_from_reference(reference)

        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            alloc_payment(line, mid, 'R-40')
        elif len(member_ids_in_ref) > 1:
            def item_sort_key(item):
                kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
                return (item['year'], kind_order.get(item['kind'], 99), item['date'])
            remaining = amount
            for mid in member_ids_in_ref:
                if mid not in open_items:
                    continue
                member_items = [(i, mid) for i in open_items[mid] if i['amount_open'] > 0]
                member_items.sort(key=lambda x: item_sort_key(x[0]))
                for item, item_mid in member_items:
                    if remaining <= 0:
                        break
                    pay = min(remaining, item['amount_open'])
                    item['amount_open'] = round_half_up(item['amount_open'] - pay)
                    remaining = round_half_up(remaining - pay)
                    allocations.append({
                        'booking_id': bid, 'date': fmt_date(line['date']),
                        'member_id': item_mid, 'rule': 'R-45',
                        'item_year': item['year'],
                        'item_kind': item['kind'],
                        'amount': fmt_amount(pay)
                    })
            if remaining > 0:
                last_mid = member_ids_in_ref[-1]
                if last_mid in members_by_id:
                    m = members_by_id[last_mid]
                    status = m.get('status', '')
                    if status != 'passive':
                        credit_map[last_mid] = round_half_up(credit_map.get(last_mid, 0) + remaining)
                        allocations.append({
                            'booking_id': bid, 'date': fmt_date(line['date']),
                            'member_id': last_mid, 'rule': 'R-45',
                            'item_year': year,
                            'item_kind': 'credit',
                            'amount': fmt_amount(remaining)
                        })
                remaining = 0
        else:
            family_mids = find_family_payment(reference, sender, sender_iban)
            if family_mids:
                remaining = line['amount']
                # R-41: Allocate to ALL family members' open items in member_id order,
                # each member's items in R-30 order
                sorted_mids = sorted(family_mids)
                for mid in sorted_mids:
                    if remaining <= 0:
                        break
                    if mid in open_items:
                        for item in open_items[mid]:
                            if item['amount_open'] > 0 and remaining > 0:
                                pay = min(remaining, item['amount_open'])
                                item['amount_open'] = round_half_up(item['amount_open'] - pay)
                                remaining = round_half_up(remaining - pay)
                                allocations.append({
                                    'booking_id': bid, 'date': fmt_date(line['date']),
                                    'member_id': mid, 'rule': 'R-41',
                                    'item_year': item['year'],
                                    'item_kind': item['kind'],
                                    'amount': fmt_amount(pay)
                                })

                # Remaining goes to credit of first family member
                if remaining > 0 and sorted_mids:
                    credit_map[sorted_mids[0]] = round_half_up(credit_map.get(sorted_mids[0], 0) + remaining)
                    allocations.append({
                        'booking_id': bid, 'date': fmt_date(line['date']),
                        'member_id': sorted_mids[0], 'rule': 'R-41',
                        'item_year': year,
                        'item_kind': 'credit',
                        'amount': fmt_amount(remaining)
                    })
                continue


            iban_clean = sender_iban.replace(' ', '').upper()
            if iban_clean in member_by_iban:
                alloc_payment(line, member_by_iban[iban_clean], 'R-42')
                continue

            matched = find_name_match(normalize_text(reference), normalize_text(sender))
            if matched:
                alloc_payment(line, matched, 'R-43')
                continue

            unmatched.append({
                'booking_id': bid, 'date': fmt_date(line['date']),
                'amount': fmt_amount(amount), 'sender': sender,
                'reference': reference, 'reason': 'no_match'
            })

    # R-48: Process returns
    for line in unique_bank_lines:
        if line['amount'] > 0:
            continue
        bid = line['booking_id']
        reference = line.get('reference', '')
        is_return = line.get('is_return', False)
        if is_return or 'RETURN' in reference.upper():
            return_match = re.search(r'RETURN\s*(\S+)', reference, re.IGNORECASE)
            if return_match:
                returned_bid = return_match.group(1)
                if returned_bid in seen and returned_bid not in returned_bookings:
                    allocs_to_undo = [a for a in allocations if a['booking_id'] == returned_bid and a['item_kind'] != 'credit']
                    credit_allocs = [a for a in allocations if a['booking_id'] == returned_bid and a['item_kind'] == 'credit']
                    for a in allocs_to_undo:
                        mid = a['member_id']
                        for item in open_items.get(mid, []):
                            if item['year'] == int(a['item_year']) and item['kind'] == a['item_kind']:
                                item['amount_open'] = round_half_up(item['amount_open'] + float(a['amount']))
                                break
                    for a in credit_allocs:
                        mid = a['member_id']
                        credit_map[mid] = round_half_up(credit_map.get(mid, 0) - float(a['amount']))
                        if credit_map[mid] <= 0:
                            del credit_map[mid]
                    returned_bookings.add(returned_bid)
                    alloc_mids = set(a['member_id'] for a in allocs_to_undo if a['item_kind'] != 'credit')
                    if alloc_mids:
                        lowest_mid = min(alloc_mids)
                        return_date = line['date'] or datetime(year, 1, 1).date()
                        open_items[lowest_mid].append({
                            'year': year,
                            'kind': 'return_fee',
                            'date': return_date,
                            'amount_original': return_fee,
                            'amount_open': return_fee
                        })
                        open_items[lowest_mid].sort(key=open_item_sort_key)
                        allocations.append({
                            'booking_id': bid, 'date': fmt_date(return_date),
                            'member_id': lowest_mid, 'rule': 'R-48',
                            'item_year': year,
                            'item_kind': 'return_fee',
                            'amount': fmt_amount(return_fee)
                        })
                    else:
                        unmatched.append({
                            'booking_id': bid, 'date': fmt_date(line['date']),
                            'amount': fmt_amount(abs(line['amount'])),
                            'sender': line.get('sender', ''),
                            'reference': reference,
                            'reason': 'unknown_return'
                        })
                else:
                    unmatched.append({
                        'booking_id': bid, 'date': fmt_date(line['date']),
                        'amount': fmt_amount(abs(line['amount'])),
                        'sender': line.get('sender', ''),
                        'reference': reference,
                        'reason': 'unknown_return'
                    })
            else:
                unmatched.append({
                    'booking_id': bid, 'date': fmt_date(line['date']),
                    'amount': fmt_amount(abs(line['amount'])),
                    'sender': line.get('sender', ''),
                    'reference': reference,
                    'reason': 'unknown_return'
                })

    # ---- R-47: Use credits again after bank lines ----
    for mid in sorted(credit_map.keys()):
        credit_amount = credit_map[mid]
        if credit_amount <= 0:
            continue
        for item in open_items.get(mid, []):
            if item['amount_open'] > 0 and credit_amount > 0:
                pay = min(credit_amount, item['amount_open'])
                item['amount_open'] = round_half_up(item['amount_open'] - pay)
                credit_amount = round_half_up(credit_amount - pay)
                allocations.append({
                    'booking_id': '', 'date': fmt_date(today),
                    'member_id': mid, 'rule': 'R-47',
                    'item_year': item['year'],
                    'item_kind': item['kind'],
                    'amount': fmt_amount(pay)
                })
        if credit_amount > 0:
            credit_map[mid] = credit_amount
        else:
            del credit_map[mid]

    # Write allocations with proper merging and sorting
    alloc_merged = defaultdict(float)
    alloc_dates = {}
    for a in allocations:
        key = (a['booking_id'], a['member_id'], str(a['item_year']), a['item_kind'], a['rule'])
        alloc_merged[key] += float(a['amount'])
        alloc_dates[key] = a['date']

    alloc_write = []
    for key, amount in alloc_merged.items():
        bid, mid, year_k, kind, rule = key
        alloc_write.append({
            'booking_id': bid, 'date': alloc_dates[key],
            'member_id': mid, 'rule': rule,
            'item_year': year_k, 'item_kind': kind,
            'amount': f"{round_half_up(amount):.2f}"
        })
    alloc_write.sort(key=lambda x: (x['date'], x['booking_id'], x['member_id'],
                                    int(x['item_year']) if x['item_year'].isdigit() else 0,
                                    {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 4}.get(x['item_kind'], 99),
                                    x['rule']))
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), alloc_write,
                   ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched,
                   ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    credits_output = [{'member_id': mid, 'amount': fmt_amount(amt)} for mid, amt in credit_map.items() if amt > 0]
    credits_output.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_output,
                   ['member_id', 'amount'])


    # ---- R-60-63: Reminders ----
    reminders_output = []
    reminder_blocks_set = set(reminder_blocks_df['member_id'].tolist()) if len(reminder_blocks_df) > 0 else set()
    active_mandate_mids = set()
    for _, row in mandates_df.iterrows():
        if row.get('status') == 'active' and row.get('signed', ''):
            signed_date = parse_date(row['signed'])
            if signed_date and signed_date <= today:
                mid = row['member_id']
                if is_member_on_date(mid, collection_date, members_by_id):
                    active_mandate_mids.add(mid)

    for mid in sorted(members_by_id.keys()):
        if mid in reminder_blocks_set:
            continue
        if mid in active_mandate_mids:
            continue
        prev_levels = [int(r['level']) for _, r in reminders_prev_df.iterrows()
                       if r['member_id'] == mid and int(r['year']) == year]
        max_prev = max(prev_levels) if prev_levels else 0
        has_overdue = False
        overdue_days = 0
        for item in open_items.get(mid, []):
            if item['kind'] == 'fee' and item['year'] == year and item['amount_open'] > 0:
                has_overdue = True
                joined = parse_date(members_by_id[mid].get('joined', ''))
                if joined and joined > due_date:
                    overdue_days = (today - (joined + timedelta(days=30))).days
                else:
                    overdue_days = (today - due_date).days
                break
        if not has_overdue or overdue_days <= 14:
            continue
        level = 0
        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        elif overdue_days > 14:
            level = 1
        new_level = min(level, max_prev + 1)
        if new_level <= max_prev:
            continue
        open_amount_before = sum(i['amount_open'] for i in open_items.get(mid, []))
        if open_amount_before < 5.00:
            continue
        rem_fee = reminder_fees.get(new_level, 0)
        reminders_output.append({
            'member_id': mid, 'year': year,
            'level': new_level,
            'open_amount': fmt_amount(open_amount_before),
            'fee': fmt_amount(rem_fee)
        })
        if rem_fee > 0:
            open_items[mid].append({
                'year': year, 'kind': 'reminder_fee',
                'date': today,
                'amount_original': rem_fee,
                'amount_open': rem_fee
            })
            open_items[mid].sort(key=open_item_sort_key)

    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders_output,
                   ['member_id', 'year', 'level', 'open_amount', 'fee'])

    # Write letters
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for rem in reminders_output:
        mid = rem['member_id']
        m = members_by_id.get(mid, {})
        level = int(rem['level'])
        open_amount = float(rem['open_amount'])
        fee = float(rem['fee'])
        letter = f"{m.get('first_name', '')} {m.get('last_name', '')}\n{m.get('street', '')}\n{m.get('zip', '')} {m.get('city', '')}\n\nReminder {level} for the membership fee {year}\n\nDear {m.get('first_name', '')} {m.get('last_name', '')},\n\naccording to our records the following amounts are still open:\n"
        for item in open_items.get(mid, []):
            if item['amount_open'] > 0:
                letter += f"  {item['year']} {item['kind']} {fmt_amount(item['amount_open'])}\n"
        letter += f"\nTotal: {fmt_amount(open_amount + fee)}\n\n"
        if level == 1:
            letter += "Please pay within 30 days.\n"
        elif level == 2:
            letter += "Please pay within 14 days.\n"
        elif level == 3:
            letter += "This is our final notice. Please pay within 10 days.\n"
        letter += "\nSC Example, treasurer\n"
        with open(os.path.join(letters_dir, f"{mid}.txt"), 'w', encoding='utf-8') as f:
            f.write(letter)


    # Recalculate owed_output after reminders
    owed_output = []
    for mid in sorted(members_by_id.keys()):
        total = sum(i['amount_open'] for i in open_items.get(mid, []))
        if total > 0:
            owed_output.append({'member_id': mid, 'amount': fmt_amount(total)})
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_output,
                   ['member_id', 'amount'])

    # Write open_items
    open_items_output = []
    for mid in sorted(members_by_id.keys()):
        for item in open_items.get(mid, []):
            if item['amount_open'] > 0:
                open_items_output.append({
                    'member_id': mid, 'year': item['year'],
                    'kind': item['kind'], 'date': fmt_date(item['date']),
                    'amount_original': fmt_amount(item['amount_original']),
                    'amount_open': fmt_amount(item['amount_open'])
                })
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_output,
                   ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    # ---- R-80-82: Direct debit ----
    active_mandates = []
    for _, row in mandates_df.iterrows():
        if row.get('status') == 'active' and row.get('signed', ''):
            signed_date = parse_date(row['signed'])
            if signed_date and signed_date <= today:
                mid = row['member_id']
                if is_member_on_date(mid, collection_date, members_by_id):
                    active_mandates.append({
                        'mandate_id': row['mandate_id'],
                        'member_id': mid,
                        'iban': row['iban'],
                        'signed': row['signed'],
                    })

    best_mandates = {}
    for m in active_mandates:
        mid = m['member_id']
        if mid not in best_mandates or m['signed'] > best_mandates[mid]['signed'] or \
           (m['signed'] == best_mandates[mid]['signed'] and m['mandate_id'] > best_mandates[mid]['mandate_id']):
            best_mandates[mid] = m

    collections_output = []
    frst_mandates = []
    rcurl_mandates = []
    for mid, mandate in best_mandates.items():
        total_owed = sum(i['amount_open'] for i in open_items.get(mid, []))
        if total_owed > 0:
            has_coll = any(cr['mandate_id'] == mandate['mandate_id'] for _, cr in collections_prev_df.iterrows())
            seq = 'RCUR' if has_coll else 'FRST'
            collections_output.append({
                'mandate_id': mandate['mandate_id'],
                'member_id': mid,
                'sequence': seq,
                'amount': fmt_amount(total_owed)
            })
            if seq == 'FRST':
                frst_mandates.append((mid, mandate, total_owed))
            else:
                rcurl_mandates.append((mid, mandate, total_owed))

    collections_output.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections_output,
                   ['mandate_id', 'member_id', 'sequence', 'amount'])

    if collections_output:
        write_pain008(output_dir, frst_mandates, rcurl_mandates, creditor, year, today,
                      collection_date, collections_output, members_by_id)

    # ---- Bookkeeping ----
    journal_entries = []

    # Opening balance
    for _, row in opening_balances_df.iterrows():
        account = row['account']
        balance = float(row['balance'])
        if balance != 0:
            if balance > 0:
                journal_entries.append({
                    'date': f"{year}-01-01",
                    'debit': account,
                    'credit': '9100',
                    'amount': fmt_amount(balance),
                    'text': 'Opening balance',
                    'bank_order': (0, ''),
                    'type_priority': 0
                })
            else:
                journal_entries.append({
                    'date': f"{year}-01-01",
                    'debit': '9100',
                    'credit': account,
                    'amount': fmt_amount(abs(balance)),
                    'text': 'Opening balance',
                    'bank_order': (0, ''),
                    'type_priority': 0
                })

    # Fee entries on 01-01 (sorted by member_id)
    fee_entries_0101 = []
    for row in fees_rows:
        if float(row['fee']) > 0:
            mid = row['member_id']
            joined = parse_date(members_by_id.get(mid, {}).get('joined', ''))
            item_date = max(datetime(year, 1, 1).date(), joined) if joined else datetime(year, 1, 1).date()
            if item_date == datetime(year, 1, 1).date():
                fee_entries_0101.append({
                    'date': f"{year}-01-01",
                    'debit': '1100',
                    'credit': '3000',
                    'amount': fmt_amount(float(row['fee'])),
                    'text': f"Fee {year} {mid}",
                    'bank_order': (0, ''),
                    'type_priority': 1,
                    'sort_key': (mid,)
                })

    # Credits used on 01-01 (sorted by member_id)
    credit_used_amounts = defaultdict(float)
    for a in allocations:
        if a['booking_id'] == '' and a['rule'] == 'R-47':
            credit_used_amounts[a['member_id']] += float(a['amount'])

    credit_used_0101 = []
    for _, row in credits_prev_df.iterrows():
        mid = row['member_id']
        actual_used = credit_used_amounts.get(mid, 0.0)
        if actual_used > 0:
            credit_used_0101.append({
                'date': f"{year}-01-01",
                'debit': '2000',
                'credit': '1100',
                'amount': fmt_amount(actual_used),
                'text': f"Credit used {mid}",
                'bank_order': (0, ''),
                'type_priority': 2,
                'sort_key': (mid,)
            })

    # Event fee entries (sorted by date, member_id)
    event_date_map = {}
    for _, er in events_df.iterrows():
        event_date_map[er['event_id']] = er['date']

    event_entries = []
    event_entries_guest = []
    for part in event_participants:
        if part['member_id'] and part['status'] in ('place', 'cancelled_late'):
            fee = float(part['fee'])
            if fee > 0:
                event_id = part['event_id']
                event_date_str = event_date_map.get(event_id, '')
                if event_date_str:
                    event_entries.append({
                        'date': event_date_str,
                        'debit': '1100',
                        'credit': '3200',
                        'amount': fmt_amount(fee),
                        'text': f"Event {event_id} {part['member_id']}",
                        'bank_order': (0, ''),
                        'type_priority': 3,
                        'sort_key': (part['member_id'],)
                    })

    # Guest event fee entries
    for part in event_participants:
        if part['member_id'] == '' and part['status'] in ('place', 'cancelled_late'):
            fee = float(part['fee'])
            if fee > 0:
                event_id = part['event_id']
                reg_id = part['reg_id']
                event_date_str = event_date_map.get(event_id, '')
                if event_date_str:
                    event_entries.append({
                        'date': event_date_str,
                        'debit': '1000',
                        'credit': '3200',
                        'amount': fmt_amount(fee),
                        'text': f"Event {event_id} guest {reg_id}",
                        'bank_order': (0, ''),
                        'type_priority': 3,
                        'sort_key': (event_id, reg_id)
                    })

    # Payment/Credit/Unassigned entries (in bank file order)
    payment_allocs = defaultdict(lambda: defaultdict(float))
    for a in allocations:
        if a['booking_id'] and a['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45'):
            key = (a['booking_id'], a['date'])
            if a['item_kind'] != 'credit':
                payment_allocs[key]['1100'] += float(a['amount'])
            else:
                payment_allocs[key]['2000'] += float(a['amount'])

    payment_entries = []
    for (bid, date), accounts in payment_allocs.items():
        bank_order = bank_file_order.get(bid, (999999, ''))
        if '1100' in accounts:
            payment_entries.append({
                'date': date,
                'debit': '1020',
                'credit': '1100',
                'amount': fmt_amount(accounts['1100']),
                'text': f"Payment {bid}",
                'bank_order': bank_order,
                'type_priority': 4,
                'sort_key': (bid,)
            })
        if '2000' in accounts:
            payment_entries.append({
                'date': date,
                'debit': '1020',
                'credit': '2000',
                'amount': fmt_amount(accounts['2000']),
                'text': f"Credit {bid}",
                'bank_order': bank_order,
                'type_priority': 4,
                'sort_key': (bid,)
            })

    # Unmatched receipts (in bank file order)
    unmatched_bids = set()
    for u in unmatched:
        if u['reason'] == 'no_match':
            unmatched_bids.add(u['booking_id'])

    for bid in unmatched_bids:
        for line in unique_bank_lines:
            if line['booking_id'] == bid and line['amount'] > 0:
                bank_order = bank_file_order.get(bid, (999999, ''))
                payment_entries.append({
                    'date': fmt_date(line['date']),
                    'debit': '1020',
                    'credit': '2100',
                    'amount': fmt_amount(line['amount']),
                    'text': f"Unassigned {bid}",
                    'bank_order': bank_order,
                    'type_priority': 4,
                    'sort_key': (bid,)
                })
                break

    # Donations (sorted by booking_id)
    donation_entries = []
    for d in donations:
        donation_entries.append({
            'date': d['date'],
            'debit': '1020',
            'credit': '3300',
            'amount': d['amount'],
            'text': f"Donation {d['booking_id']}",
            'bank_order': (0, ''),
            'type_priority': 5,
            'sort_key': (d['booking_id'],)
        })

    # Expense/Receipt entries (sorted by receipt_id)
    expense_entries = []
    for _, row in expenses_df.iterrows():
        amount = float(row['amount'])
        account = row['account']
        paid_from = row['paid_from']
        if amount > 0:
            credit_account = '1000' if paid_from == 'cash' else '1020'
            expense_entries.append({
                'date': row['date'],
                'debit': account,
                'credit': credit_account,
                'amount': fmt_amount(amount),
                'text': f"Receipt {row['receipt_id']} {row['text']}",
                'bank_order': (0, ''),
                'type_priority': 7,
                'sort_key': (row['receipt_id'],)
            })

    # Reminder fee entries (sorted by member_id)
    reminder_fee_entries = []
    for rem in reminders_output:
        if float(rem['fee']) > 0:
            reminder_fee_entries.append({
                'date': fmt_date(today),
                'debit': '1100',
                'credit': '3100',
                'amount': rem['fee'],
                'text': f"Reminder fee {rem['member_id']}",
                'bank_order': (0, ''),
                'type_priority': 8,
                'sort_key': (rem['member_id'],)
            })

    # Return fee entries (sorted by member_id)
    return_fee_entries = []
    for a in allocations:
        if a['rule'] == 'R-48':
            return_fee_entries.append({
                'date': a['date'],
                'debit': '1100',
                'credit': '3100',
                'amount': a['amount'],
                'text': f"Return fee {a['member_id']}",
                'bank_order': (0, ''),
                'type_priority': 9,
                'sort_key': (a['member_id'],)
            })

    # Non-01-01 fee entries (sorted by date, member_id)
    non_jan1_fee_entries = []
    for row in fees_rows:
        if float(row['fee']) > 0:
            mid = row['member_id']
            joined = parse_date(members_by_id.get(mid, {}).get('joined', ''))
            item_date = max(datetime(year, 1, 1).date(), joined) if joined else datetime(year, 1, 1).date()
            if item_date != datetime(year, 1, 1).date():
                non_jan1_fee_entries.append({
                    'date': fmt_date(item_date),
                    'debit': '1100',
                    'credit': '3000',
                    'amount': fmt_amount(float(row['fee'])),
                    'text': f"Fee {year} {mid}",
                    'bank_order': (0, ''),
                    'type_priority': 1,
                    'sort_key': (mid,)
                })

    # Non-01-01 credit used entries
    non_jan1_credit_used = []
    for _, row in credits_prev_df.iterrows():
        mid = row['member_id']
        actual_used = credit_used_amounts.get(mid, 0.0)
        if actual_used > 0:
            non_jan1_uses = [a for a in allocations if a['booking_id'] == '' and a['rule'] == 'R-47'
                           and a['member_id'] == mid and a['date'] != f"{year}-01-01"]
            if non_jan1_uses:
                total_used = sum(float(a['amount']) for a in non_jan1_uses)
                non_jan1_credit_used.append({
                    'date': non_jan1_uses[0]['date'],
                    'debit': '2000',
                    'credit': '1100',
                    'amount': fmt_amount(total_used),
                    'text': f"Credit used {mid}",
                    'bank_order': (0, ''),
                    'type_priority': 2,
                    'sort_key': (mid,)
                })

    # Now combine and sort all entries by (date, table_number, text)
    all_entries = []

    # Helper to get table number from text
    def get_table_number(text):
        if text == 'Opening balance':
            return 1
        if text.startswith('Fee '):
            return 2
        if text.startswith('Reminder fee ') or text.startswith('Return fee '):
            return 3
        if text.startswith('Event ') and ' guest ' not in text:
            return 4
        if text.startswith('Payment '):
            return 5
        if text.startswith('Credit ') and not text.startswith('Credit used '):
            return 6
        if text.startswith('Credit used '):
            return 7
        if text.startswith('Unassigned ') or text.startswith('Donation '):
            return 8
        if text.startswith('Return '):
            return 9
        if text.startswith('Receipt '):
            return 10
        if text.startswith('Event ') and ' guest ' in text:
            return 11
        return 99

    # Collect all entries from all sources
    # Opening balance
    for e in journal_entries:
        if e['text'] == 'Opening balance':
            all_entries.append(e)

    # Fee entries (both 01-01 and non-01-01)
    for e in fee_entries_0101:
        all_entries.append(e)
    for e in non_jan1_fee_entries:
        all_entries.append(e)

    # Credit used (both 01-01 and non-01-01)
    for e in credit_used_0101:
        all_entries.append(e)
    for e in non_jan1_credit_used:
        all_entries.append(e)

    # Payment/Credit/Unassigned entries
    for e in payment_entries:
        all_entries.append(e)

    # Event entries (member)
    for e in event_entries:
        all_entries.append(e)

    # Guest event entries
    for e in event_entries_guest:
        all_entries.append(e)

    # Donations
    for e in donation_entries:
        all_entries.append(e)

    # Expense entries
    for e in expense_entries:
        all_entries.append(e)

    # Reminder fee entries
    for e in reminder_fee_entries:
        all_entries.append(e)

    # Return fee entries
    for e in return_fee_entries:
        all_entries.append(e)

    # Sort by (date, table_number, text)
    all_entries.sort(key=lambda x: (x['date'], get_table_number(x['text']), x['text']))

    # Assign entry IDs
    for i, entry in enumerate(all_entries):
        entry['entry_id'] = i + 1

    write_csv_file(os.path.join(output_dir, 'journal.csv'),
                   [{'entry_id': e['entry_id'], 'date': e['date'], 'debit': e['debit'],
                     'credit': e['credit'], 'amount': e['amount'], 'text': e['text']}
                    for e in all_entries],
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    account_debits = defaultdict(float)
    account_credits = defaultdict(float)
    for entry in all_entries:
        account_debits[entry['debit']] += float(entry['amount'])
        account_credits[entry['credit']] += float(entry['amount'])

    all_accounts = set(account_debits.keys()) | set(account_credits.keys())
    trial_balance = []
    for account in sorted(all_accounts):
        d = account_debits.get(account, 0)
        c = account_credits.get(account, 0)
        trial_balance.append({
            'account': account,
            'debit': fmt_amount(d),
            'credit': fmt_amount(c),
            'balance': fmt_amount(round_half_up(d - c))
        })
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                   ['account', 'debit', 'credit', 'balance'])

    income = sum(account_credits.get(a, 0) - account_debits.get(a, 0)
                 for a in all_accounts if a.startswith('3'))
    expenses = sum(account_debits.get(a, 0) - account_credits.get(a, 0)
                   for a in account_debits if a.startswith('4'))
    result = round_half_up(income - expenses)

    closing = {
        'year': year,
        'income': round(income, 2),
        'expenses': round(expenses, 2),
        'result': round(result, 2),
        'balances': {
            '1000': round(account_debits.get('1000', 0) - account_credits.get('1000', 0), 2),
            '1020': round(account_debits.get('1020', 0) - account_credits.get('1020', 0), 2),
            '1100': round(account_debits.get('1100', 0) - account_credits.get('1100', 0), 2),
            '2000': round(account_debits.get('2000', 0) - account_credits.get('2000', 0), 2),
            '2100': round(account_debits.get('2100', 0) - account_credits.get('2100', 0), 2),
        }
    }
    write_json_file(os.path.join(output_dir, 'closing.json'), closing)

    # ---- Privacy ----
    privacy_log = []
    privacy_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(privacy_dir, exist_ok=True)
    deleted_members = set()
    privacy_requests_sorted = []
    if len(privacy_requests_df) > 0:
        privacy_requests_df = privacy_requests_df.copy()
        privacy_requests_df['date'] = pd.to_datetime(privacy_requests_df['date'])
        privacy_requests_df['request_id_num'] = privacy_requests_df['request_id'].apply(
            lambda x: int(x) if str(x).isdigit() else x
        )
        privacy_requests_df = privacy_requests_df.sort_values(
            by=['date', 'request_id_num']
        ).reset_index(drop=True)
        privacy_requests_sorted = privacy_requests_df.to_dict('records')

    for row in privacy_requests_sorted:
        request_id = row['request_id']
        req_date = row['date']
        mid = row['member_id']
        req_type = row['type']
        if mid not in members_by_id:
            privacy_log.append({
                'request_id': request_id, 'date': fmt_date(req_date),
                'member_id': mid, 'type': req_type,
                'result': 'unknown_member'
            })
            continue
        if mid in deleted_members:
            privacy_log.append({
                'request_id': request_id, 'date': fmt_date(req_date),
                'member_id': mid, 'type': req_type,
                'result': 'deleted'
            })
            continue
        if req_type == 'access':
            member_data = {k: str(v) for k, v in members_by_id[mid].items()}
            privacy_data = {
                'member': member_data,
                'changes': [],
                'fees': [],
                'allocations': [],
                'open_items': [],
                'reminders': [],
                'events': []
            }
            for al in audit_lines:
                if al['member_id'] == mid:
                    privacy_data['changes'].append(al)
            for fr in fees_rows:
                if fr['member_id'] == mid:
                    privacy_data['fees'].append({k: str(v) for k, v in fr.items()})
            for al in allocations:
                if al['member_id'] == mid:
                    privacy_data['allocations'].append({k: str(v) for k, v in al.items()})
            for item in open_items.get(mid, []):
                if item['amount_open'] > 0:
                    privacy_data['open_items'].append({
                        'member_id': mid, 'year': str(item['year']),
                        'kind': item['kind'], 'date': fmt_date(item['date']),
                        'amount_original': fmt_amount(item['amount_original']),
                        'amount_open': fmt_amount(item['amount_open'])
                    })
            for rem in reminders_output:
                if rem['member_id'] == mid:
                    privacy_data['reminders'].append({k: str(v) for k, v in rem.items()})
            for part in event_participants:
                if part['member_id'] == mid:
                    privacy_data['events'].append({k: str(v) for k, v in part.items()})
            with open(os.path.join(privacy_dir, f"{mid}.json"), 'w', encoding='utf-8') as f:
                json.dump(privacy_data, f, indent=2)
            privacy_log.append({
                'request_id': request_id, 'date': fmt_date(req_date),
                'member_id': mid, 'type': req_type,
                'result': 'done'
            })
        elif req_type == 'delete':
            m = members_by_id[mid]
            left_date = parse_date(m.get('left', ''))
            total_open = sum(i['amount_open'] for i in open_items.get(mid, []))
            credit_amt = credit_map.get(mid, 0)
            if left_date and left_date <= req_date.to_pydatetime().date() and total_open <= 0 and credit_amt <= 0:
                deleted_members.add(mid)
                privacy_log.append({
                    'request_id': request_id, 'date': fmt_date(req_date),
                    'member_id': mid, 'type': req_type,
                    'result': 'done'
                })
                m['first_name'] = 'deleted'
                m['last_name'] = ''
                m['street'] = ''
                m['zip'] = ''
                m['city'] = ''
                m['email'] = ''
                m['iban'] = ''
            else:
                if not left_date or left_date > req_date.to_pydatetime().date():
                    result = 'refused_member_active'
                else:
                    result = 'refused_open_items'
                privacy_log.append({
                    'request_id': request_id, 'date': fmt_date(req_date),
                    'member_id': mid, 'type': req_type,
                    'result': result
                })

    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                   ['request_id', 'date', 'member_id', 'type', 'result'])

    for row in privacy_requests_sorted:
        mid = row['member_id']
        if mid in deleted_members:
            audit_lines.append({
                'date': fmt_date(row['date']),
                'change_id': row['request_id'],
                'member_id': mid,
                'field': '*',
                'old_value': '',
                'new_value': 'deleted'
            })
            deleted_members.remove(mid)

    # Sort audit lines: regular changes by (date, change_id), privacy requests at end
    regular = [a for a in audit_lines if not a["change_id"].startswith("P")]
    privacy = [a for a in audit_lines if a["change_id"].startswith("P")]
    regular.sort(key=lambda x: (x["date"], int(x["change_id"])))
    privacy.sort(key=lambda x: (x["date"], x["change_id"]))
    audit_lines = regular + privacy
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_lines,
                   ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    write_csv_file(os.path.join(output_dir, 'donations.csv'), donations,
                   ['booking_id', 'date', 'amount', 'sender'])

    # ---- Report ----
    members_on_today = [mid for mid, m in members_by_id.items()
                        if is_member_on_date(mid, today, members_by_id)]
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for mid in members_on_today:
        cls = get_fee_class(mid, today, members_by_id, member_status_history)
        members_by_class[cls] = members_by_class.get(cls, 0) + 1

    joined_in_year = sum(1 for mid in members_by_id
                        if parse_date(members_by_id[mid].get('joined', '')) and
                        parse_date(members_by_id[mid].get('joined', '')).year == year)
    left_in_year = sum(1 for mid in members_by_id
                      if parse_date(members_by_id[mid].get('left', '')) and
                      parse_date(members_by_id[mid].get('left', '')).year == year)

    fees_billed = sum(float(row['fee']) for row in fees_rows)
    fees_collected = 0.0
    for a in allocations:
        if a['item_kind'] == 'fee' and str(a['item_year']) == str(year):
            fees_collected += float(a['amount'])

    open_total = sum(float(row['amount']) for row in owed_output)
    open_previous_years = sum(
        i['amount_open']
        for items in open_items.values()
        for i in items
        if i['amount_open'] > 0 and i['year'] < year
    )

    event_income_el = sum(float(e['amount']) for e in all_entries if e['credit'] == '3200')
    unassigned_receipts_el = sum(float(e['amount']) for e in all_entries if e['credit'] == '2100')
    donations_el = sum(float(e['amount']) for e in all_entries if e['credit'] == '3300')

    report = {
        'year': year,
        'members_total': len(members_on_today),
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round(fees_billed, 2),
        'fees_collected': round(fees_collected, 2),
        'open_total': round(open_total, 2),
        'open_previous_years': round(open_previous_years, 2),
        'event_income': round(event_income_el, 2),
        'unassigned_receipts': round(unassigned_receipts_el, 2),
        'donations': round(donations_el, 2)
    }
    write_json_file(os.path.join(output_dir, 'report.json'), report)

    members_current = []
    for mid in sorted(members_by_id.keys()):
        m = members_by_id[mid]
        status = m['status']
        if mid in status_changes and status_changes[mid]:
            changes_with_dates = [(d, s) for d, s in status_changes[mid] if d is not None]
            if changes_with_dates:
                latest = max(changes_with_dates, key=lambda x: x[0])
                status = latest[1]
        members_current.append({
            'member_id': m['member_id'],
            'first_name': m['first_name'],
            'last_name': m['last_name'],
            'birth_date': m['birth_date'],
            'street': m['street'],
            'zip': m['zip'],
            'city': m['city'],
            'email': m['email'],
            'iban': m['iban'],
            'family_id': m['family_id'],
            'status': status,
            'joined': m['joined'],
            'left': m['left'],
        })
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_current,
                   ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                    'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])

    return report

def write_pain008(output_dir, frst_mandates, rcurl_mandates, creditor, year, today,
                  collection_date, collections_output, members_by_id):
    ns_uri = 'urn:iso:std:iso:20022:tech:xsd:pain.008.001.08'
    ns = '{' + ns_uri + '}'
    root = ET.Element(f'{ns}Document')
    grp_hdr = ET.SubElement(root, f'{ns}GrpHdr')
    ET.SubElement(grp_hdr, f'{ns}MsgId').text = f"DD-{year}-{fmt_date(collection_date)}"
    ET.SubElement(grp_hdr, f'{ns}CreDtTm').text = f"{fmt_date(today)}T00:00:00"
    ET.SubElement(grp_hdr, f'{ns}NbOfTxs').text = str(len(collections_output))
    ET.SubElement(grp_hdr, f'{ns}CtrlSum').text = fmt_amount(sum(float(c["amount"]) for c in collections_output))
    # Rebuild properly
    grp_hdr = root.find(f'{ns}GrpHdr')
    while len(grp_hdr) > 0:
        grp_hdr.remove(grp_hdr[0])
    ET.SubElement(grp_hdr, f'{ns}MsgId').text = f"DD-{year}-{fmt_date(collection_date)}"
    ET.SubElement(grp_hdr, f'{ns}CreDtTm').text = f"{fmt_date(today)}T00:00:00"
    ET.SubElement(grp_hdr, f'{ns}NbOfTxs').text = str(len(collections_output))
    ET.SubElement(grp_hdr, f'{ns}CtrlSum').text = fmt_amount(sum(float(c["amount"]) for c in collections_output))
    initgpty = ET.SubElement(grp_hdr, f'{ns}InitgPty')
    ET.SubElement(initgpty, f'{ns}Nm').text = creditor["name"]

    for seq, mandates in [('FRST', frst_mandates), ('RCUR', rcurl_mandates)]:
        if not mandates:
            continue
        pmt_inf = ET.SubElement(root, f'{ns}PmtInf')
        ET.SubElement(pmt_inf, f'{ns}PmtInfId').text = f"DD-{year}-{seq}"
        ET.SubElement(pmt_inf, f'{ns}PmtMtd').text = 'DD'
        pmt_tp_inf = ET.SubElement(pmt_inf, f'{ns}PmtTpInf')
        svc_lvl = ET.SubElement(pmt_tp_inf, f'{ns}SvcLvl')
        ET.SubElement(svc_lvl, f'{ns}Cd').text = 'SEPA'
        lcl_instrm = ET.SubElement(pmt_tp_inf, f'{ns}LclInstrm')
        ET.SubElement(lcl_instrm, f'{ns}Cd').text = 'CORE'
        ET.SubElement(pmt_tp_inf, f'{ns}SeqTp').text = seq
        ET.SubElement(pmt_inf, f'{ns}ReqdColltnDt').text = fmt_date(collection_date)
        cdtr = ET.SubElement(pmt_inf, f'{ns}Cdtr')
        ET.SubElement(cdtr, f'{ns}Nm').text = creditor['name']
        cdtr_acct = ET.SubElement(pmt_inf, f'{ns}CdtrAcct')
        cdtr_acct_id = ET.SubElement(cdtr_acct, f'{ns}Id')
        ET.SubElement(cdtr_acct_id, f'{ns}IBAN').text = creditor['iban']
        cdtr_schme_id = ET.SubElement(pmt_inf, f'{ns}CdtrSchmeId')
        prvt_id = ET.SubElement(cdtr_schme_id, f'{ns}PrvtId')
        othr = ET.SubElement(prvt_id, f'{ns}Othr')
        ET.SubElement(othr, f'{ns}Id').text = creditor['creditor_id']
        # Count transactions
        nb_txs = len(mandates)
        ctrl_sum = sum(m[2] for m in mandates)
        ET.SubElement(pmt_inf, f'{ns}NbOfTxs').text = str(nb_txs)
        ET.SubElement(pmt_inf, f'{ns}CtrlSum').text = fmt_amount(ctrl_sum)
        
        tx_list = pmt_inf  # DrctDbtTxInf directly under PmtInf
        for mid, mandate, amount in sorted(mandates, key=lambda x: x[0]):
            m = members_by_id[mid]
            tx_inf = ET.SubElement(tx_list, f'{ns}DrctDbtTxInf')
            pmt_id = ET.SubElement(tx_inf, f'{ns}PmtId')
            ET.SubElement(pmt_id, f'{ns}EndToEndId').text = f"{mid}-{year}"
            instd_amt = ET.SubElement(tx_inf, f'{ns}InstdAmt')
            instd_amt.set('Ccy', 'CHF')
            instd_amt.text = fmt_amount(amount)
            drct_dbt_tx = ET.SubElement(tx_inf, f'{ns}DrctDbtTx')
            mndt_rltd_inf = ET.SubElement(drct_dbt_tx, f'{ns}MndtRltdInf')
            ET.SubElement(mndt_rltd_inf, f'{ns}MndtId').text = mandate['mandate_id']
            ET.SubElement(mndt_rltd_inf, f'{ns}DtOfSgntr').text = mandate['signed']
            dbtr = ET.SubElement(tx_inf, f'{ns}Dbtr')
            ET.SubElement(dbtr, f'{ns}Nm').text = f"{m['first_name']} {m['last_name']}"
            dbtr_acct = ET.SubElement(tx_inf, f'{ns}DbtrAcct')
            dbtr_acct_id = ET.SubElement(dbtr_acct, f'{ns}Id')
            ET.SubElement(dbtr_acct_id, f'{ns}IBAN').text = mandate['iban']

    tree = ET.ElementTree(root)
    ET.indent(tree, space='  ')
    tree.write(os.path.join(output_dir, 'pain008.xml'), encoding='unicode', xml_declaration=True)

def process_batch_with_changes(input_dir, output_dir):
    config = read_json_file(os.path.join(input_dir, 'config.json'))
    if config is None:
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    year = config['year']
    today_str = config['today']
    today = parse_date(today_str)
    due_date = parse_date(config['due_date'])
    collection_date = parse_date(config['collection_date'])
    fees_config = config['fees']
    family_cap = config['family_cap']
    creditor = config['creditor']
    return_fee = config['return_fee']
    reminder_fees = {int(k): v for k, v in config['reminder_fees'].items()}

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    open_items_prev_raw = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    credits_prev_raw = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    discounts_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    expenses_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    opening_balances_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    reminders_prev_raw = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    reminder_blocks_raw = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    mandates_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    collections_prev_raw = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
    events_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
    registrations_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    privacy_requests_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))

    members_df = pd.DataFrame(members_raw) if members_raw else pd.DataFrame()
    changes_df = pd.DataFrame(changes_raw) if changes_raw else pd.DataFrame()
    open_items_prev_df = pd.DataFrame(open_items_prev_raw) if open_items_prev_raw else pd.DataFrame()
    credits_prev_df = pd.DataFrame(credits_prev_raw) if credits_prev_raw else pd.DataFrame()
    discounts_df = pd.DataFrame(discounts_raw) if discounts_raw else pd.DataFrame()
    expenses_df = pd.DataFrame(expenses_raw) if expenses_raw else pd.DataFrame()
    opening_balances_df = pd.DataFrame(opening_balances_raw) if opening_balances_raw else pd.DataFrame()
    reminders_prev_df = pd.DataFrame(reminders_prev_raw) if reminders_prev_raw else pd.DataFrame()
    reminder_blocks_df = pd.DataFrame(reminder_blocks_raw) if reminder_blocks_raw else pd.DataFrame()
    mandates_df = pd.DataFrame(mandates_raw) if mandates_raw else pd.DataFrame()
    collections_prev_df = pd.DataFrame(collections_prev_raw) if collections_prev_raw else pd.DataFrame()
    events_df = pd.DataFrame(events_raw) if events_raw else pd.DataFrame()
    registrations_df = pd.DataFrame(registrations_raw) if registrations_raw else pd.DataFrame()
    privacy_requests_df = pd.DataFrame(privacy_requests_raw) if privacy_requests_raw else pd.DataFrame()

    members_by_id = {}
    for _, row in members_df.iterrows():
        mid = row['member_id']
        members_by_id[mid] = {
            'member_id': mid,
            'first_name': row.get('first_name', ''),
            'last_name': row.get('last_name', ''),
            'birth_date': row.get('birth_date', ''),
            'street': row.get('street', ''),
            'zip': row.get('zip', ''),
            'city': row.get('city', ''),
            'email': row.get('email', ''),
            'iban': row.get('iban', ''),
            'family_id': row.get('family_id', ''),
            'status': row.get('status', ''),
            'joined': row.get('joined', ''),
            'left': row.get('left', ''),
        }

    audit_lines = []
    rejected_changes = []
    valid_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'}
    status_changes = {}

    if len(changes_df) > 0:
        changes_df = changes_df.copy()
        changes_df['date'] = pd.to_datetime(changes_df['date'])
        changes_df['change_id_num'] = changes_df['change_id'].apply(
            lambda x: int(x) if str(x).isdigit() else x
        )
        valid_changes = changes_df[changes_df['date'] <= pd.Timestamp(today)]
        valid_changes = valid_changes.sort_values(by=['date', 'change_id_num']).reset_index(drop=True)
    else:
        valid_changes = pd.DataFrame()

    for _, change in valid_changes.iterrows():
        mid = str(change['member_id'])
        field = str(change['field'])
        new_value = str(change['new_value']) if pd.notna(change['new_value']) else ''
        if mid not in members_by_id:
            rejected_changes.append({
                'change_id': str(change['change_id']),
                'member_id': mid,
                'field': field,
                'reason': 'unknown_member'
            })
            continue
        if field not in valid_fields or field == 'member_id':
            rejected_changes.append({
                'change_id': str(change['change_id']),
                'member_id': mid,
                'field': field,
                'reason': 'unknown_field'
            })
            continue
        old_value = members_by_id[mid].get(field, '')
        if field == 'status':
            if mid not in status_changes:
                status_changes[mid] = []
            change_date = change['date']
            if hasattr(change_date, 'date'):
                change_date = change_date.date()
            status_changes[mid].append((change_date, new_value))
            audit_lines.append({
                'date': fmt_date(change['date']),
                'change_id': str(change['change_id']),
                'member_id': mid,
                'field': field,
                'old_value': old_value,
                'new_value': new_value
            })
        else:
            members_by_id[mid][field] = new_value
            audit_lines.append({
                'date': fmt_date(change['date']),
                'change_id': str(change['change_id']),
                'member_id': mid,
                'field': field,
                'old_value': old_value,
                'new_value': new_value
            })

    member_status_history = {}
    for mid, m in members_by_id.items():
        history = []
        current_status = m['status']
        current_start = parse_date(m.get('joined', '')) or parse_date('1900-01-01')
        history.append((current_start, current_status))
        if mid in status_changes:
            for change_date, new_status in sorted(status_changes[mid]):
                history.append((change_date, new_status))
        history = [(d, s) for d, s in history if d is not None]
        member_status_history[mid] = history

    duplicates = []
    member_ids = sorted(members_by_id.keys())
    email_map = defaultdict(list)
    for mid in member_ids:
        email = members_by_id[mid].get('email', '').strip()
        if email:
            email_map[email.lower()].append(mid)
    for norm_email, mids in email_map.items():
        if len(mids) > 1:
            mids_sorted = sorted(mids)
            for i in range(len(mids_sorted)):
                for j in range(i + 1, len(mids_sorted)):
                    duplicates.append({
                        'member_id_a': mids_sorted[i],
                        'member_id_b': mids_sorted[j],
                        'reason': 'email'
                    })
    for i in range(len(member_ids)):
        for j in range(i + 1, len(member_ids)):
            mid_a, mid_b = member_ids[i], member_ids[j]
            m_a, m_b = members_by_id[mid_a], members_by_id[mid_b]
            already = any(
                (d['member_id_a'] == mid_a and d['member_id_b'] == mid_b) or
                (d['member_id_a'] == mid_b and d['member_id_b'] == mid_a)
                for d in duplicates
            )
            if already:
                continue
            bd_a, bd_b = m_a.get('birth_date', ''), m_b.get('birth_date', '')
            if bd_a and bd_b and bd_a == bd_b:
                name_a = normalize_text(f"{m_a['first_name']} {m_a['last_name']}")
                name_b = normalize_text(f"{m_b['first_name']} {m_b['last_name']}")
                if name_a and name_b and levenshtein(name_a, name_b) <= 2:
                    duplicates.append({
                        'member_id_a': mid_a,
                        'member_id_b': mid_b,
                        'reason': 'name_birth'
                    })
    duplicates.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates,
                   ['member_id_a', 'member_id_b', 'reason'])
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                   ['change_id', 'member_id', 'field', 'reason'])

    report = process_batch(input_dir, output_dir, config, members_by_id, member_status_history, year, today,
                          due_date, collection_date, fees_config, family_cap, creditor, return_fee, reminder_fees,
                          status_changes, audit_lines,
                          open_items_prev_df, credits_prev_df, discounts_df, expenses_df, opening_balances_df,
                          reminders_prev_df, reminder_blocks_df, mandates_df, collections_prev_df,
                          events_df, registrations_df, privacy_requests_df)

def main():
    args = sys.argv[1:]
    if not args:
        print("Usage: run.sh <input_dir> <output_dir> or run.sh serve <input_dir> <port>", file=sys.stderr)
        sys.exit(1)
    if args[0] == 'serve':
        input_dir = args[1]
        port = int(args[2])
        process_and_serve(input_dir, port)
        return
    if len(args) < 2:
        print("Usage: run.sh <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)
    input_dir = args[0]
    output_dir = args[1]
    process_batch_with_changes(input_dir, output_dir)

def process_and_serve(input_dir, port):
    import http.server
    import tempfile
    tmp_output = tempfile.mkdtemp()
    process_batch_with_changes(input_dir, tmp_output)
    owed_df = pd.read_csv(os.path.join(tmp_output, 'owed.csv'))
    open_items_df = pd.read_csv(os.path.join(tmp_output, 'open_items.csv'))
    report_data = read_json_file(os.path.join(tmp_output, 'report.json'))
    owed_dict = {row['member_id']: float(row['amount']) for _, row in owed_df.iterrows()}
    members_df = pd.DataFrame(read_csv_file(os.path.join(input_dir, 'members.csv')))
    members_dict = {row['member_id']: row.to_dict() for _, row in members_df.iterrows()}
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
            elif self.path.startswith('/members/'):
                mid = self.path.split('/')[-1]
                if mid in members_dict:
                    member = members_dict[mid]
                    member['owed'] = owed_dict.get(mid, 0)
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(member).encode())
                else:
                    self.send_response(404)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "not found"}).encode())
            elif self.path == '/open_items':
                items = open_items_df.to_dict(orient='records')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(items).encode())
            elif self.path == '/report':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(report_data).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "not found"}).encode())
        def log_message(self, format, *args):
            pass
    server = http.server.HTTPServer(('127.0.0.1', port), Handler)
    print(f"Serving on port {port}")
    server.serve_forever()

if __name__ == '__main__':
    main()
