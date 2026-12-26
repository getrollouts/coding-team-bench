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
import unicodedata


def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{float(val):.2f}"

def normalize_name(name):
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
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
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
        return list(csv.DictReader(f))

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

def get_fee_class_for_day(member, eff_status, on_date, config):
    if eff_status == 'honorary':
        return 'honorary'
    if eff_status == 'passive':
        return 'passive'
    birth_date = parse_date(member.get('birth_date', ''))
    age = get_age(birth_date, on_date) if birth_date else 999
    if age < 18:
        return 'youth'
    if eff_status == 'student':
        return 'student'
    if eff_status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

def get_effective_status_at(member, changes_by_member, on_date):
    status = member.get('_orig_status', 'regular')
    if member['member_id'] in changes_by_member:
        for change in changes_by_member[member['member_id']]:
            if change['field'] == 'status':
                change_date = parse_date(change.get('date', ''))
                if change_date and change_date <= on_date:
                    status = change.get('new_value', status)
    return status

def get_member_field_at(member, changes_by_member, field, on_date):
    val = member.get('_orig_' + field, member.get(field, ''))
    if member['member_id'] in changes_by_member:
        for change in changes_by_member[member['member_id']]:
            if change['field'] == field:
                change_date = parse_date(change.get('date', ''))
                if change_date and change_date <= on_date:
                    val = change.get('new_value', val)
    return val

def sort_items_by_r30(items):
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 99}
    return sorted(items, key=lambda i: (int(i['year']), kind_order.get(i['kind'], 50), i.get('date', ''), i.get('event_id', '')))


def process_members_changes(members_raw, changes_raw, today):
    members = {}
    for row in members_raw:
        mid = row['member_id']
        m = dict(row)
        for col in row:
            m['_orig_' + col] = row[col]
        members[mid] = m

    changes = sorted(changes_raw, key=lambda c: (
        parse_date(c.get('date', '')) or datetime.min.date(),
        int(c.get('change_id', 0)) if c.get('change_id', '').isdigit() else 0,
        c.get('change_id', '')
    ))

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
        members[mid][field] = new_value
        audit_entries.append({'date': cdate, 'change_id': cid, 'member_id': mid, 'field': field,
                              'old_value': old_value, 'new_value': new_value})

    return members, audit_entries, rejected_changes


def compute_fees(members, config, year, discounts_raw, changes_by_member):
    fee_rates = config['fees']
    family_cap = config['family_cap']
    year_d = datetime(year, 1, 1).date()

    discounts = {}
    for row in discounts_raw:
        discounts[(row['member_id'], int(row['year']))] = float(row['percent'])

    individual_fees = {}
    for mid, member in members.items():
        joined = parse_date(member.get('joined', ''))
        left = parse_date(member.get('left', ''))
        h1_start = year_d
        h1_end = datetime(year, 6, 30).date()
        h2_start = datetime(year, 7, 1).date()
        h2_end = datetime(year, 12, 31).date()

        fee_h1 = fee_h2 = 0.0
        class_h1 = class_h2 = ''
        member_start = joined if joined else year_d
        member_end = left if left else h2_end

        if member_start <= h1_end and member_end >= h1_start:
            first_h1 = max(member_start, h1_start)
            eff = get_effective_status_at(member, changes_by_member, first_h1)
            class_h1 = get_fee_class_for_day(member, eff, first_h1, config)
            fee_h1 = round2(fee_rates.get(class_h1, 120) / 2)

        if member_start <= h2_end and member_end >= h2_start:
            first_h2 = max(member_start, h2_start)
            eff = get_effective_status_at(member, changes_by_member, first_h2)
            class_h2 = get_fee_class_for_day(member, eff, first_h2, config)
            fee_h2 = round2(fee_rates.get(class_h2, 120) / 2)

        total_fee = round2(fee_h1 + fee_h2)
        discount = 0.0
        if (mid, year) in discounts:
            discount = round2(total_fee * discounts[(mid, year)] / 100)

        individual_fees[mid] = {
            'fee_h1': fee_h1, 'fee_h2': fee_h2,
            'class_h1': class_h1, 'class_h2': class_h2,
            'total': round2(total_fee - discount),
            'discount': discount,
            'family_reduction': 0.0,
            'honorary': class_h1 == 'honorary' or class_h2 == 'honorary'
        }

    # Family reduction
    families = defaultdict(list)
    for mid, member in members.items():
        fid = member.get('family_id', '')
        if fid:
            families[fid].append(mid)

    for fid, mids in families.items():
        non_hon = [m for m in mids if not individual_fees[m]['honorary']]
        if not non_hon:
            continue
        fam_total = sum(individual_fees[m]['total'] for m in non_hon)
        if fam_total <= family_cap:
            continue
        sorted_members = sorted(non_hon, key=lambda m: (
            parse_date(members[m].get('birth_date', '9999-12-31')) or datetime.max.date(),
            m
        ), reverse=True)
        reduction_needed = round2(fam_total - family_cap)
        for m in sorted_members:
            if reduction_needed <= 0:
                break
            reduce = min(individual_fees[m]['total'], reduction_needed)
            individual_fees[m]['family_reduction'] = round2(reduce)
            reduction_needed = round2(reduction_needed - reduce)

    fees_data = []
    for mid, member in members.items():
        if mid not in individual_fees:
            continue
        joined = parse_date(member.get('joined', ''))
        left = parse_date(member.get('left', ''))
        if left and left < year_d:
            continue
        if joined and left and left < joined:
            continue
        fe = individual_fees[mid]
        fee_val = round2(fe['fee_h1'] + fe['fee_h2'] - fe['discount'] - fe['family_reduction'])
        fees_data.append({
            'member_id': mid, 'year': str(year),
            'class_h1': fe['class_h1'] or '', 'class_h2': fe['class_h2'] or '',
            'fee_h1': fmt(fe['fee_h1']), 'fee_h2': fmt(fe['fee_h2']),
            'discount': fmt(fe['discount']), 'family_reduction': fmt(fe['family_reduction']),
            'fee': fmt(fee_val)
        })
    fees_data.sort(key=lambda x: x['member_id'])
    return fees_data, individual_fees


def find_duplicates(members):
    dups = []
    mlist = sorted(members.values(), key=lambda m: m['member_id'])
    for i in range(len(mlist)):
        for j in range(i + 1, len(mlist)):
            m1, m2 = mlist[i], mlist[j]
            mid1, mid2 = m1['member_id'], m2['member_id']
            if mid1 > mid2:
                mid1, mid2 = mid2, mid1
            reason = None
            e1, e2 = m1.get('email', '').strip().lower(), m2.get('email', '').strip().lower()
            if e1 and e2 and e1 == e2:
                reason = 'email'
            if not reason:
                bd1, bd2 = m1.get('birth_date', ''), m2.get('birth_date', '')
                if bd1 and bd2 and bd1 == bd2:
                    n1 = normalize_name(f"{m1.get('first_name', '')} {m1.get('last_name', '')}")
                    n2 = normalize_name(f"{m2.get('first_name', '')} {m2.get('last_name', '')}")
                    if levenshtein(n1, n2) <= 2:
                        reason = 'name_birth'
            if reason:
                dups.append({'member_id_a': mid1, 'member_id_b': mid2, 'reason': reason})
    return dups


def match_payment(line, members, open_items, changes_by_member, payment_date, year, amount):
    """Match a bank payment. Returns (member_id_or_list, rule_label) or None."""
    reference = line['reference']
    sender = line['sender']
    sender_iban = line['sender_iban'].replace(' ', '').upper()

    # R-40: Direct member ID in reference
    member_ids_in_ref = re.findall(r'(?<![A-Za-z0-9])M[\s-]?([0-9]{4})(?![A-Za-z0-9])', reference, re.IGNORECASE)
    found_mids = []
    seen = set()
    for num in member_ids_in_ref:
        full = f"M{num.zfill(4)}"
        if full in members and full not in seen:
            found_mids.append(full)
            seen.add(full)

    if len(found_mids) == 1:
        return (found_mids[0], 'R-40')
    if len(found_mids) > 1:
        return ('R-45', found_mids)

    # R-41: Family matching from reference or sender
    family_keywords = ['familie', 'family', 'fam']
    for kw in family_keywords:
        pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
        for text in [reference, sender]:
            m = pattern.search(text)
            if m:
                last_name = m.group(1)
                last_norm = normalize_name(last_name)
                family_groups = defaultdict(list)
                for mid, member in members.items():
                    mlast = get_member_field_at(member, changes_by_member, 'last_name', payment_date)
                    fid = member.get('family_id', '')
                    if fid and mlast and normalize_name(mlast) == last_norm:
                        family_groups[fid].append(mid)

                if len(family_groups) == 1:
                    return (sorted(family_groups[list(family_groups.keys())[0]]), 'R-41')

                if len(family_groups) > 1:
                    # Try to match by amount (include all open items, not just current year)
                    candidates = []
                    for fid, mids in family_groups.items():
                        total = 0.0
                        for mid in mids:
                            if mid in open_items:
                                for item in open_items[mid]:
                                    if float(item['amount_open']) > 0:
                                        total += float(item['amount_original'])
                        candidates.append((fid, mids, total))

                    for fid, mids, total in candidates:
                        if abs(total - amount) < 0.01:
                            return (sorted(mids), 'R-41')

                    if candidates:
                        best = max(candidates, key=lambda c: len(c[1]))
                        return (sorted(best[1]), 'R-41')

    # R-42: IBAN matching
    for mid, member in members.items():
        member_iban = member.get('iban', '').replace(' ', '').upper()
        if member_iban and member_iban == sender_iban:
            return (mid, 'R-42')

    # R-43: Name matching - try both first_name last_name and last_name first_name
    best_match = None
    best_dist = 999
    best_len = 0
    best_count = 0
    ref_norm = normalize_name(reference)
    ref_words = ref_norm.split()
    sender_norm = normalize_name(sender)
    sender_words = sender_norm.split() if sender_norm else []

    for mid, member in members.items():
        first_norm = normalize_name(member.get('first_name', ''))
        last_norm = normalize_name(member.get('last_name', ''))
        if len(first_norm) > 0 and len(last_norm) > 0:
            full_norm = first_norm + ' ' + last_norm
            lnfn_norm = last_norm + ' ' + first_norm
            full_words = full_norm.split()
            for text_words in [ref_words, sender_words]:
                if len(full_words) <= len(text_words):
                    for i in range(len(text_words) - len(full_words) + 1):
                        ref_seq = ' '.join(text_words[i:i+len(full_words)])
                        if ref_seq:
                            dist1 = levenshtein(ref_seq, full_norm)
                            dist2 = levenshtein(ref_seq, lnfn_norm)
                            dist = min(dist1, dist2)
                            if dist <= 2 and (dist < best_dist or (dist == best_dist and len(full_norm) > best_len)):
                                best_dist = dist
                                best_len = len(full_norm)
                                best_match = mid
                                best_count = 1
                            elif dist == best_dist and len(full_norm) == best_len:
                                best_count += 1

    if best_match and best_count == 1:
        return (best_match, 'R-43')

    return None


def alloc_payment_to_items(remaining, line, mid, rule_label, open_items, all_allocations):
    items_sorted = sort_items_by_r30(open_items.get(mid, []))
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
    """R-45: Allocate to members that have open items."""
    # Check if any member has open items
    has_open = False
    for mid in member_ids:
        for item in open_items.get(mid, []):
            if item['amount_open'] > 0:
                has_open = True
                break
        if has_open:
            break
    if not has_open:
        return None
    remaining = line['amount']
    # Try each member in order
    for mid in member_ids:
        if remaining <= 0:
            break
        items_sorted = sort_items_by_r30(open_items.get(mid, []))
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
    # If still remaining, allocate as credit to the last member
    if remaining > 0:
        all_allocations.append({
            'booking_id': line['booking_id'], 'date': line['date'],
            'member_id': member_ids[-1], 'rule': 'R-45',
            'item_year': line['date'][:4] if len(line['date']) >= 4 else '',
            'item_kind': 'credit',
            'amount': fmt(remaining)
        })


def process_payments(members, open_items, credits_prev_raw, config, input_dir, today, year, bank_csv_files, camt_files, changes_by_member):
    all_allocations = []
    unmatched_list = []
    returned_bookings = {}
    returned_members = set()

    # Apply credits from credits_prev at start of year (R-47)
    prev_credits = {}
    for row in credits_prev_raw:
        prev_credits[row['member_id']] = float(row['amount'])

    credits = {}
    for mid in prev_credits:
        credits[mid] = prev_credits[mid]

    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        remaining_credit = credit_amount
        if credit_amount > 0 and mid in open_items:
            items_sorted = sort_items_by_r30(open_items[mid])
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
        if remaining_credit > 0:
            credits[mid] = round2(remaining_credit)
        else:
            credits[mid] = 0

    # Build bank lines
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
            sender = sender_iban = reference = ''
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
                    rvsl_ind = rvsl_ind_elem.text in ('true', 'TRUE')
            bank_lines.append({
                'booking_id': booking_id, 'date': date_str,
                'amount': amount, 'sender': sender,
                'sender_iban': sender_iban, 'reference': reference,
                'source': 'camt', 'return': rvsl_ind
            })

    # Deduplicate: CAMT wins over CSV
    seen_bids = {}
    for line in bank_lines:
        bid = line['booking_id']
        if bid and bid not in seen_bids:
            seen_bids[bid] = line
    bank_lines = list(seen_bids.values())
    bank_lines.sort(key=lambda b: (parse_date(b['date']) or datetime.min.date(), b['booking_id']))

    # Process bank lines
    for line in bank_lines:
        amount = line['amount']
        payment_date = parse_date(line['date'])

        # Handle returns
        if line.get('return', False) or amount < 0:
            ref = line['reference']
            ret_match = re.search(r'RETURN\s+(M[0-9]{4}|[0-9]+)', ref, re.IGNORECASE)
            if ret_match:
                returned_bid = ret_match.group(1)
                if returned_bid in returned_bookings:
                    for alloc in returned_bookings[returned_bid]:
                        alloc['amount'] = fmt(float(alloc['amount']) + float(line['amount']))
                    for alloc in returned_bookings[returned_bid]:
                        returned_members.add(alloc['member_id'])
            else:
                unmatched_list.append({
                    'booking_id': line['booking_id'], 'date': line['date'],
                    'amount': fmt(amount), 'sender': line['sender'],
                    'reference': line['reference'], 'reason': 'unknown_return'
                })
            continue

        result = match_payment(line, members, open_items, changes_by_member, payment_date, year, float(line["amount"]))

        if result is None:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })
        elif isinstance(result, tuple) and len(result) == 2 and result[0] == 'R-45':
            alloc_r45(line, result[1], open_items, all_allocations)
        elif isinstance(result, tuple) and len(result) == 2:
            mid_or_list, rule_label = result
            if isinstance(mid_or_list, list):
                for mid in sorted(mid_or_list):
                    amount = alloc_payment_to_items(amount, line, mid, rule_label, open_items, all_allocations)
                    if amount <= 0:
                        break
                # If remaining amount after family payment, create credit for lowest member
                if amount > 0:
                    lowest_mid = sorted(mid_or_list)[0]
                    all_allocations.append({
                        'booking_id': line['booking_id'], 'date': line['date'],
                        'member_id': lowest_mid, 'rule': rule_label,
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': fmt(amount)
                    })
            else:
                amount = alloc_payment_to_items(amount, line, mid_or_list, rule_label, open_items, all_allocations)
                # If remaining amount after single-member payment, create credit
                if amount > 0:
                    all_allocations.append({
                        'booking_id': line['booking_id'], 'date': line['date'],
                        'member_id': mid_or_list, 'rule': rule_label,
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': fmt(amount)
                    })
        else:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })

    # Track new credits from overpayments (after all bank lines processed)
    credit_allocations = defaultdict(float)
    for alloc in all_allocations:
        if alloc['item_kind'] == 'credit':
            credit_allocations[alloc['member_id']] += float(alloc['amount'])

    # Add new credits to credits dict
    for mid, cred in credit_allocations.items():
        if mid not in credits:
            credits[mid] = 0.0
        credits[mid] += cred

    return all_allocations, unmatched_list, credits, returned_members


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
                if places_taken < capacity:
                    place_registrations[reg_id] = True
                    places_taken += 1
                    fee_val = 0.0

                    if member_id and member_id.strip() and member_id in members:
                        member_obj = members[member_id]
                        eff_status = get_effective_status_at(member_obj, {}, event_date) if event_date else 'regular'
                        if eff_status == 'honorary':
                            fee_val = fee_member
                        else:
                            child_free = False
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
                        'status': 'place', 'fee': fmt(fee_val)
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


def process_reminders(members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw, active_mandates_for_reminders):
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
        if total_open <= 0 or mid in blocked or total_open < 5.00:
            continue

        # R-62: Skip members with active mandates
        if mid in active_mandates_for_reminders:
            continue

        member = members.get(mid, {})
        level = 0
        prev_level = prev_levels.get(mid, 0)

        if due_date and today >= due_date:
            joined = parse_date(member.get('joined', ''))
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

        letter_lines = [
            f"{first_name} {last_name}",
            street,
            f"{zip_code} {city}",
            "",
            f"Reminder {new_level} for the membership fee {year}",
            "",
            f"Dear {first_name} {last_name},",
            "",
            "according to our records the following amounts are still open:"
        ]
        for item in items:
            if float(item['amount_open']) > 0:
                letter_lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee_amt > 0:
            letter_lines.append(f"  {year} reminder_fee {fmt(fee_amt)}")
        letter_lines.extend([
            "",
            f"Total: {fmt(total_open + fee_amt)}",
            ""
        ])
        if new_level == 1:
            letter_lines.append("Please pay within 30 days.")
        elif new_level == 2:
            letter_lines.append("Please pay within 14 days.")
        elif new_level == 3:
            letter_lines.append("This is our final notice. Please pay within 10 days.")
        letter_lines.extend(["", "SC Example, treasurer"])
        letters[mid] = "\n".join(letter_lines) + "\n"

    return reminders, letters


def process_direct_debit(members, open_items, mandates_raw, collections_prev_raw, config, today, year, returned_members):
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
        if mid in returned_members:
            continue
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

    coll_d = collection_date if collection_date else today
    xml_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">',
        '  <CstmrDrctDbtInitn>',
        '    <GrpHdr>',
        f'      <MsgId>DD-{year}-{coll_d.strftime("%Y-%m-%d")}</MsgId>',
        f'      <CreDtTm>{today.strftime("%Y-%m-%dT00:00:00")}</CreDtTm>',
        f'      <NbOfTxs>{len(collections_out)}</NbOfTxs>',
        f'      <CtrlSum>{fmt(total_ctrlsum)}</CtrlSum>',
        '      <InitgPty>',
        f'        <Nm>{creditor["name"]}</Nm>',
        '      </InitgPty>',
        '    </GrpHdr>'
    ]

    for seq_type, group in [('FRST', frst), ('RCUR', rcurl)]:
        if not group:
            continue
        group_total = round2(sum(float(c['amount']) for c in group))
        xml_parts.extend([
            '    <PmtInf>',
            f'      <PmtInfId>{seq_type}-{year}-01</PmtInfId>',
            f'      <PmtMtd>DD</PmtMtd>',
            f'      <NbOfTxs>{len(group)}</NbOfTxs>',
            f'      <CtrlSum>{fmt(group_total)}</CtrlSum>',
            f'      <ReqColltnDt>{coll_d.strftime("%Y-%m-%d")}</ReqColltnDt>',
            '      <Cdtr>',
            f'        <Nm>{creditor["name"]}</Nm>',
            '      </Cdtr>',
            '      <CdtrAcct>',
            '        <Id>',
            f'          <IBAN>{creditor["iban"]}</IBAN>',
            '        </Id>',
            '      </CdtrAcct>',
            '      <CdtrAgt>',
            '        <FinInstnId>',
            '          <BIC>XXXXXXXX</BIC>',
            '        </FinInstnId>',
            '      </CdtrAgt>',
            '      <CdtrSchmeId>',
            '        <Id>',
            '          <PrvtId>',
            '            <OrgId>',
            '              <Othr>',
            f'                <Id>{creditor.get("creditor_id", "")}</Id>',
            '                <SchmeNm>',
            '                  <Prtry>SEPA</Prtry>',
            '                </SchmeNm>',
            '              </Othr>',
            '            </OrgId>',
            '          </PrvtId>',
            '        </Id>',
            '      </CdtrSchmeId>'
        ])

        for coll in group:
            mid = coll['member_id']
            member = members.get(mid, {})
            first_name = member.get('first_name', '')
            last_name = member.get('last_name', '')
            mand = active_mandates[mid]
            signed_date = mand.get('signed', '')
            member_iban = member.get('iban', '')
            xml_parts.extend([
                '      <DrctDbtTxInf>',
                f'        <PmtInfId>{seq_type}-{year}-01</PmtInfId>',
                f'        <EndToEndId>{mid}-{year}</EndToEndId>',
                '        <InstdAmt Ccy="CHF">' + coll['amount'] + '</InstdAmt>',
                '        <DrctDbtTx>',
                '          <MndtRltdInf>',
                '            <MndtId>' + coll['mandate_id'] + '</MndtId>',
                '            <SeqTp>' + coll['sequence'] + '</SeqTp>',
                '            <DtOfSgntr>' + signed_date + '</DtOfSgntr>',
                '          </MndtRltdInf>',
                '        </DrctDbtTx>',
                '        <DbtrAgt>',
                '          <FinInstnId>',
                '            <BIC>XXXXXXXX</BIC>',
                '          </FinInstnId>',
                '        </DbtrAgt>',
                '        <Dbtr>',
                f'          <Nm>{first_name} {last_name}</Nm>',
                '        </Dbtr>',
                '        <DbtrAcct>',
                '          <Id>',
                f'            <IBAN>{member_iban}</IBAN>',
                '          </Id>',
                '        </DbtrAcct>',
                '      </DrctDbtTxInf>'
            ])

        xml_parts.append('    </PmtInf>')

    xml_parts.extend(['  </CstmrDrctDbtInitn>', '</Document>'])
    return collections_out, "\n".join(xml_parts) + "\n"


def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw,
                        opening_balances_raw, config, year, today, event_income_val):
    journal_out = []
    entry_id = 0

    # 1. Opening balances from opening_balances.csv
    import sys
    print(f"DEBUG inside process_bookkeeping: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG inside: {row}", file=sys.stderr)
        account = row['account']
        amount = float(row['balance'])
        if amount > 0:
            entry_id += 1
            print(f"DEBUG: Adding opening balance entry_id={entry_id}, account={account}, amount={amount}", file=sys.stderr)
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': account, 'credit': '9100',
                                'amount': fmt(amount), 'text': 'Opening balance'})
        elif amount < 0:
            entry_id += 1
            print(f"DEBUG: Adding opening balance entry_id={entry_id}, account={account}, amount={amount}", file=sys.stderr)
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': '9100', 'credit': account,
                                'amount': fmt(abs(amount)), 'text': 'Opening balance'})
    print(f"DEBUG: After opening balances, entry_id={entry_id}, journal_out has {len(journal_out)} entries", file=sys.stderr)

    # 2. Fee items for current year only
    for row in fees_data:
        mid = row['member_id']
        fee_val = float(row['fee'])
        if fee_val > 0:
            entry_id += 1
            # Use join date if member joined after year start
            fee_date = f"{year}-01-01"
            if mid in members:
                joined_str = members[mid].get('joined', '')
                if joined_str:
                    joined_date = parse_date(joined_str)
                    if joined_date and joined_date > datetime(year, 1, 1).date():
                        fee_date = joined_date.strftime('%Y-%m-%d')
            journal_out.append({'entry_id': str(entry_id), 'date': fee_date,
                                'debit': '1100', 'credit': '3000',
                                'amount': fmt(fee_val),
                                'text': f'Fee {year} {mid}'})

    # 3. Reminder/return fees from open_items (current year only)
    for mid, items in open_items.items():
        for item in items:
            if item['kind'] in ('reminder_fee', 'return_fee') and int(item['year']) == year and item['amount_original'] > 0:
                entry_id += 1
                kind_text = item['kind'].replace('_', ' ').title()
                journal_out.append({'entry_id': str(entry_id), 'date': item['date'],
                                    'debit': '1100', 'credit': '3100',
                                    'amount': fmt(item['amount_original']),
                                    'text': f'{kind_text} {mid}'})

    # 4. Event fees for current year only
    for mid, items in open_items.items():
        for item in items:
            if item['kind'] == 'event' and int(item['year']) == year and item['amount_original'] > 0:
                entry_id += 1
                event_id = item.get('event_id', '')
                text = f'Event {event_id} {mid}' if event_id else f'Event  {mid}'
                journal_out.append({'entry_id': str(entry_id), 'date': item['date'],
                                    'debit': '1100', 'credit': '3200',
                                    'amount': fmt(item['amount_original']),
                                    'text': text})

    # 5-6. Payment allocations
    payment_totals = defaultdict(lambda: {'payment': 0.0, 'credit': 0.0})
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
            journal_out.append({'entry_id': str(entry_id), 'date': date,
                                'debit': '1020', 'credit': '1100',
                                'amount': fmt(amounts['payment']),
                                'text': f'Payment {bid}'})
        if amounts.get('credit', 0) > 0:
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': date,
                                'debit': '1020', 'credit': '2000',
                                'amount': fmt(amounts['credit']),
                                'text': f'Credit {bid}'})

    # 7. Credit used (R-47)
    for alloc in all_allocations:
        if alloc['rule'] == 'R-47':
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': alloc['date'],
                                'debit': '2000', 'credit': '1100',
                                'amount': alloc['amount'],
                                'text': f'Credit used {alloc["member_id"]}'})

    # 8. Unmatched receipts
    for u in unmatched:
        if u['reason'] == 'no_match':
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': u['date'],
                                'debit': '1020', 'credit': '2100',
                                'amount': u['amount'],
                                'text': f'Unassigned {u["booking_id"]}'})

    # 9. Returns (R-48)
    for alloc in all_allocations:
        if alloc['rule'] == 'R-48':
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': alloc['date'],
                                'debit': '1100', 'credit': '1020',
                                'amount': alloc['amount'],
                                'text': f'Return {alloc["booking_id"]}'})

    # 10. Expenses
    for row in expenses_raw:
        entry_id += 1
        amount = float(row['amount'])
        credit_account = '1000' if row.get('paid_from', '') == 'cash' else '1020'
        journal_out.append({'entry_id': str(entry_id), 'date': row['date'],
                            'debit': row['account'], 'credit': credit_account,
                            'amount': fmt(amount),
                            'text': f'Receipt {row["receipt_id"]} {row.get("text", "")}'})

    def journal_sort_key(j):
        d = parse_date(j['date']) or datetime.min.date()
        return (d, int(j['entry_id']))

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
        trial_balance.append({'account': acc, 'debit': fmt(d), 'credit': fmt(c), 'balance': fmt(d - c)})

    income = sum(accounts[acc]['credit'] - accounts[acc]['debit'] for acc in ['3000', '3100', '3200'] if acc in accounts)
    expenses = sum(accounts[acc]['debit'] - accounts[acc]['credit'] for acc in accounts if acc.startswith('4'))

    balances = {}
    for acc in ['1000', '1020', '1100', '2000', '2100']:
        balances[acc] = round2(accounts[acc]['debit'] - accounts[acc]['credit']) if acc in accounts else 0.0

    closing = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': round2(income - expenses),
        'balances': balances
    }

    return journal_out, trial_balance, closing, event_income_val


def generate_report(members, fees_data, open_items, all_allocations, journal, config, year, today, event_income, unmatched_list, collections_out):
    members_on_today = [m for m in members.values() if not parse_date(m.get('left', '')) or parse_date(m.get('left', '')) > today]
    members_count = len(members_on_today)

    by_class = defaultdict(int)
    for m in members_on_today:
        eff = get_effective_status_at(m, {}, today)
        cls = get_fee_class_for_day(m, eff, today, config)
        by_class[cls] += 1

    joined_in_year = sum(1 for m in members.values() if parse_date(m.get('joined', '')) and parse_date(m.get('joined', '')).year == year)
    left_in_year = sum(1 for m in members.values() if parse_date(m.get('left', '')) and parse_date(m.get('left', '')).year == year)

    fees_billed = round2(sum(float(f['fee']) for f in fees_data))
    fees_collected = round2(sum(float(a['amount']) for a in all_allocations if a['item_kind'] == 'fee' and a['item_year'] == str(year)))

    open_total = 0.0
    open_previous_years = 0.0
    for mid, items in open_items.items():
        for item in items:
            if float(item['amount_open']) > 0:
                open_total += item['amount_open']
                if int(item['year']) < year:
                    open_previous_years += item['amount_open']

    unassigned_receipts = round2(sum(float(j['amount']) for j in journal if j.get('credit') == '2100'))

    return {
        'year': year,
        'members_total': members_count,
        'members_by_class': {
            'adult': by_class.get('adult', 0), 'youth': by_class.get('youth', 0),
            'student': by_class.get('student', 0), 'pensioner': by_class.get('pensioner', 0),
            'honorary': by_class.get('honorary', 0), 'passive': by_class.get('passive', 0),
        },
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': fees_billed,
        'fees_collected': fees_collected,
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous_years),
        'event_income': round2(event_income),
        'unassigned_receipts': unassigned_receipts
    }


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
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'unknown_member'})
            continue
        if mid in deleted:
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'deleted'})
            continue

        member = members[mid]
        req_dt = parse_date(req_date)
        left = parse_date(member.get('left', ''))

        if req_type == 'delete':
            if left and left <= req_dt:
                total_open = sum(i['amount_open'] for i in open_items.get(mid, []) if i['amount_open'] > 0)
                has_credit = any(a['member_id'] == mid and a['item_kind'] == 'credit' for a in all_allocations)
                if total_open > 0 or has_credit:
                    privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'refused_open_items'})
                    continue
                deleted.add(mid)
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'done'})
            else:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'refused_member_active'})
        elif req_type == 'access':
            member_data = {
                'member': {k: str(member.get(k, '')) for k in ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']},
                'changes': [{k: str(a.get(k, '')) for k in ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']} for a in audit_entries if a['member_id'] == mid],
                'fees': [{k: str(f.get(k, '')) for k in ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee']} for f in fees_data if f['member_id'] == mid],
                'allocations': [{k: str(a.get(k, '')) for k in ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount']} for a in all_allocations if a['member_id'] == mid],
                'open_items': [{k: str(item.get(k, '')) for k in ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open']} for item in open_items.get(mid, [])],
                'reminders': [{k: str(r.get(k, '')) for k in ['member_id', 'year', 'level', 'open_amount', 'fee']} for r in reminders if r['member_id'] == mid],
                'events': [{k: str(e.get(k, '')) for k in ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee']} for e in event_participants if e['member_id'] == mid]
            }
            privacy_files[mid] = json.dumps(member_data, indent=2)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid, 'type': req_type, 'result': 'done'})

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

    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), find_duplicates(members),
                  ['member_id_a', 'member_id_b', 'reason'])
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
    write_csv_file(os.path.join(output_dir, 'credits.csv'), [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(credits.items()) if v > 0],
                  ['member_id', 'amount'])
    write_csv_file(os.path.join(output_dir, 'owed.csv'), [{'member_id': k, 'amount': fmt(v)} for k, v in sorted(owed.items()) if v > 0],
                  ['member_id', 'amount'])

    open_items_out = []
    for mid in sorted(open_items.keys()):
        for item in open_items[mid]:
            if float(item['amount_open']) > 0:
                open_items_out.append({'member_id': mid, 'year': str(item['year']), 'kind': item['kind'],
                                       'date': item['date'], 'amount_original': fmt(item['amount_original']),
                                       'amount_open': fmt(item['amount_open'])})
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
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections_out,
                  ['mandate_id', 'member_id', 'sequence', 'amount'])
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
        run_batch(args[1], None)
        serve(args[1], int(args[2]))
    else:
        if len(args) < 2:
            print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        run_batch(args[1], args[2])


def run_batch(input_dir, output_dir):
    config = read_json_file(os.path.join(input_dir, 'config.json'))
    year = config['year']
    today = parse_date(config['today'])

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

    # Process member changes
    members, audit_entries, rejected_changes = process_members_changes(members_raw, member_changes_raw, today)

    # Build changes_by_member for lookups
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

    # Create open items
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
            member = members.get(mid, {})
            joined = parse_date(member.get('joined', ''))
            fee_date = f"{year}-01-01"
            if joined and joined > datetime(year, 1, 1).date():
                fee_date = joined.strftime('%Y-%m-%d')
            open_items[mid].append({
                'member_id': mid, 'year': year, 'kind': 'fee',
                'date': fee_date,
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
        fee_val = float(ep['fee'])
        if fee_val > 0:
            event_income_total += fee_val
            exists = any(item['year'] == year and item['kind'] == 'event' and item.get('event_id') == ep['event_id'] for item in open_items.get(ep['member_id'], []))
            if not exists:
                open_items[ep['member_id']].append({
                    'member_id': ep['member_id'], 'year': year, 'kind': 'event',
                    'date': event_date.strftime('%Y-%m-%d') if event_date else f"{year}-01-01",
                    'event_id': ep['event_id'],
                    'amount_original': fee_val,
                    'amount_open': fee_val
                })

    # Determine active mandates for R-62
    active_mandates_for_reminders = set()
    collection_date = parse_date(config['collection_date'])
    for row in mandates_raw:
        mid = row['member_id']
        signed = parse_date(row.get('signed', ''))
        status = row.get('status', '')
        if status == 'active' and signed and signed <= today:
            if mid in members:
                member_left = parse_date(members[mid].get('left', ''))
                if not member_left or member_left > collection_date:
                    active_mandates_for_reminders.add(mid)

    # Process payments
    all_allocations, unmatched, credits, returned_members = process_payments(
        members, open_items, credits_prev_raw, config, input_dir, today, year,
        bank_csv_files, camt_files, changes_by_member
    )

    # Process reminders
    reminders, letters = process_reminders(
        members, open_items, config, year, today, reminders_prev_raw, reminder_blocks_raw,
        active_mandates_for_reminders
    )

    # Add reminder fee items
    for rem in reminders:
        mid = rem['member_id']
        fee_amt = float(rem['fee'])
        if fee_amt > 0:
            open_items[mid].append({
                'member_id': mid, 'year': year, 'kind': 'reminder_fee',
                'date': today.strftime('%Y-%m-%d'),
                'amount_original': fee_amt,
                'amount_open': fee_amt
            })

    # Process direct debit
    collections_out, pain008_xml = process_direct_debit(
        members, open_items, mandates_raw, collections_prev_raw, config, today, year, returned_members
    )

    # Bookkeeping
    print(f"DEBUG: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG:   {row}", file=sys.stderr)
    journal, trial_balance, closing, _ = process_bookkeeping(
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

    # Add audit entries for deletions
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

    owed = compute_owed(open_items)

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
