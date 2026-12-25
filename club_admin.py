#!/usr/bin/env python3
"""Club Administration System - Full version with CR1 and CR2"""
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
from http.server import HTTPServer, BaseHTTPRequestHandler
import unicodedata

def round2(v):
    return float(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(v):
    return "{:.2f}".format(v)

def normalize_text(text):
    if not text:
        return ""
    s = text.lower()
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
    pr = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        cr = [i + 1]
        for j, c2 in enumerate(s2):
            cr.append(min(pr[j + 1] + 1, cr[j] + 1, pr[j] + (c1 != c2)))
        pr = cr
    return pr[-1]

def parse_date(s):
    if not s or s.strip() == '':
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%d').date()
    except:
        return None

def parse_datetime(s):
    if not s or s.strip() == '':
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')
    except:
        return None

def read_csv_file(fp):
    if not os.path.exists(fp):
        return []
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()
    if not content.strip():
        return []
    return [dict(r) for r in csv.DictReader(StringIO(content))]

def write_csv_file(fp, rows, fns):
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fns, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, '') for k in fns})

def write_json_file(fp, data):
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')

def write_text_file(fp, text):
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(text)

def extract_member_ids_from_text(text):
    if not text:
        return []
    matches = []
    for m in re.finditer(r'(?<![a-zA-Z0-9])[mM]([\s\-]?)([0-9]+)(?![a-zA-Z0-9])', text):
        mid = 'M' + m.group(2).zfill(4)
        matches.append(mid)
    return matches

def item_kind_order(kind):
    return {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}.get(kind, 4)

def compute_fee_class_for_day(m, day, fc, status_changes=None):
    st = m.get("_initial_status", "")
    if status_changes:
        for sc in status_changes:
            if sc["member_id"] == m["member_id"] and sc["field"] == "status":
                sc_date = parse_date(sc["date"])
                if sc_date is not None and sc_date <= day:
                    st = sc["new_value"]
    if st == "honorary":
        return "honorary"
    if st == "passive":
        return "passive"
    bd = parse_date(m.get("birth_date", ""))
    age = 999
    if bd:
        by = date(day.year, bd.month, bd.day)
        age = day.year - bd.year if day >= by else day.year - bd.year - 1
    if age < 18:
        return "youth"
    if st == "student":
        return "student"
    if st == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"

def first_active(jo, le, hs, he):
    if jo is None or jo > he:
        return None
    if le is not None and le < hs:
        return None
    f = max(jo, hs)
    return f if f <= he else None

def main():
    if len(sys.argv) < 4:
        print('Usage: python club_admin.py batch <input_dir> <output_dir> [serve <port>]', file=sys.stderr)
        sys.exit(1)
    mode = sys.argv[1]
    input_dir = sys.argv[2]
    output_dir = sys.argv[3]
    if mode == 'serve':
        port = int(sys.argv[4])
        batch_run(input_dir, output_dir)
        serve_mode(output_dir, port)
    else:
        batch_run(input_dir, output_dir)

def load_config(input_dir):
    p = os.path.join(input_dir, 'config.json')
    if not os.path.exists(p):
        print('Missing required file: config.json', file=sys.stderr)
        sys.exit(2)
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)

def apply_member_changes(members_raw, member_changes, today):
    members = {m['member_id']: dict(m) for m in members_raw}
    for mid, m in members.items():
        m["_initial_status"] = m.get("status", "")
    sc = sorted(member_changes, key=lambda c: (c.get('date', ''), c.get('change_id', '')))
    audit_lines = []
    rejected = []
    valid_fields = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left']
    for ch in sc:
        cid = ch.get('change_id', '')
        cd = parse_date(ch.get('date', ''))
        mid = ch.get('member_id', '')
        fld = ch.get('field', '')
        nv = ch.get('new_value', '').strip()
        if cd is None or cd > today:
            rejected.append({'change_id': cid, 'member_id': mid, 'field': fld, 'reason': 'future_date'})
            continue
        if mid not in members:
            rejected.append({'change_id': cid, 'member_id': mid, 'field': fld, 'reason': 'unknown_member'})
            continue
        if fld not in valid_fields or fld == 'member_id':
            rejected.append({'change_id': cid, 'member_id': mid, 'field': fld, 'reason': 'unknown_field'})
            continue
        ov = members[mid].get(fld, '')
        members[mid][fld] = nv
        audit_lines.append({'date': ch.get('date', ''), 'change_id': cid, 'member_id': mid,
                           'field': fld, 'old_value': ov, 'new_value': nv})
    return members, rejected, audit_lines

def compute_fees(members, config, discounts, year, status_changes=None):
    fc = config['fees']
    fcap = config['family_cap']
    dm = {}
    for d in discounts:
        dm[(d['member_id'], d['year'])] = int(d['percent'])
    fm = defaultdict(list)
    for mid, m in members.items():
        fid = m.get('family_id', '').strip()
        if fid:
            fm[fid].append(mid)
    fee_rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        bd = parse_date(m.get('birth_date', ''))
        jo = parse_date(m.get('joined', ''))
        le = parse_date(m.get('left', ''))
        if not jo:
            continue
        h1s, h1e = date(year, 1, 1), date(year, 6, 30)
        h2s, h2e = date(year, 7, 1), date(year, 12, 31)
        fh1 = first_active(jo, le, h1s, h1e)
        fh2 = first_active(jo, le, h2s, h2e)
        f1, f2 = 0.0, 0.0
        c1, c2 = '', ''
        if fh1 is not None:
            c1 = compute_fee_class_for_day(m, fh1, fc, status_changes)
            f1 = fc.get(c1, 120) / 2.0
        if fh2 is not None:
            c2 = compute_fee_class_for_day(m, fh2, fc, status_changes)
            f2 = fc.get(c2, 120) / 2.0
        af = f1 + f2
        dp = dm.get((mid, str(year)), 0)
        disc = round2(af * dp / 100.0) if dp > 0 else 0.0
        fee_rows.append({
            'member_id': mid, 'year': year,
            'class_h1': c1, 'class_h2': c2,
            'fee_h1': f1, 'fee_h2': f2,
            'discount': disc, 'family_reduction': 0.0,
            'fee': 0.0,
            'joined': jo, 'left': le,
            'birth_date': bd,
            'status': m.get('status', ''),
            'family_id': m.get('family_id', '').strip()
        })
    apply_fam_cap(fee_rows, fm, fcap)
    for r in fee_rows:
        r['fee'] = round2(r['fee_h1'] + r['fee_h2'] - r['discount'] - r['family_reduction'])
    dups = find_dups(members)
    return fee_rows, dups

def apply_fam_cap(fee_rows, fm, fcap):
    for fid, mids in fm.items():
        fr = [r for r in fee_rows if r['member_id'] in mids]
        if not fr:
            continue
        total = sum(r['fee_h1'] + r['fee_h2'] - r['discount'] for r in fr)
        if total <= fcap:
            continue
        fr.sort(key=lambda r: (r['birth_date'] or date(9999, 1, 1), r['member_id']), reverse=True)
        rem = round2(total - fcap)
        for r in fr:
            if rem <= 0:
                break
            if r.get('status') == 'honorary':
                continue
            max_red = r['fee_h1'] + r['fee_h2'] - r['discount']
            red = min(max_red, rem)
            r['family_reduction'] = round2(r['family_reduction'] + red)
            rem = round2(rem - red)

def find_dups(members):
    mids = sorted(members.keys())
    em = defaultdict(list)
    for mid, m in members.items():
        e = m.get('email', '').strip()
        if e:
            em[e.lower()].append(mid)
    email_dups = set()
    for e, ml in em.items():
        if len(ml) > 1:
            for i in range(len(ml)):
                for j in range(i + 1, len(ml)):
                    a, b = sorted([ml[i], ml[j]])
                    email_dups.add((a, b))
    name_birth_dups = set()
    for i in range(len(mids)):
        for j in range(i + 1, len(mids)):
            a, b = mids[i], mids[j]
            m1, m2 = members[a], members[b]
            bd1, bd2 = m1.get('birth_date', ''), m2.get('birth_date', '')
            if bd1 and bd2 and bd1 == bd2:
                n1 = normalize_text(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                n2 = normalize_text(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                if levenshtein(n1, n2) <= 2:
                    name_birth_dups.add((a, b))
    result = []
    seen = set()
    for a, b in sorted(email_dups):
        k = (a, b)
        if k not in seen:
            seen.add(k)
            result.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
    for a, b in sorted(name_birth_dups):
        k = (a, b)
        if k not in seen:
            seen.add(k)
            result.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})
    return result

def create_open_items(oi_prev, fees, year):
    items = []
    for oi in oi_prev:
        items.append({
            'member_id': oi['member_id'],
            'year': int(oi['year']),
            'kind': oi['kind'],
            'date': parse_date(oi.get('date', '')) or date(int(oi['year']), 1, 1),
            'amount': float(oi['amount']),
            'amount_open': float(oi['amount']),
            'event_id': ''
        })
    for fee in fees:
        if fee['fee'] > 0:
            jo = fee.get('joined')
            idate = max(date(year, 1, 1), jo) if jo else date(year, 1, 1)
            items.append({
                'member_id': fee['member_id'],
                'year': year,
                'kind': 'fee',
                'date': idate,
                'amount': fee['fee'],
                'amount_open': fee['fee'],
                'event_id': ''
            })
    return items

def apply_credits_to_open_items(open_items, credits_prev, year):
    credit_usage = {}
    for cp in credits_prev:
        mid = cp['member_id']
        amt = float(cp['amount'])
        if amt <= 0:
            continue
        items = [i for i in open_items if i['member_id'] == mid]
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        used = 0.0
        for item in items:
            if amt <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(item['amount_open'], amt)
            item['amount_open'] = round2(item['amount_open'] - pay)
            amt = round2(amt - pay)
            used = round2(used + pay)
        if used > 0:
            credit_usage[mid] = used
    return credit_usage

def process_bank_lines(input_dir, open_items, members, config, year, today):
    blines = []
    csv_files = sorted(f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv'))
    for fn in csv_files:
        fp = os.path.join(input_dir, fn)
        rows = read_csv_file(fp)
        for r in rows:
            blines.append({
                'booking_id': r['booking_id'],
                'date': parse_date(r['date']),
                'amount': float(r['amount']),
                'sender': r.get('sender', ''),
                'sender_iban': r.get('sender_iban', ''),
                'reference': r.get('reference', ''),
                'source': 'csv'
            })
    camt_files = sorted(f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml'))
    camt_lines = []
    for fn in camt_files:
        fp = os.path.join(input_dir, fn)
        tree = ET.parse(fp)
        root = tree.getroot()
        ns = {'camt': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08',
              'camt04': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04'}
        ntry_elts = root.findall('.//camt:Document/BkToCstmrAcctRpt/Ntry', ns)
        if not ntry_elts:
            ntry_elts = root.findall('.//camt04:Document/BkToCstmrAcctRpt/Ntry', ns)
        for ntry in ntry_elts:
            acct_svc_ref = ntry.find('.//camt:AcctSvcrRef', ns)
            if acct_svc_ref is None:
                acct_svc_ref = ntry.find('.//camt04:AcctSvcrRef', ns)
            booking_id = acct_svc_ref.text if acct_svc_ref is not None else None
            if not booking_id:
                ntry_ref = ntry.find('.//camt:NtryRef', ns)
                if ntry_ref is None:
                    ntry_ref = ntry.find('.//camt04:NtryRef', ns)
                booking_id = ntry_ref.text if ntry_ref is not None else None
            bookg_dt = ntry.find('.//camt:BookgDt/Dt', ns)
            if bookg_dt is None:
                bookg_dt = ntry.find('.//camt04:BookgDt/Dt', ns)
            bdate = parse_date(bookg_dt.text) if bookg_dt is not None else today
            amt_el = ntry.find('.//camt:Amt', ns)
            if amt_el is None:
                amt_el = ntry.find('.//camt04:Amt', ns)
            amount = float(amt_el.text) if amt_el is not None else 0.0
            cdt_dbt = ntry.find('.//camt:CdtDbtInd', ns)
            if cdt_dbt is None:
                cdt_dbt = ntry.find('.//camt04:CdtDbtInd', ns)
            if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                amount = -amount
            rvsl = ntry.find('.//camt:RvslInd', ns)
            if rvsl is None:
                rvsl = ntry.find('.//camt04:RvslInd', ns)
            is_return = rvsl is not None and rvsl.text == 'true'
            txdtls = ntry.find('.//camt:NtryDtls/TxDtls', ns)
            if txdtls is None:
                txdtls = ntry.find('.//camt04:NtryDtls/TxDtls', ns)
            sender = ''
            sender_iban = ''
            reference = ''
            if txdtls is not None:
                rlt = txdtls.find('.//camt:RltdPties', ns)
                if rlt is None:
                    rlt = txdtls.find('.//camt04:RltdPties', ns)
                if rlt is not None:
                    dbtr = rlt.find('.//camt:Dbtr', ns)
                    if dbtr is None:
                        dbtr = rlt.find('.//camt04:Dbtr', ns)
                    if dbtr is not None:
                        nm = dbtr.find('.//camt:Nm', ns)
                        if nm is None:
                            nm = dbtr.find('.//camt04:Nm', ns)
                        if nm is not None:
                            sender = nm.text or ''
                        pty = dbtr.find('.//camt:Pty', ns)
                        if pty is not None:
                            nm2 = pty.find('.//camt:Nm', ns)
                            if nm2 is not None:
                                sender = nm2.text or ''
                    dbtr_acct = rlt.find('.//camt:DbtrAcct', ns)
                    if dbtr_acct is None:
                        dbtr_acct = rlt.find('.//camt04:DbtrAcct', ns)
                    if dbtr_acct is not None:
                        id_el = dbtr_acct.find('.//camt:Id', ns)
                        if id_el is None:
                            id_el = dbtr_acct.find('.//camt04:Id', ns)
                        if id_el is not None:
                            iban_el = id_el.find('.//camt:IBAN', ns)
                            if iban_el is None:
                                iban_el = id_el.find('.//camt04:IBAN', ns)
                            if iban_el is not None:
                                sender_iban = iban_el.text or ''
                rmt = txdtls.find('.//camt:RmtInf', ns)
                if rmt is None:
                    rmt = txdtls.find('.//camt04:RmtInf', ns)
                if rmt is not None:
                    ustrd = rmt.findall('.//camt:Ustrd', ns)
                    if not ustrd:
                        ustrd = rmt.findall('.//camt04:Ustrd', ns)
                    reference = ' '.join(u.text or '' for u in ustrd)
            camt_lines.append({
                'booking_id': booking_id,
                'date': bdate,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'source': 'camt',
                'is_return': is_return
            })
    csv_by_id = {}
    for bl in blines:
        csv_by_id[bl['booking_id']] = bl
    for cl in camt_lines:
        csv_by_id[cl['booking_id']] = cl
    all_bl = sorted(csv_by_id.values(), key=lambda x: (x['date'], x['booking_id']))
    return all_bl

def extract_original_booking_id(reference):
    if not reference:
        return None
    m = re.search(r'B([0-9]+)', reference)
    if m:
        return 'B' + m.group(1)
    return None

def find_family_payment(norm_ref, norm_sender, members_by_norm_last):
    family_keywords = ['familie', 'family', 'fam']
    for kw in family_keywords:
        for text in [norm_ref, norm_sender]:
            idx = text.find(kw)
            if idx >= 0:
                rest = text[idx + len(kw):].strip()
                words = rest.split()
                if words:
                    last_name = words[0]
                    matching_families = {}
                    for (ln2, fid), mids in members_by_norm_last.items():
                        if ln2 == last_name:
                            matching_families[fid] = mids
                    if len(matching_families) == 1:
                        fid = list(matching_families.keys())[0]
                        return (fid, matching_families[fid])
    return None

def find_name_match(norm_ref, norm_sender, members, oi_by_member):
    norm_ref_words = norm_ref.split() if norm_ref else []
    norm_sender_words = norm_sender.split() if norm_sender else []
    matching_mids = set()
    for mid, m in members.items():
        if mid not in oi_by_member:
            continue
        norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
        norm_name_rev = normalize_text(m.get('last_name', '') + ' ' + m.get('first_name', ''))
        for words_list in [norm_ref_words, norm_sender_words]:
            for name_words in [norm_name.split(), norm_name_rev.split()]:
                if len(name_words) == 0:
                    continue
                if len(name_words) > len(words_list):
                    continue
                for i in range(len(words_list) - len(name_words) + 1):
                    seq = words_list[i:i+len(name_words)]
                    if levenshtein(' '.join(name_words), ' '.join(seq)) <= 2:
                        matching_mids.add(mid)
                        break
    if len(matching_mids) == 1:
        return list(matching_mids)[0]
    return None

def process_matching(all_bl, open_items, members, config, year, today):
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    for mid in oi_by_member:
        oi_by_member[mid].sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
    members_by_norm_last = defaultdict(list)
    for mid, m in members.items():
        ln = normalize_text(m.get('last_name', ''))
        fid = m.get('family_id', '').strip()
        if ln and fid:
            members_by_norm_last[(ln, fid)].append(mid)
    allocs = []
    unmatched = []
    returned_booking_ids = set()
    donations_list = []
    for bl in all_bl:
        if bl['amount'] < 0:
            orig_bid = extract_original_booking_id(bl['reference'])
            if orig_bid:
                returned_booking_ids.add(bl['booking_id'])
                for a in allocs:
                    if a.get('booking_id') == orig_bid:
                        a['amount'] = round2(a['amount'] - bl['amount'])
                        if a['amount'] <= 0:
                            allocs.remove(a)
            continue
        ref = bl.get('reference', '')
        sender = bl.get('sender', '')
        norm_ref = normalize_text(ref)
        norm_sender = normalize_text(sender)
        is_donation = False
        for text in [norm_ref, norm_sender]:
            if 'spende' in text or 'donation' in text:
                is_donation = True
                break
        if is_donation:
            donations_list.append({
                'booking_id': bl['booking_id'],
                'date': bl['date'],
                'amount': bl['amount'],
                'sender': sender
            })
            continue
        member_ids_in_ref = extract_member_ids_from_text(ref)
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            if mid in oi_by_member:
                remaining = bl['amount']
                for item in oi_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item['amount_open'] <= 0:
                        continue
                    pay = min(item['amount_open'], remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-40',
                        'item_year': str(item['year']), 'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
            continue
        if len(member_ids_in_ref) > 1:
            remaining = bl['amount']
            for mid in member_ids_in_ref:
                if mid in oi_by_member and remaining > 0:
                    for item in oi_by_member[mid]:
                        if remaining <= 0:
                            break
                        if item['amount_open'] <= 0:
                            continue
                        pay = min(item['amount_open'], remaining)
                        allocs.append({
                            'booking_id': bl['booking_id'], 'date': bl['date'],
                            'member_id': mid, 'rule': 'R-45',
                            'item_year': str(item['year']), 'item_kind': item['kind'],
                            'amount': pay
                        })
                        item['amount_open'] = round2(item['amount_open'] - pay)
                        remaining = round2(remaining - pay)
            continue
        family_match = find_family_payment(norm_ref, norm_sender, members_by_norm_last)
        if family_match:
            family_id, mids = family_match
            remaining = bl['amount']
            for mid in sorted(mids):
                if remaining <= 0:
                    break
                if mid not in oi_by_member:
                    continue
                for item in oi_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item['amount_open'] <= 0:
                        continue
                    pay = min(item['amount_open'], remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-41',
                        'item_year': str(item['year']), 'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
            continue
        sender_iban = bl.get('sender_iban', '')
        if sender_iban:
            iban_clean = sender_iban.replace(' ', '').upper()
            iban_matches = []
            for mid, m in members.items():
                if m.get('iban', '').replace(' ', '').upper() == iban_clean and mid in oi_by_member:
                    iban_matches.append(mid)
            if len(iban_matches) == 1:
                mid = iban_matches[0]
                remaining = bl['amount']
                for item in oi_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item['amount_open'] <= 0:
                        continue
                    pay = min(item['amount_open'], remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-42',
                        'item_year': str(item['year']), 'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
                continue
        name_match = find_name_match(norm_ref, norm_sender, members, oi_by_member)
        if name_match:
            mid = name_match
            remaining = bl['amount']
            for item in oi_by_member[mid]:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                allocs.append({
                    'booking_id': bl['booking_id'], 'date': bl['date'],
                    'member_id': mid, 'rule': 'R-43',
                    'item_year': str(item['year']), 'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            continue
        unmatched.append({
            'booking_id': bl['booking_id'], 'date': bl['date'],
            'amount': bl['amount'], 'sender': bl.get('sender', ''),
            'reference': bl.get('reference', ''),
            'reason': 'no_match'
        })
    return allocs, unmatched, returned_booking_ids, donations_list

def process_reminders(members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today):
    due_date = parse_date(config['due_date'])
    reminder_fees = config.get('reminder_fees', {})
    reminder_blocks_set = set()
    for rb in reminder_blocks:
        reminder_blocks_set.add(rb['member_id'])
    active_mandate_members = set()
    collection_date = parse_date(config['collection_date'])
    for mand in mandates:
        if mand.get('status') != 'active':
            continue
        signed = parse_date(mand.get('signed', ''))
        if not signed or signed > today:
            continue
        mid = mand['member_id']
        m = members.get(mid)
        if not m:
            continue
        le = parse_date(m.get('left', ''))
        if le is not None and le <= collection_date:
            continue
        active_mandate_members.add(mid)
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    reminders = []
    rem_items = []
    for mid in sorted(oi_by_member.keys()):
        if mid in reminder_blocks_set:
            continue
        if mid in active_mandate_members:
            continue
        items = oi_by_member[mid]
        year_fee_items = [i for i in items if i['year'] == year and i['kind'] == 'fee' and i['amount_open'] > 0]
        if not year_fee_items:
            continue
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open < 5.00:
            continue
        m = members.get(mid)
        if not m:
            continue
        jo = parse_date(m.get('joined', ''))
        if jo and jo > due_date:
            overdue_days = (today - (jo + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 0:
            continue
        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        elif overdue_days > 14:
            level = 1
        else:
            continue
        prev_levels = []
        for rp in reminders_prev:
            if rp['member_id'] == mid and int(rp['year']) == year:
                prev_levels.append(int(rp['level']))
        max_prev = max(prev_levels) if prev_levels else 0
        new_level = min(level, max_prev + 1)
        if new_level <= max_prev:
            continue
        fee_amount = float(reminder_fees.get(str(new_level), 0))
        reminders.append({
            'member_id': mid, 'year': year, 'level': new_level,
            'open_amount': total_open, 'fee': fee_amount
        })
        if fee_amount > 0:
            rem_items.append({
                'member_id': mid, 'year': year, 'kind': 'reminder_fee',
                'date': today, 'amount': fee_amount,
                'amount_open': fee_amount, 'event_id': ''
            })
    return reminders, rem_items

def process_direct_debit(members, mandates, collections_prev, open_items, config, year, today, returned_booking_ids):
    collection_date = parse_date(config['collection_date'])
    active_mandates = []
    for mand in mandates:
        if mand.get('status') != 'active':
            continue
        signed = parse_date(mand.get('signed', ''))
        if not signed or signed > today:
            continue
        mid = mand['member_id']
        m = members.get(mid)
        if not m:
            continue
        le = parse_date(m.get('left', ''))
        if le is not None and le <= collection_date:
            continue
        active_mandates.append((mand, signed))
    best_mandate = {}
    for mand, signed in active_mandates:
        mid = mand['member_id']
        if mid not in best_mandate or signed > best_mandate[mid][1] or \
           (signed == best_mandate[mid][1] and mand['mandate_id'] > best_mandate[mid][0]['mandate_id']):
            best_mandate[mid] = (mand, signed)
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    collections = []
    dd_txs = []
    for mid in sorted(best_mandate.keys()):
        if mid in returned_booking_ids:
            continue
        items = oi_by_member[mid]
        total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
        if total_open <= 0:
            continue
        mand, signed = best_mandate[mid]
        has_prev = any(cp['mandate_id'] == mand['mandate_id'] for cp in collections_prev)
        seq = 'RCUR' if has_prev else 'FRST'
        collections.append({
            'mandate_id': mand['mandate_id'], 'member_id': mid,
            'sequence': seq, 'amount': fmt(total_open)
        })
        m = members[mid]
        dd_txs.append({
            'mandate_id': mand['mandate_id'], 'member_id': mid,
            'seq_type': seq, 'amount': total_open,
            'first_name': m.get('first_name', ''),
            'last_name': m.get('last_name', ''),
            'iban': mand.get('iban', ''),
            'signed': mand.get('signed', today.isoformat())
        })
    return collections, dd_txs
