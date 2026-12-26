#!/usr/bin/env python3
"""Club administration program - full version."""
import csv
import json
import math
import os
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET


def round2(x):
    return float(math.floor(float(x) * 100 + 0.5) / 100)


def fmt(x):
    return f"{float(x):.2f}"


def norm_name(name):
    if not name:
        return ""
    s = name.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r' +', ' ', s).strip()
    return s


def lev(s1, s2):
    if len(s1) < len(s2):
        return lev(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (c1 != c2)))
        prev = curr
    return prev[-1]


def pd(s):
    if not s or s.strip() == '':
        return None
    return datetime.strptime(s.strip(), '%Y-%m-%d').date()


def pt(s):
    if not s or s.strip() == '':
        return None
    return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')


def write_csv(path, rows, header):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        for row in rows:
            w.writerow(row)


def write_json(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def read_csv_file(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def read_config(d):
    p = os.path.join(d, 'config.json')
    if not os.path.exists(p):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    with open(p) as f:
        return json.load(f)


def get_files(d, prefix):
    r = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.startswith(prefix) and f != prefix:
                r.append(os.path.join(d, f))
    return r


def iks(k):
    return {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 99}.get(k, 99)


def get_fee_class_for_date(member, date, changes_map):
    mid = member['member_id']
    status = member.get('_orig_status', member['status'])
    if mid in changes_map:
        for ch in changes_map[mid]:
            ch_date = pd(ch['date'])
            if ch_date is not None and ch_date <= date and ch['field'] == 'status':
                status = ch['new_value']

    if status == 'honorary':
        return 'honorary'
    if status == 'passive':
        return 'passive'

    bd = pd(member['birth_date'])
    if bd is None:
        return 'adult'

    # Use simple year difference for fee class
    age = date.year - bd.year

    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def main(input_dir, output_dir):
    config = read_config(input_dir)
    year = config['year']
    today = pd(config['today'])
    due_date = pd(config['due_date'])
    collection_date = pd(config['collection_date'])
    fees_cfg = config['fees']
    family_cap = config['family_cap']
    return_fee_val = config['return_fee']
    reminder_fees_cfg = config['reminder_fees']
    creditor = config['creditor']

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    oi_prev = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    cr_prev = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    disc_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    bank_files = get_files(input_dir, 'bank_')
    camt_files = get_files(input_dir, 'camt_')
    exp_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    ob_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    rem_prev = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    rem_blk = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    mand_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    coll_prev = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
    evt_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
    reg_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    priv_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))

    # Step 1: Apply member changes (R-10)
    members, audit_lines, rejected_changes = apply_changes(members_raw, changes_raw, today)

    # Build changes_map for fee class calculation
    changes_map = defaultdict(list)
    for ch in changes_raw:
        cdate = pd(ch['date'])
        if cdate is not None and cdate <= today:
            changes_map[ch['member_id']].append(ch)

    # Step 2: Compute fees (Section 4)
    fees_rows = compute_fees(members, config, year, disc_raw, family_cap, fees_cfg, changes_map)

    # Step 3: Create open items (Section 5)
    open_items = []
    for row in oi_prev:
        yr = int(row['year'])
        open_items.append({
            'member_id': row['member_id'],
            'year': yr, 'kind': row['kind'],
            'date': row.get('date', f'{yr}-01-01'),
            'amount_original': float(row['amount']),
            'amount_open': float(row['amount'])
        })

    for fr in fees_rows:
        if fr['fee'] > 0:
            m = members.get(fr['member_id'], {})
            joined = pd(m.get('joined', ''))
            fee_date = f"{year}-01-01"
            if joined and joined > datetime(year, 1, 1).date():
                fee_date = joined.isoformat()
            open_items.append({
                'member_id': fr['member_id'],
                'year': year, 'kind': 'fee',
                'date': fee_date,
                'amount_original': fr['fee'],
                'amount_open': fr['fee']
            })

    items_by_member = defaultdict(list)
    for item in open_items:
        items_by_member[item['member_id']].append(item)
    for mid in items_by_member:
        items_by_member[mid].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))

    # Step 4: Compute events (Section 10)
    evt_parts, evt_summary, guest_cash_events = compute_events(
        evt_raw, reg_raw, members, config, year, today, changes_map
    )
    for ep in evt_parts:
        if ep['fee'] > 0 and ep['status'] in ('place', 'cancelled_late') and ep['member_id']:
            open_items.append({
                'member_id': ep['member_id'],
                'year': int(ep['event_date'].split('-')[0]) if ep['event_date'] else year,
                'kind': 'event',
                'date': ep['event_date'] or '',
                'amount_original': ep['fee'],
                'amount_open': ep['fee']
            })
            items_by_member[ep['member_id']].append(open_items[-1])
            items_by_member[ep['member_id']].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))

    # Step 5: Use previous credits (R-47)
    credits_prev_map = defaultdict(float)
    for row in cr_prev:
        credits_prev_map[row['member_id']] += float(row['amount'])

    credit_used_start = []
    credits_prev_persist = {}
    for mid in sorted(credits_prev_map.keys()):
        amt = credits_prev_map[mid]
        if amt > 0:
            _apply_credit(mid, amt, f"{year}-01-01", items_by_member)
            credit_used_start.append({'member_id': mid, 'amount': amt, 'date': f"{year}-01-01"})
            # If no open items existed, the credit persists - track separately
            # Don't add to items_by_member since it would interfere with bank matching
            # Don't add to open_items since credits from credits_prev shouldn't appear in open_items.csv

    # Step 6: Process bank lines (Section 6)
    all_lines, unmatched_lines, allocations_list, return_bookings = process_bank(
        bank_files, camt_files, members, items_by_member, open_items, config, year, today, return_fee_val, changes_map
    )

    # Step 7: Use credits again at end (R-47)
    credit_used_end = []
    for mid in sorted(credits_prev_map.keys()):
        rem_credit = _get_credit_amount(mid, items_by_member)
        if rem_credit > 0:
            _apply_credit(mid, rem_credit, today.isoformat(), items_by_member)
            credit_used_end.append({'member_id': mid, 'amount': rem_credit, 'date': today.isoformat()})

    # Step 8: Reminders (Section 8)
    reminders_rows, letters = compute_reminders(
        members, items_by_member, rem_prev, rem_blk, config, year, today, changes_map
    )
    for r in reminders_rows:
        if r['fee'] > 0:
            open_items.append({
                'member_id': r['member_id'],
                'year': today.year, 'kind': 'reminder_fee',
                'date': today.isoformat(),
                'amount_original': r['fee'],
                'amount_open': r['fee']
            })
            items_by_member[r['member_id']].append(open_items[-1])
            items_by_member[r['member_id']].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))

    # Step 9: Bookkeeping (Section 7)
    journal, trial_bal, closing = compute_bookkeeping(
        members, open_items, items_by_member, allocations_list, exp_raw, ob_raw,
        config, year, today, return_fee_val, credit_used_start, credit_used_end, guest_cash_events
    )

    # Step 10: Direct debit (Section 9)
    coll_rows, pain008 = compute_dd(
        members, mand_raw, coll_prev, items_by_member, config, year, today, collection_date, creditor
    )

    # Step 11: Report (Section 11)
    report = compute_report(
        members, fees_rows, open_items, items_by_member, allocations_list, exp_raw,
        config, year, today, journal
    )

    # Step 12: Privacy (Section 12)
    priv_log, priv_data, deleted_members = compute_privacy(
        priv_raw, members, audit_lines, fees_rows, allocations_list,
        open_items, items_by_member, reminders_rows, evt_parts, config, year, today
    )

    # Anonymize deleted members
    for mid in deleted_members:
        if mid in members:
            m = members[mid]
            m['first_name'] = 'deleted'
            m['last_name'] = ''
            m['street'] = ''
            m['zip'] = ''
            m['city'] = ''
            m['email'] = ''
            m['iban'] = ''

    dupes = compute_dupes(members)
    credits_out = compute_credits_out(items_by_member)
    # Add credits from credits_prev that persist (not in items_by_member)
    for mid, amt in credits_prev_persist.items():
        if mid not in items_by_member or not any(i["kind"] == "credit" and i["amount_open"] > 0 for i in items_by_member.get(mid, [])):
            credits_out.append([mid, fmt(amt)])
    credits_out.sort(key=lambda x: x[0])
    owed_out = compute_owed_out(items_by_member)

    os.makedirs(output_dir, exist_ok=True)

    # F-01
    write_csv(os.path.join(output_dir, 'members_current.csv'),
              [[m['member_id'], m['first_name'], m['last_name'], m['birth_date'], m['street'], m['zip'], m['city'],
                m['email'], m['iban'], m['family_id'], m['status'], m['joined'], m['left']]
               for m in sorted(members.values(), key=lambda x: x['member_id'])],
              ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
               'email', 'iban', 'family_id', 'status', 'joined', 'left'])

    # F-02
    write_csv(os.path.join(output_dir, 'duplicates.csv'),
              [[a, b, r] for a, b, r in dupes],
              ['member_id_a', 'member_id_b', 'reason'])

    # F-03
    write_csv(os.path.join(output_dir, 'rejected_changes.csv'),
              [[c['change_id'], c['member_id'], c['field'], c['reason']] for c in rejected_changes],
              ['change_id', 'member_id', 'field', 'reason'])

    # F-04
    audit_out = []
    for l in audit_lines:
        audit_out.append([l['date'], l['change_id'], l['member_id'], l['field'], l['old_value'], l['new_value']])
    # Add audit lines for deleted members using the privacy request_id
    # Sort by date to ensure we pick the first delete request
    sorted_priv_requests = sorted(priv_raw, key=lambda x: (x.get('date', ''), x.get('request_id', '')))
    deleted_audit_added = set()
    for priv_req in sorted_priv_requests:
        if priv_req['type'] == 'delete' and priv_req['member_id'] in deleted_members and priv_req['member_id'] not in deleted_audit_added:
            audit_out.append([priv_req['date'], priv_req['request_id'], priv_req['member_id'], '*', '', 'deleted'])
            deleted_audit_added.add(priv_req['member_id'])
    write_csv(os.path.join(output_dir, 'audit.csv'), audit_out,
              ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    # F-10
    fees_out = [[r['member_id'], r['year'], r['class_h1'], r['class_h2'], fmt(r['fee_h1']), fmt(r['fee_h2']),
                 fmt(r['discount']), fmt(r['family_reduction']), fmt(r['fee'])]
                for r in sorted(fees_rows, key=lambda x: (x['member_id'], x['year']))]
    write_csv(os.path.join(output_dir, 'fees.csv'), fees_out,
              ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])

    # F-20
    alloc_out = sorted(allocations_list, key=lambda x: (x['date'], x['booking_id'], x['member_id'],
                                                         x['item_year'], iks(x['item_kind']), x['rule']))
    write_csv(os.path.join(output_dir, 'allocations.csv'),
              [[a['booking_id'], a['date'], a['member_id'], a['rule'], str(a['item_year']),
                a['item_kind'], fmt(a['amount'])] for a in alloc_out],
              ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    # F-21
    write_csv(os.path.join(output_dir, 'unmatched.csv'),
              [[u['booking_id'], u['date'], u['amount'], u['sender'], u['reference'], u['reason']]
               for u in unmatched_lines],
              ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    # F-22
    write_csv(os.path.join(output_dir, 'credits.csv'), credits_out,
              ['member_id', 'amount'])

    # F-23
    write_csv(os.path.join(output_dir, 'owed.csv'), owed_out,
              ['member_id', 'amount'])

    # F-24
    oi_out = sorted(open_items, key=lambda x: (x['member_id'], x['year'], iks(x['kind']), x['date']))
    write_csv(os.path.join(output_dir, 'open_items.csv'),
              [[i['member_id'], str(i['year']), i['kind'], i['date'], fmt(i['amount_original']),
                fmt(i['amount_open'])]
               for i in oi_out if i['amount_open'] > 0],
              ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    # F-40
    write_csv(os.path.join(output_dir, 'reminders.csv'),
              [[r['member_id'], r['year'], r['level'], fmt(r['open_amount']), fmt(r['fee'])]
               for r in reminders_rows],
              ['member_id', 'year', 'level', 'open_amount', 'fee'])

    # F-41
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    if os.path.exists(letters_dir):
        for f in os.listdir(letters_dir):
            os.remove(os.path.join(letters_dir, f))
    for mid, content in letters.items():
        with open(os.path.join(letters_dir, f'{mid}.txt'), 'w', encoding='utf-8') as f:
            f.write(content)

    # F-30
    journal.sort(key=lambda x: (x['date'], x['entry_id']))
    for i, e in enumerate(journal, 1):
        e['entry_id'] = i
    write_csv(os.path.join(output_dir, 'journal.csv'),
              [[e['entry_id'], e['date'], e['debit'], e['credit'], fmt(e['amount']), e['text']]
               for e in journal],
              ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    # F-31
    tb_out = [[acc, fmt(tb['debit']), fmt(tb['credit']), fmt(tb['debit'] - tb['credit'])]
              for acc, tb in sorted(trial_bal.items())]
    write_csv(os.path.join(output_dir, 'trial_balance.csv'), tb_out,
              ['account', 'debit', 'credit', 'balance'])

    # F-32
    write_json(os.path.join(output_dir, 'closing.json'), closing)

    # F-50
    if pain008 is not None:
        with open(os.path.join(output_dir, 'pain008.xml'), 'w', encoding='utf-8') as f:
            f.write(pain008)

    # F-51
    write_csv(os.path.join(output_dir, 'collections.csv'),
              [[r['mandate_id'], r['member_id'], r['sequence'], fmt(r['amount'])] for r in coll_rows],
              ['mandate_id', 'member_id', 'sequence', 'amount'])

    # F-60
    ep_out = sorted(evt_parts, key=lambda x: (x['event_id'], x['registered_at'] or '', x['reg_id']))
    write_csv(os.path.join(output_dir, 'event_participants.csv'),
              [[ep['event_id'], ep['reg_id'], ep['member_id'], ep['guest_name'], ep['status'], fmt(ep['fee'])]
               for ep in ep_out],
              ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    # F-61
    es_out = [[es['event_id'], es['name'], es['date'], str(es['capacity']), str(es['places']),
               str(es['waitlist']), fmt(es['inc_mem']), fmt(es['inc_guest'])]
              for es in sorted(evt_summary, key=lambda x: x['event_id'])]
    write_csv(os.path.join(output_dir, 'events_summary.csv'), es_out,
              ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'])

    # F-70
    write_json(os.path.join(output_dir, 'report.json'), report)

    # F-80
    pl_out = [[p['request_id'], p['date'], p['member_id'], p['type'], p['result']] for p in priv_log]
    write_csv(os.path.join(output_dir, 'privacy_log.csv'), pl_out,
              ['request_id', 'date', 'member_id', 'type', 'result'])

    # Privacy files
    priv_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(priv_dir, exist_ok=True)
    for mid, pdata in priv_data.items():
        with open(os.path.join(priv_dir, f'{mid}.json'), 'w', encoding='utf-8') as f:
            json.dump(pdata, f, indent=2, ensure_ascii=False)
            f.write('\n')


def _apply_credit(mid, amt, date_str, items_by_member):
    """Apply credit to open items for a member."""
    items = [i for i in items_by_member.get(mid, []) if i['amount_open'] > 0 and i['kind'] != 'credit']
    items.sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
    remaining = amt
    for item in items:
        if remaining <= 0:
            break
        alloc = min(remaining, item['amount_open'])
        item['amount_open'] = round2(item['amount_open'] - alloc)
        remaining = round2(remaining - alloc)


def _get_credit_amount(mid, items_by_member):
    """Get total credit amount for a member."""
    total = 0.0
    for item in items_by_member.get(mid, []):
        if item['kind'] == 'credit':
            total += item['amount_open']
    return total


def compute_credits_out(items_by_member):
    credits = defaultdict(float)
    for mid, items in items_by_member.items():
        for i in items:
            if i['kind'] == 'credit':
                credits[mid] += i['amount_open']
    return [[mid, fmt(round2(amt))] for mid, amt in sorted(credits.items()) if amt > 0]


def compute_owed_out(items_by_member):
    owed = defaultdict(float)
    for mid, items in items_by_member.items():
        for i in items:
            if i['amount_open'] > 0 and i['kind'] != 'credit':
                owed[mid] += i['amount_open']
    return [[mid, fmt(round2(amt))] for mid, amt in sorted(owed.items()) if amt > 0]


def apply_changes(members_raw, changes_raw, today):
    members = {}
    for row in members_raw:
        members[row['member_id']] = dict(row)
    audit_lines = []
    rejected = []
    valid_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'}

    sorted_changes = sorted(changes_raw, key=lambda x: (pd(x['date']) or datetime.max.date(), x['change_id']))
    for ch in sorted_changes:
        cdate = pd(ch['date'])
        if cdate is None or cdate > today:
            continue
        mid = ch['member_id']
        field = ch['field']
        if mid not in members:
            rejected.append({'change_id': ch['change_id'], 'member_id': mid, 'field': field, 'reason': 'unknown_member'})
            continue
        if field not in valid_fields:
            rejected.append({'change_id': ch['change_id'], 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue
        old = members[mid][field]
        members[mid][field] = ch['new_value']
        if field == 'status' and '_orig_status' not in members[mid]:
            members[mid]['_orig_status'] = old
        audit_lines.append({'date': cdate.isoformat(), 'change_id': ch['change_id'], 'member_id': mid,
                            'field': field, 'old_value': old, 'new_value': ch['new_value']})

    for mid, m in members.items():
        if '_orig_status' not in m:
            m['_orig_status'] = m['status']
    return members, audit_lines, rejected


def compute_fees(members, config, year, disc_raw, family_cap, fees_cfg, changes_map):
    discounts = {}
    for row in disc_raw:
        if int(row['year']) == year:
            discounts[row['member_id']] = float(row['percent'])

    mf = {}
    for mid, m in members.items():
        h1c = get_fee_class_for_date(m, datetime(year, 1, 1).date(), changes_map)
        h2c = get_fee_class_for_date(m, datetime(year, 7, 1).date(), changes_map)

        h1_owed = h2_owed = False
        h1_f = h2_f = 0.0

        joined = pd(m['joined'])
        left = pd(m['left'])
        h1s, h1e = datetime(year, 1, 1).date(), datetime(year, 6, 30).date()
        h2s, h2e = datetime(year, 7, 1).date(), datetime(year, 12, 31).date()

        if joined is None or joined <= h1e:
            if left is None or left >= h1s:
                h1_owed = True
                h1_f = fees_cfg.get(h1c, 120) / 2.0
        if joined is None or joined <= h2e:
            if left is None or left >= h2s:
                h2_owed = True
                h2_f = fees_cfg.get(h2c, 120) / 2.0

        total = round2(h1_f + h2_f)
        mf[mid] = {'class_h1': h1c, 'class_h2': h2c, 'fee_h1': h1_f, 'fee_h2': h2_f,
                   'total_fee': total, 'h1_owed': h1_owed, 'h2_owed': h2_owed,
                   'discount': 0.0, 'family_reduction': 0.0}

    for mid in members:
        if mid in discounts:
            d = round2(mf[mid]['total_fee'] * discounts[mid] / 100)
            mf[mid]['discount'] = d
            mf[mid]['total_fee'] = round2(mf[mid]['total_fee'] - d)

    # Apply family cap (R-23)
    families = defaultdict(list)
    for mid, m in members.items():
        if m['family_id']:
            families[m['family_id']].append(mid)
    for fid, mids in families.items():
        if len(mids) <= 1:
            continue
        mids_sorted = sorted(mids, key=lambda x: (members[x]['birth_date'], x), reverse=True)
        total_d = round2(sum(mf[mid]['total_fee'] for mid in mids))
        if total_d > family_cap:
            need = round2(total_d - family_cap)
            for mid in mids_sorted:
                if need <= 0:
                    break
                if mf[mid]['total_fee'] <= 0:
                    continue
                r = min(need, mf[mid]['total_fee'])
                mf[mid]['family_reduction'] = round2(mf[mid]['family_reduction'] + r)
                need = round2(need - r)

    rows = []
    for mid, m in members.items():
        f = mf[mid]
        if not f['h1_owed'] and not f['h2_owed']:
            continue
        fr = f['family_reduction']
        fee = max(0, round2(f['total_fee'] - fr))
        rows.append({'member_id': mid, 'year': year,
                     'class_h1': f['class_h1'] if f['h1_owed'] else '',
                     'class_h2': f['class_h2'] if f['h2_owed'] else '',
                     'fee_h1': f['fee_h1'] if f['h1_owed'] else 0.0,
                     'fee_h2': f['fee_h2'] if f['h2_owed'] else 0.0,
                     'discount': f['discount'], 'family_reduction': fr, 'fee': fee})
    return rows


def compute_dupes(members):
    mids = sorted(members.keys())
    name_map = {}
    email_map = defaultdict(list)
    for mid in mids:
        m = members[mid]
        name_map[mid] = norm_name(f"{m['first_name']} {m['last_name']}")
        if m['email']:
            email_map[m['email'].lower()].append(mid)

    email_dupes = set()
    for em, ms in email_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i + 1, len(ms)):
                    email_dupes.add((min(ms[i], ms[j]), max(ms[i], ms[j])))

    bn_map = defaultdict(list)
    for mid in mids:
        if members[mid]['birth_date']:
            bn_map[(members[mid]['birth_date'], name_map[mid])].append(mid)
    name_dupes = set()
    for key, ms in bn_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i + 1, len(ms)):
                    name_dupes.add((min(ms[i], ms[j]), max(ms[i], ms[j])))

    result = []
    for a, b in email_dupes:
        result.append((a, b, 'email'))
    for a, b in name_dupes:
        if (a, b) not in email_dupes:
            result.append((a, b, 'name_birth'))
    return sorted(result, key=lambda x: (x[0], x[1]))


def find_member_by_id_ref(reference, members):
    pattern = r'(?:^|[^a-zA-Z0-9])(M[-\s]?\d{4})(?:[^a-zA-Z0-9]|$)'
    matches = re.findall(pattern, reference, re.IGNORECASE)
    cleaned = []
    seen = set()
    for m in matches:
        c = re.sub(r'[^a-zA-Z0-9]', '', m).upper()
        if c.startswith('M') and c in members and c not in seen:
            cleaned.append(c)
            seen.add(c)
    cleaned = list(dict.fromkeys(cleaned))
    if len(cleaned) == 1:
        return cleaned
    if len(cleaned) > 1:
        return cleaned
    return []


def find_member_by_iban(sender_iban, members):
    if not sender_iban:
        return []
    ci = sender_iban.replace(' ', '').upper()
    return [mid for mid, m in members.items() if m['iban'] and m['iban'].replace(' ', '').upper() == ci]


def find_member_by_name(reference, sender, members):
    nr = norm_name(reference)
    ns = norm_name(sender)
    matches = []
    for mid, m in members.items():
        nf = norm_name(m['first_name'])
        nl = norm_name(m['last_name'])
        for text in [nr, ns]:
            words = text.split()
            for sl in [2, 3]:
                for st in range(len(words) - sl + 1):
                    seq = ' '.join(words[st:st + sl])
                    t1 = f"{nf} {nl}"
                    t2 = f"{nl} {nf}"
                    # Use length difference <= 1 and Levenshtein <= 2
                    if abs(len(seq) - len(t1)) <= 1 and lev(seq, t1) <= 2 and mid not in matches:
                        matches.append(mid)
                    if abs(len(seq) - len(t2)) <= 1 and lev(seq, t2) <= 2 and mid not in matches:
                        matches.append(mid)
    return matches


def find_member_by_family(reference, sender, members):
    """Find members by family matching (R-41).
    Returns a list of member IDs if a family is found, or None if no family match."""
    nr = norm_name(reference)
    ns = norm_name(sender)

    families_with_last_name = defaultdict(set)

    for text in [nr, ns]:
        words = text.split()
        for i, w in enumerate(words):
            if w in ('familie', 'family', 'fam') and i + 1 < len(words):
                norm_last = norm_name(words[i + 1])
                for mid, m in members.items():
                    if m['family_id'] and m.get('left', '') == '' and norm_name(m['last_name']) == norm_last:
                        families_with_last_name[m['family_id']].add(mid)

    if not families_with_last_name:
        return None

    unique_families = list(families_with_last_name.keys())

    if len(unique_families) == 1:
        return sorted(families_with_last_name[unique_families[0]])

    # Multiple families with same last name - return family IDs for R-42/R-43 resolution
    return unique_families


def process_bank(bank_files, camt_files, members, items_by_member, open_items, config, year, today, return_fee_val, changes_map):
    all_lines = []
    seen = {}

    for f in bank_files:
        with open(f) as fh:
            for row in csv.DictReader(fh):
                bid = row['booking_id']
                if bid not in seen:
                    seen[bid] = {
                        'booking_id': bid,
                        'date': pd(row['date']),
                        'amount': float(row['amount']),
                        'sender': row.get('sender', ''),
                        'sender_iban': row.get('sender_iban', ''),
                        'reference': row.get('reference', ''),
                        'rvsl_ind': False
                    }
                    all_lines.append(seen[bid])

    for f in camt_files:
        try:
            tree = ET.parse(f)
            root = tree.getroot()
        except Exception:
            continue
        for ns_uri in ['urn:iso:std:iso:20022:tech:xsd:camt.053.001.08', 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04']:
            ntrys = root.findall(f'.//{ns_uri}Ntry')
            if ntrys:
                for ntry in ntrys:
                    asr = ntry.find(f'{ns_uri}AcctSvcrRef')
                    nr2 = ntry.find(f'{ns_uri}NtryRef')
                    bid = (asr.text if asr is not None else '') or (nr2.text if nr2 is not None else '')
                    bd = ntry.find(f'{ns_uri}BookgDt/{ns_uri}Dt')
                    bdate = pd(bd.text) if bd is not None and bd.text else None
                    amt = 0.0
                    ae = ntry.find(f'{ns_uri}Amt')
                    if ae is not None:
                        amt = float(ae.text)
                    cd = ntry.find(f'{ns_uri}CdtDbtInd')
                    if cd is not None and cd.text == 'DBIT':
                        amt = -amt
                    txdtls = ntry.find(f'{ns_uri}NtryDtls/{ns_uri}TxDtls')
                    sender = ''
                    sender_iban = ''
                    reference = ''
                    rvsl_ind = False
                    if txdtls is not None:
                        ri = txdtls.find(f'{ns_uri}RmtInf/{ns_uri}Ustrd')
                        if ri is not None:
                            reference = ri.text or ''
                        rvsl = txdtls.find(f'{ns_uri}RvslInd')
                        if rvsl is not None and rvsl.text == 'true':
                            rvsl_ind = True
                        rlp = txdtls.find(f'{ns_uri}RltdPties')
                        if rlp is not None:
                            dn = rlp.find(f'{ns_uri}Dbtr/{ns_uri}Nm')
                            if dn is not None:
                                sender = dn.text or ''
                            else:
                                dpn = rlp.find(f'{ns_uri}Dbtr/{ns_uri}Pty/{ns_uri}Nm')
                                if dpn is not None:
                                    sender = dpn.text or ''
                            da = rlp.find(f'{ns_uri}DbtrAcct')
                            if da is not None:
                                ib = da.find(f'{ns_uri}Id/{ns_uri}IBAN')
                                if ib is not None:
                                    sender_iban = ib.text or ''
                    line = {
                        'booking_id': bid,
                        'date': bdate,
                        'amount': amt,
                        'sender': sender,
                        'sender_iban': sender_iban,
                        'reference': reference,
                        'rvsl_ind': rvsl_ind
                    }
                    if bid not in seen:
                        seen[bid] = line
                        all_lines.append(line)
                    else:
                        seen[bid] = line
                break

    all_lines.sort(key=lambda x: (x['date'] or datetime.min.date(), x['booking_id']))

    allocs = []
    unmatched = []
    returns = {}
    payments = {}

    for line in all_lines:
        bid, bdate, amount = line['booking_id'], line['date'], line['amount']
        sender, sender_iban, reference = line['sender'], line['sender_iban'], line['reference']
        rvsl_ind = line['rvsl_ind']

        if amount < 0 or rvsl_ind:
            if 'RETURN' in reference.upper():
                rm = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
                if rm:
                    rbid = rm.group(1)
                    if rbid in payments:
                        rallocs = payments[rbid]
                        for mem_id, orig_amt, rule in rallocs:
                            for item in items_by_member[mem_id]:
                                if item['amount_open'] < item['amount_original']:
                                    diff = min(orig_amt, item['amount_open'])
                                    item['amount_open'] = round2(item['amount_open'] + diff)
                                    orig_amt -= diff
                                    if orig_amt <= 0:
                                        break
                        mems_affected = set(m[0] for m in rallocs)
                        if mems_affected:
                            low = min(mems_affected)
                            open_items.append({
                                'member_id': low,
                                'year': bdate.year if bdate else year,
                                'kind': 'return_fee',
                                'date': bdate.isoformat() if bdate else '',
                                'amount_original': return_fee_val,
                                'amount_open': return_fee_val
                            })
                            items_by_member[low].append(open_items[-1])
                            items_by_member[low].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        allocs.append({
                            'booking_id': bid,
                            'date': bdate.isoformat() if bdate else '',
                            'member_id': '',
                            'rule': 'R-48',
                            'item_year': year,
                            'item_kind': 'credit',
                            'amount': amount
                        })
                        returns[rbid] = mems_affected
                        continue
            unmatched.append({
                'booking_id': bid,
                'date': bdate.isoformat() if bdate else '',
                'amount': fmt(amount),
                'sender': sender,
                'reference': reference,
                'reason': 'unknown_return'
            })
            continue

        matched = []
        rule = ''

        # R-40: Member ID reference
        mids_ref = find_member_by_id_ref(reference, members)
        if len(mids_ref) == 1:
            matched, rule = mids_ref, 'R-40'
        elif len(mids_ref) > 1:
            matched, rule = mids_ref, 'R-45'
        else:
            # R-41: Family matching
            fm_result = find_member_by_family(reference, sender, members)
            if isinstance(fm_result, list) and len(fm_result) > 0:
                # Check if it's a list of member IDs or family IDs
                first_item = fm_result[0]
                if first_item.startswith('M') and first_item in members:
                    # It's a list of member IDs
                    matched, rule = fm_result, 'R-41'
                else:
                    # It's a list of family IDs - need R-42/R-43 resolution
                    unique_families = fm_result
                    # R-42: Check IBAN
                    iban_matches = find_member_by_iban(sender_iban, members)
                    if len(iban_matches) == 1:
                        target_family = members[iban_matches[0]]['family_id']
                        if target_family in unique_families:
                            matched = [mid for mid, m in members.items() if m['family_id'] == target_family]
                            matched.sort()
                            rule = 'R-41'
                        else:
                            matched, rule = iban_matches, 'R-42'
                    elif len(iban_matches) == 0:
                        # R-43: Check name
                        name_matches = find_member_by_name(reference, sender, members)
                        if len(name_matches) == 1:
                            target_family = members[name_matches[0]]['family_id']
                            if target_family in unique_families:
                                matched = [mid for mid, m in members.items() if m['family_id'] == target_family]
                                matched.sort()
                                rule = 'R-41'
                            else:
                                matched, rule = name_matches, 'R-43'
                        else:
                            matched, rule = [], ''
                    else:
                        matched, rule = iban_matches, 'R-42'
            else:
                # R-42: IBAN
                im = find_member_by_iban(sender_iban, members)
                if len(im) == 1:
                    matched, rule = im, 'R-42'
                else:
                    # R-43: Name
                    nm = find_member_by_name(reference, sender, members)
                    if len(nm) == 1:
                        matched, rule = nm, 'R-43'
                    else:
                        matched, rule = [], ''

        if matched:
            if rule == 'R-41':
                matched.sort()
            remaining = amount
            member_allocs = []
            if rule == 'R-45':
                for i, mem_id in enumerate(matched):
                    if remaining <= 0:
                        break
                    for item in items_by_member[mem_id]:
                        if remaining <= 0:
                            break
                        if item['amount_open'] > 0:
                            alloc = min(remaining, item['amount_open'])
                            item['amount_open'] = round2(item['amount_open'] - alloc)
                            remaining = round2(remaining - alloc)
                            allocs.append({
                                'booking_id': bid,
                                'date': bdate.isoformat() if bdate else '',
                                'member_id': mem_id,
                                'rule': rule,
                                'item_year': item['year'],
                                'item_kind': item['kind'],
                                'amount': alloc
                            })
                            member_allocs.append((mem_id, alloc, rule))
                    if i == len(matched) - 1 and remaining > 0:
                        allocs.append({
                            'booking_id': bid,
                            'date': bdate.isoformat() if bdate else '',
                            'member_id': mem_id,
                            'rule': rule,
                            'item_year': year,
                            'item_kind': 'credit',
                            'amount': remaining
                        })
                        # Create credit item for open_items tracking
                        open_items.append({
                            'member_id': mem_id,
                            'year': year,
                            'kind': 'credit',
                            'date': bdate.isoformat() if bdate else '',
                            'amount_original': remaining,
                            'amount_open': remaining
                        })
                        items_by_member[mem_id].append(open_items[-1])
                        items_by_member[mem_id].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        member_allocs.append((mem_id, remaining, rule))
            else:
                for mem_id in matched:
                    if remaining <= 0:
                        break
                    for item in items_by_member[mem_id]:
                        if remaining <= 0:
                            break
                        if item['amount_open'] > 0:
                            alloc = min(remaining, item['amount_open'])
                            item['amount_open'] = round2(item['amount_open'] - alloc)
                            remaining = round2(remaining - alloc)
                            allocs.append({
                                'booking_id': bid,
                                'date': bdate.isoformat() if bdate else '',
                                'member_id': mem_id,
                                'rule': rule,
                                'item_year': item['year'],
                                'item_kind': item['kind'],
                                'amount': alloc
                            })
                            member_allocs.append((mem_id, alloc, rule))
                if remaining > 0:
                    cm = min(matched)
                    allocs.append({
                        'booking_id': bid,
                        'date': bdate.isoformat() if bdate else '',
                        'member_id': cm,
                        'rule': rule,
                        'item_year': year,
                        'item_kind': 'credit',
                        'amount': remaining
                    })
                    # Create credit item for open_items tracking
                    open_items.append({
                        'member_id': cm,
                        'year': year,
                        'kind': 'credit',
                        'date': bdate.isoformat() if bdate else '',
                        'amount_original': remaining,
                        'amount_open': remaining
                    })
                    items_by_member[cm].append(open_items[-1])
                    items_by_member[cm].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                    member_allocs.append((cm, remaining, rule))
            payments[bid] = member_allocs
        else:
            unmatched.append({
                'booking_id': bid,
                'date': bdate.isoformat() if bdate else '',
                'amount': fmt(amount),
                'sender': sender,
                'reference': reference,
                'reason': 'no_match'
            })

    return all_lines, unmatched, allocs, returns


def compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, changes_map):
    due_date = pd(config['due_date'])
    reminder_fees = config['reminder_fees']
    blocked = set(row['member_id'] for row in rem_blk)

    prev_levels = defaultdict(int)
    for row in rem_prev:
        if int(row['year']) == year:
            prev_levels[row['member_id']] = max(prev_levels[row['member_id']], int(row['level']))

    member_open = defaultdict(float)
    for mid, items in items_by_member.items():
        for item in items:
            if item['amount_open'] > 0 and item['kind'] not in ('reminder_fee',):
                member_open[mid] += item['amount_open']

    reminders = []
    letters = {}

    for mid in sorted(members.keys()):
        m = members[mid]
        if mid in blocked:
            continue
        if member_open.get(mid, 0) < 5.0:
            continue

        fee_open = False
        for item in items_by_member.get(mid, []):
            if item['kind'] == 'fee' and item['year'] == year and item['amount_open'] > 0:
                fee_open = True
                break
        if not fee_open:
            continue

        joined = pd(m['joined'])
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days

        if overdue_days <= 14:
            continue

        if overdue_days <= 44:
            level = 2
        elif overdue_days <= 74:
            level = 3
        else:
            level = 1

        prev = prev_levels.get(mid, 0)
        level = min(level, prev + 1)
        if level <= prev:
            continue

        open_amt = member_open.get(mid, 0)
        fee = float(reminder_fees.get(str(level), 0))

        reminders.append({'member_id': mid, 'year': year, 'level': level,
                          'open_amount': open_amt, 'fee': fee})

        letter = f"{m['first_name']} {m['last_name']}\n{m['street']}\n{m['zip']} {m['city']}\n\n"
        letter += f"Reminder {level} for the membership fee {year}\n\n"
        letter += f"Dear {m['first_name']} {m['last_name']},\n\n"
        letter += "according to our records the following amounts are still open:\n"

        items_for_member = [i for i in items_by_member.get(mid, []) if i['amount_open'] > 0]
        items_for_member.sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
        for item in items_for_member:
            if item['kind'] != 'reminder_fee':
                letter += f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}\n"

        if fee > 0:
            letter += f"  {year} reminder_fee {fmt(fee)}\n"

        letter += f"\nTotal: {fmt(open_amt + fee)}\n\n"
        if level == 1:
            letter += "Please pay within 30 days.\n"
        elif level == 2:
            letter += "Please pay within 14 days.\n"
        elif level == 3:
            letter += "This is our final notice. Please pay within 10 days.\n"
        letter += "\nSC Example, treasurer\n"
        letters[mid] = letter

    return reminders, letters


def compute_events(evt_raw, reg_raw, members, config, year, today, changes_map):
    events = {}
    for row in evt_raw:
        eid = row['event_id']
        events[eid] = {
            'event_id': eid, 'name': row['name'], 'date': row['date'],
            'capacity': int(row['capacity']), 'fee_member': float(row['fee_member']),
            'fee_guest': float(row['fee_guest']), 'deadline': row['deadline'],
            'places': 0, 'waitlist': [], 'participants': []
        }

    def reg_sort_key(r):
        cdate = r.get('cancelled_at', '')
        reg_at = r.get('registered_at', '')
        is_cancel = 0 if not cdate or cdate.strip() == '' else 1
        return (r['event_id'], reg_at, is_cancel, r['reg_id'])

    regs = sorted(reg_raw, key=reg_sort_key)

    for row in regs:
        eid = row['event_id']
        if eid not in events:
            continue
        evt = events[eid]
        reg_id = row['reg_id']
        mid = row.get('member_id', '')
        guest_name = row.get('guest_name', '')
        guest_birth = row.get('guest_birth_date', '')
        reg_at = row.get('registered_at', '')
        cancel_at = row.get('cancelled_at', '')

        if cancel_at and cancel_at.strip():
            found_idx = None
            for idx, p in enumerate(evt['participants']):
                if p['reg_id'] == reg_id:
                    found_idx = idx
                    break
            if found_idx is None:
                continue

            p = evt['participants'][found_idx]
            if p['status'] == 'place':
                evt['places'] -= 1
                if evt['waitlist']:
                    first_wait = evt['waitlist'].pop(0)
                    evt['places'] += 1
                    first_wait['status'] = 'place'
                    for pp in evt['participants']:
                        if pp['reg_id'] == first_wait['reg_id']:
                            pp['status'] = 'place'
                            break
            else:
                evt['waitlist'] = [w for w in evt['waitlist'] if w['reg_id'] != reg_id]

            dl = pd(evt['deadline'])
            ca = pd(cancel_at)
            status = 'cancelled' if ca and dl and ca <= dl else 'cancelled_late'
            evt['participants'].append({
                'reg_id': reg_id, 'member_id': mid, 'guest_name': guest_name,
                'guest_birth_date': guest_birth, 'registered_at': reg_at,
                'status': status
            })
            continue

        if evt['places'] < evt['capacity']:
            evt['places'] += 1
            status = 'place'
        else:
            status = 'waitlist'
            evt['waitlist'].append({
                'reg_id': reg_id, 'member_id': mid, 'guest_name': guest_name,
                'guest_birth_date': guest_birth, 'registered_at': reg_at
            })
        evt['participants'].append({
            'reg_id': reg_id, 'member_id': mid, 'guest_name': guest_name,
            'guest_birth_date': guest_birth, 'registered_at': reg_at, 'status': status
        })

    evt_parts = []
    evt_summary = []
    inc_mem = defaultdict(float)
    inc_guest = defaultdict(float)
    guest_cash_events = []

    for eid, evt in events.items():
        edate = evt['date']
        edate_pd = pd(edate)
        if edate_pd is None or edate_pd > today:
            continue

        for p in evt['participants']:
            fee = 0.0
            if p['status'] in ('place', 'cancelled_late'):
                if p['member_id']:
                    m = members.get(p['member_id'], {})
                    eff_status = m.get('status', 'regular')
                    if eff_status == 'honorary':
                        fee = 0.0
                    else:
                        fee = evt['fee_member']
                        bd = pd(m.get('birth_date', ''))
                        if bd and edate_pd and (edate_pd - bd).days // 365 < 12:
                            fee = 0.0
                elif p['guest_name']:
                    fee = evt['fee_guest']
                    if p.get('guest_birth_date'):
                        gdb = pd(p['guest_birth_date'])
                        if gdb and edate_pd and (edate_pd - gdb).days // 365 < 12:
                            fee = 0.0

            if fee > 0 and p['status'] in ('place', 'cancelled_late'):
                if p['member_id']:
                    inc_mem[eid] += fee
                else:
                    inc_guest[eid] += fee
                    guest_cash_events.append({
                        'event_id': eid, 'reg_id': p['reg_id'], 'amount': fee, 'date': edate
                    })

            evt_parts.append({
                'event_id': eid, 'reg_id': p['reg_id'], 'member_id': p['member_id'],
                'guest_name': p['guest_name'], 'status': p['status'], 'fee': fee,
                'event_date': edate, 'registered_at': p['registered_at']
            })

        evt_summary.append({
            'event_id': eid, 'name': evt['name'], 'date': evt['date'],
            'capacity': evt['capacity'], 'places': evt['places'],
            'waitlist': len(evt['waitlist']),
            'inc_mem': inc_mem.get(eid, 0),
            'inc_guest': inc_guest.get(eid, 0)
        })

    return evt_parts, evt_summary, guest_cash_events


def compute_bookkeeping(members, open_items, items_by_member, allocations, exp_raw, ob_raw,
                        config, year, today, return_fee_val, credit_used_start, credit_used_end, guest_cash_events):
    journal = []
    account_balances = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
    en = 0

    def add_entry(date, debit, credit, amount, text):
        nonlocal en
        en += 1
        if amount == 0:
            return
        journal.append({
            'entry_id': en, 'date': date, 'debit': debit, 'credit': credit,
            'amount': amount, 'text': text
        })
        account_balances[debit]['debit'] += amount
        account_balances[credit]['credit'] += amount

    for row in ob_raw:
        acc = row['account']
        bal = float(row['balance'])
        if bal > 0:
            add_entry(f"{year}-01-01", acc, '9100', bal, 'Opening balance')
        elif bal < 0:
            add_entry(f"{year}-01-01", '9100', acc, abs(bal), 'Opening balance')

    for item in open_items:
        if item['kind'] == 'fee' and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3000', item['amount_original'],
                      f"Fee {item['year']} {item['member_id']}")

    for item in open_items:
        if item['kind'] in ('reminder_fee', 'return_fee') and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3100', item['amount_original'],
                      f"{'Reminder' if item['kind'] == 'reminder_fee' else 'Return'} fee {item['member_id']}")

    for item in open_items:
        if item['kind'] == 'event' and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3200', item['amount_original'],
                      f"Event {item['member_id']}")

    payment_groups = defaultdict(float)
    credit_groups = defaultdict(float)
    for a in allocations:
        if a['item_kind'] == 'credit':
            credit_groups[a['booking_id']] += a['amount']
        else:
            payment_groups[a['booking_id']] += a['amount']

    for bid, total in payment_groups.items():
        add_entry('', '1020', '1100', total, f"Payment {bid}")

    for bid, amt in credit_groups.items():
        if amt > 0:
            add_entry('', '1020', '2000', amt, f"Credit {bid}")

    for cu in credit_used_start + credit_used_end:
        add_entry(cu['date'], '2000', '1100', cu['amount'], f"Credit used {cu['member_id']}")

    for row in exp_raw:
        acc = row['account']
        amt = float(row['amount'])
        cr_acc = '1000' if row['paid_from'] == 'cash' else '1020'
        add_entry(row['date'], acc, cr_acc, amt, f"Receipt {row['receipt_id']} {row.get('text', '')}")

    for gce in guest_cash_events:
        add_entry(gce['date'], '1000', '3200', gce['amount'],
                  f"Event {gce['event_id']} guest {gce['reg_id']}")

    journal.sort(key=lambda x: (x['date'], x['entry_id']))
    for i, e in enumerate(journal, 1):
        e['entry_id'] = i

    trial_bal = dict(account_balances)

    income = sum(tb['credit'] - tb['debit'] for acc, tb in trial_bal.items()
                 if acc.startswith('3') and not acc.startswith('9'))
    expenses = sum(tb['debit'] - tb['credit'] for acc, tb in trial_bal.items()
                   if acc.startswith('4'))
    result = income - expenses
    closing = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': round2(result),
        'balances': {
            '1000': round2(account_balances.get('1000', {'debit': 0, 'credit': 0})['debit'] -
                           account_balances.get('1000', {'debit': 0, 'credit': 0})['credit']),
            '1020': round2(account_balances.get('1020', {'debit': 0, 'credit': 0})['debit'] -
                           account_balances.get('1020', {'debit': 0, 'credit': 0})['credit']),
            '1100': round2(account_balances.get('1100', {'debit': 0, 'credit': 0})['debit'] -
                           account_balances.get('1100', {'debit': 0, 'credit': 0})['credit']),
            '2000': round2(account_balances.get('2000', {'debit': 0, 'credit': 0})['debit'] -
                           account_balances.get('2000', {'debit': 0, 'credit': 0})['credit']),
            '2100': round2(account_balances.get('2100', {'debit': 0, 'credit': 0})['debit'] -
                           account_balances.get('2100', {'debit': 0, 'credit': 0})['credit'])
        }
    }

    return journal, trial_bal, closing


def compute_dd(members, mand_raw, coll_prev, items_by_member, config, year, today, collection_date, creditor):
    collections_prev_set = set(row['mandate_id'] for row in coll_prev)

    active_mands = []
    for row in mand_raw:
        if row['status'] == 'active' and pd(row['signed']) and pd(row['signed']) <= today:
            mid = row['member_id']
            m = members.get(mid, {})
            left = pd(m.get('left', ''))
            if left is None or left > collection_date:
                active_mands.append(row)

    best_mand = {}
    for m in active_mands:
        mid = m['member_id']
        if mid not in best_mand:
            best_mand[mid] = m
        else:
            existing = best_mand[mid]
            if pd(m['signed']) > pd(existing['signed']):
                best_mand[mid] = m
            elif pd(m['signed']) == pd(existing['signed']) and m['mandate_id'] > existing['mandate_id']:
                best_mand[mid] = m

    member_owed = defaultdict(float)
    for mid, items in items_by_member.items():
        for item in items:
            if item['amount_open'] > 0 and item['kind'] != 'credit':
                member_owed[mid] += item['amount_open']

    coll_rows = []
    for mid in sorted(best_mand.keys()):
        if member_owed.get(mid, 0) > 0:
            m = best_mand[mid]
            seq = 'RCUR' if m['mandate_id'] in collections_prev_set else 'FRST'
            coll_rows.append({
                'mandate_id': m['mandate_id'], 'member_id': mid,
                'sequence': seq, 'amount': member_owed[mid]
            })

    pain008 = None
    if coll_rows:
        pain008 = generate_pain008(coll_rows, config, today, collection_date, creditor, members, mand_raw)

    return coll_rows, pain008


def generate_pain008(coll_rows, config, today, collection_date, creditor, members, mand_raw):
    year = config['year']
    MsgId = f"DD-{year}-{collection_date.isoformat()}"
    CreDtTm = f"{today.isoformat()}T00:00:00"
    NbOfTxs = len(coll_rows)
    CtrlSum = sum(c['amount'] for c in coll_rows)

    frst = [c for c in coll_rows if c['sequence'] == 'FRST']
    rcur = [c for c in coll_rows if c['sequence'] == 'RCUR']

    mand_map = {}
    for row in mand_raw:
        mand_map[row['mandate_id']] = row

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    lines.append('  <CstmrDrctDbtReqMsg>')
    lines.append('    <GrpHdr>')
    lines.append(f'      <MsgId>{MsgId}</MsgId>')
    lines.append(f'      <CreDtTm>{CreDtTm}</CreDtTm>')
    lines.append(f'      <NbOfTxs>{NbOfTxs}</NbOfTxs>')
    lines.append(f'      <CtrlSum>{round2(CtrlSum):.2f}</CtrlSum>')
    lines.append('    </GrpHdr>')

    for seq, txs in [('FRST', frst), ('RCUR', rcur)]:
        if not txs:
            continue
        lines.append('    <PmtInf>')
        lines.append(f'      <PmtInfId>{MsgId}-{seq}</PmtInfId>')
        lines.append('      <PmtMtd>DD</PmtMtd>')
        lines.append('      <BtchBookg>false</BtchBookg>')
        lines.append(f'      <NbOfTxs>{len(txs)}</NbOfTxs>')
        lines.append(f'      <CtrlSum>{round2(sum(t["amount"] for t in txs)):.2f}</CtrlSum>')
        lines.append('      <PmtInfDetails>')
        lines.append(f'        <ReqdColltnDt>{collection_date.isoformat()}</ReqdColltnDt>')
        lines.append('      </PmtInfDetails>')
        lines.append('      <Cdtr>')
        lines.append(f'        <Nm>{creditor["name"]}</Nm>')
        lines.append('      </Cdtr>')
        lines.append('      <CdtrAcct>')
        lines.append('        <Id>')
        lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
        lines.append('        </Id>')
        lines.append('      </CdtrAcct>')
        lines.append('      <CdtrAgt>')
        lines.append('        <FinInstnId>')
        lines.append('          <BIC>NOTPROVIDED</BIC>')
        lines.append('        </FinInstnId>')
        lines.append('      </CdtrAgt>')
        lines.append('      <CdtrSchmeId>')
        lines.append('        <Id>')
        lines.append('          <PrvtId>')
        lines.append(f'            <Id>{creditor["creditor_id"]}</Id>')
        lines.append('          </PrvtId>')
        lines.append('        </Id>')
        lines.append('      </CdtrSchmeId>')

        for t in sorted(txs, key=lambda x: x['member_id']):
            m_id = t['member_id']
            m = members.get(m_id, {})
            name = f"{m.get('first_name', '')} {m.get('last_name', '')}".strip()
            if not name:
                name = 'Unknown'

            m_idt = t['mandate_id']
            iban = ''
            signed_date = today.isoformat()
            if m_idt in mand_map:
                iban = mand_map[m_idt].get('iban', '')
                signed_date = mand_map[m_idt].get('signed', today.isoformat())

            lines.append('      <DrctDbtTxInf>')
            lines.append(f'        <InstdAmt Ccy="CHF">{t["amount"]:.2f}</InstdAmt>')
            lines.append('        <DrctDbtTx>')
            lines.append('          <MndtRltdInf>')
            lines.append(f'            <MndtId>{t["mandate_id"]}</MndtId>')
            lines.append(f'            <DtOfSgntr>{signed_date}</DtOfSgntr>')
            lines.append('          </MndtRltdInf>')
            lines.append('        </DrctDbtTx>')
            lines.append(f'        <PmtInfId>{m_id}-{year}</PmtInfId>')
            lines.append(f'        <EndToEndId>{m_id}-{year}</EndToEndId>')
            lines.append(f'        <ReqdExctnDt>{collection_date.isoformat()}</ReqdExctnDt>')
            lines.append('        <Dbtr>')
            lines.append(f'          <Nm>{name}</Nm>')
            lines.append('        </Dbtr>')
            lines.append('        <DbtrAcct>')
            lines.append('          <Id>')
            lines.append(f'            <IBAN>{iban}</IBAN>')
            lines.append('          </Id>')
            lines.append('        </DbtrAcct>')
            lines.append('        <DbtrAgt>')
            lines.append('          <FinInstnId>')
            lines.append('            <BIC>NOTPROVIDED</BIC>')
            lines.append('          </FinInstnId>')
            lines.append('        </DbtrAgt>')
            lines.append('      </DrctDbtTxInf>')

        lines.append('    </PmtInf>')

    lines.append('  </CstmrDrctDbtReqMsg>')
    lines.append('</Document>')
    return '\n'.join(lines) + '\n'


def compute_report(members, fees_rows, open_items, items_by_member, allocations, exp_raw,
                   config, year, today, journal):
    members_on_today = [m for m in members.values()
                        if not m.get('left') or pd(m.get('left', '')) is None or pd(m.get('left', '')) > today]
    members_total = len(members_on_today)

    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for m in members_on_today:
        fc = get_fee_class_for_date(m, today, defaultdict(list))
        if fc in members_by_class:
            members_by_class[fc] += 1

    joined_in_year = sum(1 for m in members.values()
                         if m['joined'] and pd(m['joined']) and pd(m['joined']).year == year)
    left_in_year = sum(1 for m in members.values()
                       if m['left'] and pd(m['left']) and pd(m['left']).year == year)

    fees_billed = sum(r['fee'] for r in fees_rows)
    fees_collected = sum(a['amount'] for a in allocations
                         if a['item_kind'] == 'fee' and a['item_year'] == year)

    open_total = sum(i['amount_open'] for items in items_by_member.values()
                     for i in items if i['amount_open'] > 0 and i['kind'] != 'credit')
    open_prev = sum(i['amount_open'] for items in items_by_member.values()
                    for i in items if i['amount_open'] > 0 and i['year'] < year and i['kind'] != 'credit')

    event_income = sum(j['amount'] for j in journal if j['credit'] == '3200' and j['debit'] == '1100')
    for j in journal:
        if 'Event' in j['text'] and j['credit'] == '3200' and j['debit'] == '1000':
            event_income += j['amount']

    unassigned = sum(j['amount'] for j in journal if j['credit'] == '2100')

    return {
        'year': year,
        'members_total': members_total,
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_prev),
        'event_income': round2(event_income),
        'unassigned_receipts': round2(unassigned)
    }


def compute_privacy(priv_raw, members, audit_lines, fees_rows, allocations, open_items,
                    items_by_member, reminders, evt_parts, config, year, today):
    priv_log = []
    priv_data = {}
    deleted_members = set()

    sorted_priv = sorted(priv_raw, key=lambda x: (pd(x['date']) or datetime.min.date(), x['request_id']))

    for row in sorted_priv:
        rid = row['request_id']
        rdate = pd(row['date'])
        mid = row['member_id']
        rtype = row['type']

        if mid in deleted_members:
            priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                             'type': rtype, 'result': 'deleted'})
            continue

        if mid not in members:
            priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                             'type': rtype, 'result': 'unknown_member'})
            continue

        if rtype == 'access':
            m = members[mid]
            member_changes = [l for l in audit_lines if l['member_id'] == mid]
            member_fees = [f for f in fees_rows if f['member_id'] == mid]
            member_allocs = [a for a in allocations if a['member_id'] == mid]
            member_oi = [i for i in items_by_member.get(mid, []) if i['amount_open'] > 0]
            member_rem = [r for r in reminders if r['member_id'] == mid]
            member_evt = [e for e in evt_parts if e['member_id'] == mid]

            priv_data[mid] = {
                'member': {k: str(v) for k, v in m.items()},
                'changes': [{'date': l['date'], 'change_id': l['change_id'], 'member_id': l['member_id'],
                             'field': l['field'], 'old_value': l['old_value'], 'new_value': l['new_value']}
                            for l in member_changes],
                'fees': [{k: str(v) for k, v in f.items()} for f in member_fees],
                'allocations': [{k: str(v) for k, v in a.items()} for a in member_allocs],
                'open_items': [{k: str(v) for k, v in i.items()} for i in member_oi],
                'reminders': [{k: str(v) for k, v in r.items()} for r in member_rem],
                'events': [{k: str(v) for k, v in e.items()} for e in member_evt]
            }
            priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                             'type': rtype, 'result': 'done'})

        elif rtype == 'delete':
            m = members[mid]
            left = pd(m.get('left', ''))
            # Check if member is left as of the request date
            if left is None or left > rdate:
                priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                                 'type': rtype, 'result': 'refused_member_active'})
                continue

            has_open = any(i['amount_open'] > 0 for i in items_by_member.get(mid, []) if i['kind'] != 'credit')
            has_credit = any(i['kind'] == 'credit' and i['amount_open'] > 0 for i in items_by_member.get(mid, []))
            if has_open or has_credit:
                priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                                 'type': rtype, 'result': 'refused_open_items'})
                continue

            deleted_members.add(mid)
            priv_log.append({'request_id': rid, 'date': row['date'], 'member_id': mid,
                             'type': rtype, 'result': 'done'})

    return priv_log, priv_data, deleted_members


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
