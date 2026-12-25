#!/usr/bin/env python3
"""Club Administration System v6 - Full version with CR1 and CR2"""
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

def compute_fee_class_for_day(m, day, fc, status_history=None):
    st = m.get("_initial_status", "")
    if status_history:
        for sh in status_history:
            if sh["member_id"] == m["member_id"] and sh["field"] == "status":
                sc_date = parse_date(sh["date"])
                if sc_date is not None and sc_date <= day:
                    st = sh["new_value"]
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

def build_status_history(members, member_changes, today):
    status_history = []
    for ch in member_changes:
        fld = ch.get('field', '')
        if fld != 'status':
            continue
        cd = parse_date(ch.get('date', ''))
        mid = ch.get('member_id', '')
        if cd is not None and cd <= today and mid in members:
            status_history.append({
                'member_id': mid,
                'date': ch.get('date', ''),
                'field': 'status',
                'new_value': ch.get('new_value', '').strip()
            })
    return status_history

def compute_fees(members, config, discounts, year, status_history=None):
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
            c1 = compute_fee_class_for_day(m, fh1, fc, status_history)
            f1 = fc.get(c1, 120) / 2.0
        if fh2 is not None:
            c2 = compute_fee_class_for_day(m, fh2, fc, status_history)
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

def apply_credits_r47(open_items, credits_prev, year, apply_date, used_credits=None):
    allocations = []
    credit_used = defaultdict(float)
    credit_map = {}
    for cp in credits_prev:
        mid = cp['member_id']
        amt = float(cp['amount'])
        if amt > 0:
            credit_map[mid] = credit_map.get(mid, 0) + amt
    if used_credits:
        for mid, used in used_credits.items():
            credit_map[mid] = credit_map.get(mid, 0) - used
            if credit_map[mid] <= 0:
                del credit_map[mid]
    for mid, total_credit in credit_map.items():
        items = [i for i in open_items if i['member_id'] == mid]
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        remaining_credit = total_credit
        for item in items:
            if remaining_credit <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(item['amount_open'], remaining_credit)
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining_credit = round2(remaining_credit - pay)
            credit_used[mid] = round2(credit_used[mid] + pay)
            allocations.append({
                'booking_id': '',
                'date': apply_date,
                'member_id': mid,
                'rule': 'R-47',
                'item_year': str(item['year']),
                'item_kind': item['kind'],
                'amount': pay
            })
    return allocations, dict(credit_used)

def process_bank_lines(input_dir, year, today):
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

def find_iban_match(sender_iban, members, oi_by_member):
    if not sender_iban:
        return None
    sender_iban_clean = sender_iban.replace(' ', '').upper()
    matches = []
    for mid, m in members.items():
        m_iban = m.get('iban', '').replace(' ', '').upper()
        if m_iban == sender_iban_clean and mid in oi_by_member:
            matches.append(mid)
    if len(matches) == 1:
        return matches[0]
    return None

def find_name_match(norm_ref, norm_sender, members, oi_by_member):
    """R-43 Name matching.
    The normalised reference or normalised sender contains:
    - A word that equals the normalised 'first_name last_name' of a member
      (or last_name first_name) - exact match
    - Two words that are Levenshtein distance <= 2 from the normalised
      'first_name last_name' - only on original name order
    If several member ids are found, return None (R-45 is used).
    """
    norm_ref_words = norm_ref.split() if norm_ref else []
    norm_sender_words = norm_sender.split() if norm_sender else []
    all_words = norm_ref_words + norm_sender_words
    
    matching_mids = set()
    for mid, m in members.items():
        if mid not in oi_by_member:
            continue
        norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
        norm_name_rev = normalize_text(m.get('last_name', '') + ' ' + m.get('first_name', ''))
        name_parts = norm_name.split()
        
        matched = False
        is_self_payment = False
        
        if len(name_parts) == 1:
            # Single-word name: check if that word appears in the reference/sender
            if name_parts[0] in all_words:
                matched = True
        else:
            # Multi-word name: check for exact match of name or reversed name
            if norm_name in all_words or norm_name_rev in all_words:
                matched = True
            else:
                # Levenshtein on original name order only (not reversed)
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    if levenshtein(norm_name, ' '.join(seq)) <= 2:
                        matched = True
                        break
                # Also check reversed reference sequence against original name
                # Only check reference words (not sender) to avoid false self-payment detection
                for j in range(len(norm_ref_words) - len(name_parts) + 1):
                    seq = list(reversed(norm_ref_words[j:j+len(name_parts)]))
                    seq_str = ' '.join(seq)
                    dist = levenshtein(norm_name, seq_str)
                    if dist <= 2:
                        if dist == 0 and norm_sender == norm_name:
                            is_self_payment = True
                        else:
                            matched = True
                            break
        
        if matched and not is_self_payment:
            matching_mids.add(mid)
    
    # Return exactly one match, or None if multiple
    if len(matching_mids) == 1:
        return list(matching_mids)[0]
    return None


def is_donation(norm_ref, norm_sender):
    for text in [norm_ref, norm_sender]:
        if 'spende' in text or 'donation' in text:
            return True
    return False


def process_matching(all_bl, open_items, members, config, year, today, credit_used_map, credits_prev, original_members):
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    for mid in oi_by_member:
        oi_by_member[mid].sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
    members_by_norm_last_orig = defaultdict(list)
    if original_members:
        for mid, m in original_members.items():
            ln = normalize_text(m.get('last_name', ''))
            fid = m.get('family_id', '').strip()
            if ln and fid:
                members_by_norm_last_orig[(ln, fid)].append(mid)
    members_by_norm_last = defaultdict(list)
    for mid, m in members.items():
        ln = normalize_text(m.get('last_name', ''))
        fid = m.get('family_id', '').strip()
        if ln and fid:
            members_by_norm_last[(ln, fid)].append(mid)
    allocs = []
    unmatched = []
    returned_booking_ids = set()
    new_credits = defaultdict(float)
    donations = []
    for bl in all_bl:
        if bl['amount'] < 0:
            orig_bid = extract_original_booking_id(bl['reference'])
            if orig_bid:
                returned_booking_ids.add(bl['booking_id'])
                is_donation_return = False
                for d in donations:
                    if d['booking_id'] == orig_bid:
                        is_donation_return = True
                        break
                if is_donation_return:
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': '', 'rule': 'R-48',
                        'item_year': str(year), 'item_kind': 'donation_return',
                        'amount': abs(bl['amount'])
                    })
                else:
                    for a in allocs:
                        if a.get('booking_id') == orig_bid and a.get('rule') not in ('R-47',):
                            a['amount'] = round2(a['amount'] - bl['amount'])
                            if a['amount'] <= 0:
                                allocs.remove(a)
            continue
        ref = bl.get('reference', '')
        sender = bl.get('sender', '')
        norm_ref = normalize_text(ref)
        norm_sender = normalize_text(sender)
        if is_donation(norm_ref, norm_sender):
            donations.append({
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
                if remaining > 0:
                    new_credits[mid] = round2(new_credits[mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-40',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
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
            if remaining > 0:
                # Use the last member ID in the reference for credit (per R-45)
                last_mid = member_ids_in_ref[-1] if member_ids_in_ref else None
                if last_mid:
                    new_credits[last_mid] = round2(new_credits[last_mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': last_mid, 'rule': 'R-45',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
                else:
                    unmatched.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'amount': remaining, 'sender': sender,
                        'reference': ref, 'reason': 'no_match'
                    })
            continue
        family_match = find_family_payment(norm_ref, norm_sender, members_by_norm_last_orig)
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
            if remaining > 0:
                lowest_mid = None
                for mid in sorted(mids):
                    if mid in oi_by_member:
                        lowest_mid = mid
                        break
                if lowest_mid:
                    new_credits[lowest_mid] = round2(new_credits[lowest_mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': lowest_mid, 'rule': 'R-41',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
                else:
                    unmatched.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'amount': remaining, 'sender': sender,
                        'reference': ref, 'reason': 'no_match'
                    })
            continue
        family_keywords = ['familie', 'family', 'fam']
        matching_families = {}
        for kw in family_keywords:
            for text in [norm_ref, norm_sender]:
                idx = text.find(kw)
                if idx >= 0:
                    rest = text[idx + len(kw):].strip()
                    words = rest.split()
                    if words:
                        last_name = words[0]
                        for (ln2, fid), mids in members_by_norm_last_orig.items():
                            if ln2 == last_name:
                                matching_families[fid] = mids
        if matching_families:
            sender_iban = bl.get('sender_iban', '')
            iban_match = find_iban_match(sender_iban, members, oi_by_member)
            if iban_match:
                m_iban = members.get(iban_match, {}).get('family_id', '').strip()
                if m_iban in matching_families:
                    family_id = m_iban
                    mids = matching_families[family_id]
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
                    if remaining > 0:
                        lowest_mid = None
                        for mid in sorted(mids):
                            if mid in oi_by_member:
                                lowest_mid = mid
                                break
                        if lowest_mid:
                            new_credits[lowest_mid] = round2(new_credits[lowest_mid] + remaining)
                            allocs.append({
                                'booking_id': bl['booking_id'], 'date': bl['date'],
                                'member_id': lowest_mid, 'rule': 'R-41',
                                'item_year': str(year), 'item_kind': 'credit',
                                'amount': remaining
                            })
                        else:
                            unmatched.append({
                                'booking_id': bl['booking_id'], 'date': bl['date'],
                                'amount': remaining, 'sender': sender,
                                'reference': ref, 'reason': 'no_match'
                            })
                    continue
            name_match = find_name_match('', norm_sender, members, oi_by_member)
            if name_match:
                m_fam = members.get(name_match, {}).get('family_id', '').strip()
                if m_fam in matching_families:
                    family_id = m_fam
                    mids = matching_families[family_id]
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
                    if remaining > 0:
                        lowest_mid = None
                        for mid in sorted(mids):
                            if mid in oi_by_member:
                                lowest_mid = mid
                                break
                        if lowest_mid:
                            new_credits[lowest_mid] = round2(new_credits[lowest_mid] + remaining)
                            allocs.append({
                                'booking_id': bl['booking_id'], 'date': bl['date'],
                                'member_id': lowest_mid, 'rule': 'R-41',
                                'item_year': str(year), 'item_kind': 'credit',
                                'amount': remaining
                            })
                        else:
                            unmatched.append({
                                'booking_id': bl['booking_id'], 'date': bl['date'],
                                'amount': remaining, 'sender': sender,
                                'reference': ref, 'reason': 'no_match'
                            })
                    continue
            pass
        sender_iban = bl.get('sender_iban', '')
        iban_match = find_iban_match(sender_iban, members, oi_by_member)
        if iban_match:
            mid = iban_match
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
            if remaining > 0:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'], 'date': bl['date'],
                    'member_id': mid, 'rule': 'R-42',
                    'item_year': str(year), 'item_kind': 'credit',
                    'amount': remaining
                })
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
            if remaining > 0:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'], 'date': bl['date'],
                    'member_id': mid, 'rule': 'R-43',
                    'item_year': str(year), 'item_kind': 'credit',
                    'amount': remaining
                })
            continue
        unmatched.append({
            'booking_id': bl['booking_id'], 'date': bl['date'],
            'amount': bl['amount'], 'sender': sender,
            'reference': ref, 'reason': 'no_match'
        })
    return allocs, unmatched, returned_booking_ids, dict(new_credits), donations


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
        m = members[mid]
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

def process_events(events, registrations, members, year, today):
    event_map = {e['event_id']: e for e in events}
    reg_by_event = defaultdict(list)
    for reg in registrations:
        reg_by_event[reg['event_id']].append(reg)
    event_participants = []
    events_summary = []
    event_items = []
    for eid in sorted(event_map.keys()):
        ev = event_map[eid]
        regs = reg_by_event.get(eid, [])
        processed = []
        for reg in regs:
            cancelled_at = reg.get('cancelled_at', '')
            if cancelled_at:
                processed.append((reg, True, cancelled_at))
            else:
                processed.append((reg, False, reg.get('registered_at', '')))
        processed.sort(key=lambda x: (x[2], 0 if not x[1] else 1, x[0].get('reg_id', '')))
        capacity = int(ev.get('capacity', 0))
        fee_member = float(ev.get('fee_member', 0))
        fee_guest = float(ev.get('fee_guest', 0))
        deadline = parse_date(ev.get('deadline', ''))
        event_date = parse_date(ev['date'])
        place_members = set()
        waitlist = []
        reg_status = {}
        for reg, is_cancel, cancel_reg in processed:
            rid = reg['reg_id']
            if is_cancel:
                if rid in place_members:
                    place_members.discard(rid)
                    if deadline and event_date and event_date > deadline:
                        reg_status[rid] = 'cancelled_late'
                    else:
                        reg_status[rid] = 'cancelled'
                elif rid in [w[0] for w in waitlist]:
                    waitlist = [(w[0], w[1]) for w in waitlist if w[0] != rid]
                    reg_status[rid] = 'cancelled'
                else:
                    reg_status[rid] = 'cancelled'
            else:
                if len(place_members) < capacity:
                    place_members.add(rid)
                    reg_status[rid] = 'place'
                else:
                    waitlist.append((rid, reg.get('guest_name', '')))
                    reg_status[rid] = 'waitlist'
        income_members = 0.0
        income_guests = 0.0
        for rid, status in reg_status.items():
            reg = next((r for r in regs if r['reg_id'] == rid), None)
            if not reg:
                continue
            mid = reg.get('member_id', '').strip()
            guest_name = reg.get('guest_name', '')
            guest_birth = reg.get('guest_birth_date', '')
            price = 0.0
            if status in ('place', 'cancelled_late'):
                if mid:
                    m = members.get(mid, {})
                    st = m.get('status', '')
                    bd = parse_date(m.get('birth_date', ''))
                    if st == 'honorary':
                        price = fee_member
                    elif bd and event_date:
                        by = date(event_date.year, bd.month, bd.day)
                        age = event_date.year - bd.year if event_date >= by else event_date.year - bd.year - 1
                        price = 0 if age < 12 else fee_member
                    else:
                        price = fee_member
                elif guest_name:
                    if guest_birth:
                        gbd = parse_date(guest_birth)
                        if gbd and event_date:
                            by = date(event_date.year, gbd.month, gbd.day)
                            age = event_date.year - gbd.year if event_date >= by else event_date.year - gbd.year - 1
                            price = 0 if age < 12 else fee_guest
                        else:
                            price = fee_guest
                    else:
                        price = fee_guest
                if price > 0:
                    if mid:
                        income_members += price
                        event_items.append({
                            'member_id': mid, 'year': year, 'kind': 'event',
                            'date': event_date, 'amount': price,
                            'amount_open': price, 'event_id': eid
                        })
                    else:
                        income_guests += price
                        if guest_name:
                            event_items.append({
                                'member_id': '', 'year': year, 'kind': 'event',
                                'date': event_date, 'amount': price,
                                'amount_open': price, 'event_id': eid,
                                'guest_name': guest_name, 'reg_id': rid
                            })
            event_participants.append({
                'event_id': eid, 'reg_id': rid, 'member_id': mid,
                'guest_name': guest_name, 'status': status,
                'fee': round2(price)
            })
        # Sort by event_id, then registered_at, then reg_id
        # registered_at is a timestamp string like '2026-06-22T14:10:46'
        reg_registered_at = {}
        for r in regs:
            reg_registered_at[r['reg_id']] = r.get('registered_at', '')
        # Sort only the current event's participants
        # Find the index where this event's participants start
        start_idx = len(event_participants) - len(reg_registered_at)
        event_participants[start_idx:] = sorted(
            event_participants[start_idx:],
            key=lambda x: (reg_registered_at.get(x['reg_id'], ''), x['reg_id'])
        )
        events_summary.append({
            'event_id': eid, 'name': ev.get('name', ''),
            'date': ev.get('date', ''), 'capacity': capacity,
            'places_taken': len(place_members), 'waitlist': len(waitlist),
            'income_members': fmt(income_members),
            'income_guests': fmt(income_guests)
        })
    return event_participants, events_summary, event_items


def process_bookkeeping(config, open_items, expenses, opening_balances,
                       unmatched, allocs, credit_usage_total, returned_booking_ids, rem_items, event_items, donations):
    year = config['year']
    journal_entries = []
    entry_counter = [0]
    def add_entry(d, group_num, text, debit, credit, amount):
        entry_counter[0] += 1
        journal_entries.append((d, group_num, entry_counter[0], text, debit, credit, amount))
    for ob in opening_balances:
        acct = ob['account']
        bal = float(ob['balance'])
        if bal > 0:
            add_entry(date(year, 1, 1), 1, 'Opening balance', acct, '9100', bal)
        elif bal < 0:
            add_entry(date(year, 1, 1), 1, 'Opening balance', '9100', acct, abs(bal))
    for item in open_items:
        if item['kind'] == 'fee' and item['year'] == year:
            add_entry(item['date'], 2, 'Fee {} {}'.format(item['year'], item['member_id']), '1100', '3000', item['amount'])
    for item in rem_items:
        if item['kind'] == 'reminder_fee':
            add_entry(item['date'], 3, 'Reminder fee {}'.format(item['member_id']), '1100', '3100', item['amount'])
    for item in event_items:
        if item['kind'] == 'event':
            mid = item.get('member_id', '')
            if mid:
                # Member event: debit 1100, credit 3200
                add_entry(item['date'], 4, 'Event {} {}'.format(item.get('event_id', ''), mid),
                         '1100', '3200', item['amount'])
            else:
                # Guest event: debit 1000, credit 3200 (group 11)
                reg_id = item.get('reg_id', '')
                add_entry(item['date'], 11, 'Event {} guest {}'.format(item.get('event_id', ''), reg_id),
                         '1000', '3200', item['amount'])
    # Aggregate payments by booking_id to create one journal entry per payment
    payment_totals = {}
    payment_dates = {}
    for alloc in allocs:
        if alloc.get('booking_id') and alloc.get('item_kind') != 'credit' and alloc.get('rule') not in ('R-47',):
            bid = alloc['booking_id']
            payment_totals[bid] = payment_totals.get(bid, 0) + alloc['amount']
            payment_dates[bid] = alloc['date']
    for bid in sorted(payment_totals.keys()):
        add_entry(payment_dates[bid], 5, 'Payment {}'.format(bid), '1020', '1100', payment_totals[bid])
    for alloc in allocs:
        if alloc.get('item_kind') == 'credit':
            add_entry(alloc['date'], 6, 'Credit {}'.format(alloc['booking_id']), '1020', '2000', alloc['amount'])
    for mid, used in credit_usage_total.items():
        add_entry(date(year, 1, 1), 7, 'Credit used {}'.format(mid), '2000', '1100', used)
    for um in unmatched:
        add_entry(um['date'], 8, 'Unassigned {}'.format(um['booking_id']), '1020', '2100', um['amount'])
    for d in donations:
        add_entry(d['date'], 8, 'Donation {}'.format(d['booking_id']), '1020', '3300', d['amount'])
    for exp in expenses:
        acct = exp['account']
        amt = float(exp['amount'])
        paid_from = exp.get('paid_from', '')
        credit_acct = '1000' if paid_from == 'cash' else '1020'
        add_entry(parse_date(exp['date']), 9, 'Receipt {} {}'.format(exp['receipt_id'], exp.get('text', '')), acct, credit_acct, amt)
    journal_entries.sort(key=lambda x: (x[0], x[1], x[3]))
    journal_rows = []
    entry_id = 1
    for d, group_num, num, text, debit, credit, amount in journal_entries:
        if amount > 0:
            journal_rows.append({
                'entry_id': entry_id,
                'date': d.isoformat() if isinstance(d, date) else str(d),
                'debit': debit, 'credit': credit,
                'amount': fmt(amount), 'text': text
            })
            entry_id += 1
    acct_totals = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
    for row in journal_rows:
        acct_totals[row['debit']]['debit'] += float(row['amount'])
        acct_totals[row['credit']]['credit'] += float(row['amount'])
    trial_balance = []
    for acct in sorted(acct_totals.keys()):
        d = acct_totals[acct]['debit']
        c = acct_totals[acct]['credit']
        trial_balance.append({
            'account': acct, 'debit': fmt(d),
            'credit': fmt(c), 'balance': fmt(d - c)
        })
    income = sum(acct_totals[acct]['credit'] - acct_totals[acct]['debit'] for acct in acct_totals if acct.startswith('3'))
    expenses_total = sum(acct_totals[acct]['debit'] - acct_totals[acct]['credit'] for acct in acct_totals if acct.startswith('4'))
    balances = {}
    for acct in ['1000', '1020', '1100', '2000', '2100']:
        if acct in acct_totals:
            balances[acct] = round2(acct_totals[acct]['debit'] - acct_totals[acct]['credit'])
        else:
            balances[acct] = 0.0
    closing = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses_total),
        'result': round2(income - expenses_total),
        'balances': balances
    }
    return journal_rows, trial_balance, closing, acct_totals

def generate_report(members, fees, open_items, acct_totals, config, year, today, donations, status_history=None):
    active_members = []
    for mid, m in members.items():
        jo = parse_date(m.get('joined', ''))
        le = parse_date(m.get('left', ''))
        if jo and jo <= today and (le is None or le >= today):
            active_members.append(m)
    members_total = len(active_members)
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for m in active_members:
        fc = compute_fee_class_for_day(m, today, config['fees'], status_history)
        members_by_class[fc] = members_by_class.get(fc, 0) + 1
    joined_in_year = sum(1 for m in members.values()
                        if parse_date(m.get('joined', '')) and parse_date(m['joined']).year == year)
    left_in_year = sum(1 for m in members.values()
                      if parse_date(m.get('left', '')) and parse_date(m['left']).year == year)
    fees_billed = sum(f['fee'] for f in fees)
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    open_total = sum(i['amount_open'] for items in oi_by_member.values() for i in items if i['amount_open'] > 0)
    open_previous = sum(i['amount_open'] for items in oi_by_member.values()
                       for i in items if i['amount_open'] > 0 and i['year'] < year)
    event_income = round2(acct_totals['3200']['credit'] - acct_totals['3200']['debit']) if '3200' in acct_totals else 0.0
    unassigned = round2(acct_totals['2100']['credit'] - acct_totals['2100']['debit']) if '2100' in acct_totals else 0.0
    donations_total = round2(acct_totals['3300']['credit'] - acct_totals['3300']['debit']) if '3300' in acct_totals else 0.0
    fees_collected = 0.0
    for item in open_items:
        if item['kind'] == 'fee' and item['year'] == year:
            fees_collected += item['amount'] - item['amount_open']
    return {
        'year': year, 'members_total': members_total,
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous),
        'event_income': event_income,
        'unassigned_receipts': unassigned,
        'donations': donations_total
    }

def process_privacy(privacy_requests, members, audit_lines, open_items, deleted_members_set):
    pr_sorted = sorted(privacy_requests, key=lambda r: (r.get('date', ''), r.get('request_id', '')))
    privacy_log = []
    privacy_files = []
    for req in pr_sorted:
        rid = req.get('request_id', '')
        rdate = parse_date(req.get('date', ''))
        mid = req.get('member_id', '')
        rtype = req.get('type', '')
        if mid not in members:
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                               'member_id': mid, 'type': rtype, 'result': 'unknown_member'})
            continue
        if mid in deleted_members_set:
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                               'member_id': mid, 'type': rtype, 'result': 'deleted'})
            continue
        if rtype == 'delete':
            m = members[mid]
            le = parse_date(m.get('left', ''))
            if le is None or le > rdate:
                privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                                   'member_id': mid, 'type': 'delete', 'result': 'refused_member_active'})
                continue
            items = [i for i in open_items if i['member_id'] == mid and i['amount_open'] > 0]
            if items:
                privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                                   'member_id': mid, 'type': 'delete', 'result': 'refused_open_items'})
                continue
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                               'member_id': mid, 'type': 'delete', 'result': 'done'})
            deleted_members_set.add(mid)
            privacy_files.append(('deleted', mid, rid))
        elif rtype == 'access':
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''),
                               'member_id': mid, 'type': 'access', 'result': 'done'})
            privacy_files.append(('access', mid))
    return privacy_log, privacy_files

def generate_letters(members, open_items, reminders, config, year, today):
    letters = []
    creditor = config['creditor']['name']
    for rem in reminders:
        mid = rem['member_id']
        m = members.get(mid, {})
        first_name = m.get('first_name', '')
        last_name = m.get('last_name', '')
        street = m.get('street', '')
        zip_code = m.get('zip', '')
        city = m.get('city', '')
        level = rem['level']
        open_amount = rem['open_amount']
        fee = rem['fee']
        items = [i for i in open_items if i['member_id'] == mid and i['amount_open'] > 0 and i['kind'] != 'reminder_fee']
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        lines = [
            '{} {}'.format(first_name, last_name),
            street,
            '{} {}'.format(zip_code, city),
            '',
            'Reminder {} for the membership fee {}'.format(level, year),
            '',
            'Dear {} {},'.format(first_name, last_name),
            '',
            'according to our records the following amounts are still open:'
        ]
        for item in items:
            lines.append('  {} {} {}'.format(item['year'], item['kind'], fmt(item['amount_open'])))
        if fee > 0:
            lines.append('  {} reminder_fee {}'.format(year, fmt(fee)))
        lines.append('')
        lines.append('Total: {}'.format(fmt(open_amount + fee)))
        lines.append('')
        if level == 1:
            lines.append('Please pay within 30 days.')
        elif level == 2:
            lines.append('Please pay within 14 days.')
        elif level == 3:
            lines.append('This is our final notice. Please pay within 10 days.')
        lines.append('')
        lines.append('{}, treasurer'.format(creditor))
        letter_text = '\n'.join(lines) + '\n'
        letters.append((mid, letter_text))
    return letters


def batch_run(input_dir, output_dir):
    config = load_config(input_dir)
    year = config['year']
    today = parse_date(config['today'])
    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    member_changes = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    open_items_prev = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    credits_prev = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    discounts = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    expenses = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    opening_balances = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    reminders_prev = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    reminder_blocks = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    mandates = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    collections_prev = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
    events = read_csv_file(os.path.join(input_dir, 'events.csv'))
    registrations = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    privacy_requests = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))
    members, rejected_changes, audit_lines = apply_member_changes(members_raw, member_changes, today)
    original_members = {m['member_id']: dict(m) for m in members_raw}
    status_history = build_status_history(members, member_changes, today)
    fees, duplicates = compute_fees(members, config, discounts, year, status_history)
    open_items = create_open_items(open_items_prev, fees, year)
    event_participants, events_summary, event_items = process_events(
        events, registrations, members, year, today)
    for ei in event_items:
        if ei.get('member_id'):  # Only add member event items to open_items
            open_items.append(ei)
    r47_allocs_1, credit_used_map = apply_credits_r47(open_items, credits_prev, year, date(year, 1, 1))
    all_bl = process_bank_lines(input_dir, year, today)
    allocs_bank, unmatched, returned_booking_ids, new_credits, donations = process_matching(
        all_bl, open_items, members, config, year, today, credit_used_map, credits_prev, original_members)
    r47_allocs_2, _ = apply_credits_r47(open_items, credits_prev, year, today, credit_used_map)
    reminders, rem_items = process_reminders(
        members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today)
    for item in rem_items:
        open_items.append(item)
    collections, dd_txs = process_direct_debit(
        members, mandates, collections_prev, open_items, config, year, today, returned_booking_ids)
    letters = generate_letters(members, open_items, reminders, config, year, today)
    credit_usage_total = {}
    for cp in credits_prev:
        mid = cp['member_id']
        amt = float(cp['amount'])
        if amt <= 0:
            continue
        used = 0.0
        for a in r47_allocs_1:
            if a['member_id'] == mid:
                used += a['amount']
        for a in r47_allocs_2:
            if a['member_id'] == mid:
                used += a['amount']
        credit_usage_total[mid] = used
    journal, trial_balance, closing, acct_totals = process_bookkeeping(
        config, open_items, expenses, opening_balances,
        unmatched, allocs_bank, credit_usage_total, returned_booking_ids, rem_items, event_items, donations)
    report = generate_report(members, fees, open_items, acct_totals, config, year, today, donations, status_history)
    deleted_members_set = set()
    privacy_log, privacy_files = process_privacy(
        privacy_requests, members, audit_lines, open_items, deleted_members_set)
    for pf in privacy_files:
        if pf[0] == 'deleted':
            mid = pf[1]
            rid = pf[2]
            req_date = ''
            for req in privacy_requests:
                if req.get('request_id') == rid:
                    req_date = req.get('date', '')
                    break
            audit_lines.append({
                'date': req_date,
                'change_id': rid,
                'member_id': mid,
                'field': '*',
                'old_value': '',
                'new_value': 'deleted'
            })
    all_allocs = r47_allocs_1 + r47_allocs_2 + allocs_bank
    credits_csv = {}
    for cp in credits_prev:
        mid = cp['member_id']
        amt = float(cp['amount'])
        used = credit_usage_total.get(mid, 0)
        remaining = round2(amt - used)
        if remaining > 0:
            credits_csv[mid] = round2(credits_csv.get(mid, 0) + remaining)
    for mid, amt in new_credits.items():
        credits_csv[mid] = round2(credits_csv.get(mid, 0) + amt)
    deleted_members = set(deleted_members_set)
    write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees,
                     open_items, unmatched, all_allocs, credits_csv, returned_booking_ids,
                     reminders, rem_items, letters, journal, trial_balance, closing,
                     collections, dd_txs, event_participants, events_summary, report,
                     privacy_log, privacy_files, deleted_members, config, year, today, donations)


def write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees,
                     open_items, unmatched, allocs, credits_csv, returned_booking_ids,
                     reminders, rem_items, letters, journal, trial_balance, closing,
                     collections, dd_txs, event_participants, events_summary, report,
                     privacy_log, privacy_files, deleted_members, config, year, today, donations):
    mo = []
    for mid in sorted(members.keys()):
        m = dict(members[mid])
        if mid in deleted_members:
            m['first_name'] = 'deleted'
            m['last_name'] = ''
            m['street'] = ''
            m['zip'] = ''
            m['city'] = ''
            m['email'] = ''
            m['iban'] = ''
        mo.append({k: m.get(k, '') for k in ['member_id', 'first_name', 'last_name', 'birth_date',
                'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']})
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), mo,
                  ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                   'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'),
                  [{'member_id_a': d['member_id_a'], 'member_id_b': d['member_id_b'],
                    'reason': d['reason']} for d in duplicates],
                  ['member_id_a', 'member_id_b', 'reason'])
    rc = [r for r in rejected_changes if r['reason'] in ('unknown_member', 'unknown_field')]
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'),
                  [{'change_id': r['change_id'], 'member_id': r['member_id'],
                    'field': r['field'], 'reason': r['reason']} for r in rc],
                  ['change_id', 'member_id', 'field', 'reason'])
    audit_rows = list(audit_lines)
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_rows,
                  ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    fo = [{'member_id': f['member_id'], 'year': f['year'],
           'class_h1': f['class_h1'], 'class_h2': f['class_h2'],
           'fee_h1': fmt(f['fee_h1']), 'fee_h2': fmt(f['fee_h2']),
           'discount': fmt(f['discount']), 'family_reduction': fmt(f['family_reduction']),
           'fee': fmt(f['fee'])} for f in fees if f['fee_h1'] > 0 or f['fee_h2'] > 0 or f.get('status') == 'honorary']
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fo,
                  ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                   'discount', 'family_reduction', 'fee'])
    # Merge allocations with same booking_id, member_id, rule, item_year, item_kind
    merged_allocs = {}
    for a in allocs:
        key = (a.get('booking_id', ''), a.get('member_id', ''), a.get('rule', ''),
               a.get('item_year', ''), a.get('item_kind', ''), a.get('date', ''))
        if key in merged_allocs:
            merged_allocs[key]['amount'] = round2(merged_allocs[key]['amount'] + a['amount'])
        else:
            merged_allocs[key] = dict(a)
    allocs = list(merged_allocs.values())
    
    ao = []
    for a in allocs:
        ao.append({
            'booking_id': a.get('booking_id', ''),
            'date': a['date'].isoformat() if a.get('date') and isinstance(a['date'], date) else str(a.get('date', '')),
            'member_id': a['member_id'],
            'rule': a.get('rule', ''),
            'item_year': a.get('item_year', ''),
            'item_kind': a.get('item_kind', ''),
            'amount': fmt(a['amount'])
        })
    def alloc_sort_key(x):
        return (x['date'], x['booking_id'], x['member_id'], x['item_year'],
                item_kind_order(x['item_kind']), x['rule'])
    ao.sort(key=alloc_sort_key)
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), ao,
                  ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    uo = [{'booking_id': u['booking_id'], 'date': u['date'].isoformat() if isinstance(u.get('date'), date) else str(u.get('date', '')),
           'amount': fmt(u['amount']), 'sender': u.get('sender', ''),
           'reference': u.get('reference', ''), 'reason': u.get('reason', 'no_match')}
          for u in unmatched]
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), uo,
                  ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
    co = [{'member_id': mid, 'amount': fmt(amt)} for mid, amt in sorted(credits_csv.items()) if amt > 0]
    write_csv_file(os.path.join(output_dir, 'credits.csv'), co,
                  ['member_id', 'amount'])
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    owed = [{'member_id': mid,
             'amount': fmt(sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0))}
            for mid in sorted(oi_by_member.keys())
            if sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0) > 0]
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed, ['member_id', 'amount'])
    io = []
    for item in open_items:
        if item['amount_open'] > 0:
            io.append({'member_id': item['member_id'], 'year': item['year'],
                      'kind': item['kind'],
                      'date': item['date'].isoformat() if isinstance(item['date'], date) else str(item['date']),
                      'amount_original': fmt(item['amount']),
                      'amount_open': fmt(item['amount_open'])})
    io.sort(key=lambda x: (x['member_id'], x['year'], item_kind_order(x['kind']), x['date']))
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), io,
                  ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])
    rem_out = []
    for r in reminders:
        rem_out.append({
            'member_id': r['member_id'],
            'year': r['year'],
            'level': r['level'],
            'open_amount': fmt(r['open_amount']),
            'fee': fmt(r['fee'])
        })
    write_csv_file(os.path.join(output_dir, 'reminders.csv'), rem_out,
                  ['member_id', 'year', 'level', 'open_amount', 'fee'])
    ld = os.path.join(output_dir, 'letters')
    os.makedirs(ld, exist_ok=True)
    for mid, lt in letters:
        write_text_file(os.path.join(ld, mid + '.txt'), lt)
    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal,
                  ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                  ['account', 'debit', 'credit', 'balance'])
    write_json_file(os.path.join(output_dir, 'closing.json'), closing)
    if dd_txs:
        write_pain008(os.path.join(output_dir, 'pain008.xml'), dd_txs, config)
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections,
                  ['mandate_id', 'member_id', 'sequence', 'amount'])
    ep_out = []
    for ep in event_participants:
        ep_out.append({
            'event_id': ep['event_id'],
            'reg_id': ep['reg_id'],
            'member_id': ep['member_id'],
            'guest_name': ep['guest_name'],
            'status': ep['status'],
            'fee': fmt(ep['fee'])
        })
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), ep_out,
                  ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                  ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                   'income_members', 'income_guests'])
    write_json_file(os.path.join(output_dir, 'report.json'), report)
    pd2 = os.path.join(output_dir, 'privacy')
    os.makedirs(pd2, exist_ok=True)
    for pf in privacy_files:
        if pf[0] == 'access':
            mid = pf[1]
            write_privacy_access(os.path.join(pd2, mid + '.json'), members.get(mid, {}),
                                audit_lines, fees, allocs, open_items, reminders, event_participants)
    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                  ['request_id', 'date', 'member_id', 'type', 'result'])
    do = [{'booking_id': d['booking_id'], 'date': d['date'].isoformat() if isinstance(d.get('date'), date) else str(d.get('date', '')),
           'amount': fmt(d['amount']), 'sender': d.get('sender', '')}
          for d in donations]
    write_csv_file(os.path.join(output_dir, 'donations.csv'), do,
                  ['booking_id', 'date', 'amount', 'sender'])


def write_pain008(filepath, txs, config):
    year = config['year']
    today = config['today']
    cd = config['collection_date']
    cr = config['creditor']
    pns = 'urn:iso:std:iso:20022:tech:xsd:pain.008.001.08'
    root = ET.Element('Document', xmlns=pns)
    cstmr = ET.SubElement(root, 'CstmrDrctDbtInitn')
    gh = ET.SubElement(cstmr, 'GrpHdr')
    ET.SubElement(gh, 'MsgId').text = 'DD-' + str(year) + '-' + cd
    ET.SubElement(gh, 'CreDtTm').text = today + 'T00:00:00'
    frst = [t for t in txs if t['seq_type'] == 'FRST']
    rcurl = [t for t in txs if t['seq_type'] == 'RCUR']
    all_txs = frst + rcurl
    ET.SubElement(gh, 'NbOfTxs').text = str(len(all_txs))
    ET.SubElement(gh, 'CtrlSum').text = fmt(sum(t['amount'] for t in all_txs))
    initg = ET.SubElement(gh, 'InitgPty')
    ET.SubElement(initg, 'Nm').text = cr['name']
    for st, gt in [('FRST', frst), ('RCUR', rcurl)]:
        if not gt:
            continue
        pi = ET.SubElement(cstmr, 'PmtInf')
        ET.SubElement(pi, 'PmtInfId').text = 'DD-' + str(year) + '-' + st
        ET.SubElement(pi, 'PmtMtd').text = 'DD'
        ET.SubElement(pi, 'NbOfTxs').text = str(len(gt))
        ET.SubElement(pi, 'CtrlSum').text = fmt(sum(t['amount'] for t in gt))
        pmt_tp = ET.SubElement(pi, 'PmtTpInf')
        svc = ET.SubElement(pmt_tp, 'SvcLvl')
        ET.SubElement(svc, 'Cd').text = 'SEPA'
        lcl = ET.SubElement(pmt_tp, 'LclInstrm')
        ET.SubElement(lcl, 'Cd').text = 'CORE'
        ET.SubElement(pmt_tp, 'SeqTp').text = st
        ET.SubElement(pi, 'ReqdColltnDt').text = cd
        cdtr = ET.SubElement(pi, 'Cdtr')
        ET.SubElement(cdtr, 'Nm').text = cr['name']
        cdtr_acct = ET.SubElement(pi, 'CdtrAcct')
        id_el = ET.SubElement(cdtr_acct, 'Id')
        ET.SubElement(id_el, 'IBAN').text = cr['iban']
        cdtr_sch = ET.SubElement(pi, 'CdtrSchmeId')
        id_el2 = ET.SubElement(cdtr_sch, 'Id')
        prvt = ET.SubElement(id_el2, 'PrvtId')
        oth = ET.SubElement(prvt, 'Othr')
        ET.SubElement(oth, 'Id').text = cr['creditor_id']
        for tx in gt:
            te = ET.SubElement(pi, 'DrctDbtTxInf')
            pmt_id = ET.SubElement(te, 'PmtId')
            ET.SubElement(pmt_id, 'EndToEndId').text = tx['member_id'] + '-' + str(year)
            instd = ET.SubElement(te, 'InstdAmt', Ccy='CHF')
            instd.text = fmt(tx['amount'])
            mndt = ET.SubElement(te, 'DrctDbtTx')
            mndt_rltd = ET.SubElement(mndt, 'MndtRltdInf')
            ET.SubElement(mndt_rltd, 'MndtId').text = tx['mandate_id']
            ET.SubElement(mndt_rltd, 'DtOfSgntr').text = tx['signed']
            dbtr = ET.SubElement(te, 'Dbtr')
            ET.SubElement(dbtr, 'Nm').text = tx['first_name'] + ' ' + tx['last_name']
            dbtr_acct = ET.SubElement(te, 'DbtrAcct')
            acct_id = ET.SubElement(dbtr_acct, 'Id')
            ET.SubElement(acct_id, 'IBAN').text = tx['iban']
    tree = ET.ElementTree(root)
    ET.indent(tree, space='  ')
    tree.write(filepath, encoding='unicode', xml_declaration=True)

def write_privacy_access(filepath, member, audit_lines, fees, allocs, open_items,
                        reminders, event_participants):
    mc = [a for a in audit_lines if a['member_id'] == member['member_id']]
    mf = [f for f in fees if f['member_id'] == member['member_id']]
    ma = [a for a in allocs if a.get('member_id') == member['member_id']]
    mi = [i for i in open_items if i['member_id'] == member['member_id']]
    mr = [r for r in reminders if r['member_id'] == member['member_id']]
    me = [e for e in event_participants if e.get('member_id') == member['member_id']]
    
    # Clean member dict - remove internal fields
    member_clean = {k: str(v) for k, v in member.items() if k != '_initial_status'}
    
    # Clean fees - only include the columns from F-10, filtered same as fees.csv
    fees_clean = []
    for f in mf:
        if f.get('fee_h1', 0) > 0 or f.get('fee_h2', 0) > 0 or f.get('status') == 'honorary':
            fees_clean.append({
                'member_id': str(f.get('member_id', '')),
                'year': str(f.get('year', '')),
                'class_h1': str(f.get('class_h1', '')),
                'class_h2': str(f.get('class_h2', '')),
                'fee_h1': fmt(f.get('fee_h1', 0)),
                'fee_h2': fmt(f.get('fee_h2', 0)),
                'discount': fmt(f.get('discount', 0)),
                'family_reduction': fmt(f.get('family_reduction', 0)),
                'fee': fmt(f.get('fee', 0))
            })
    
    # Clean open_items - use correct field names, only include items with amount_open > 0
    open_items_clean = []
    for i in mi:
        if i.get('amount_open', 0) > 0:
            open_items_clean.append({
                'member_id': str(i.get('member_id', '')),
                'year': str(i.get('year', '')),
                'kind': str(i.get('kind', '')),
                'date': i['date'].isoformat() if isinstance(i.get('date'), date) else str(i.get('date', '')),
                'amount_original': fmt(i.get('amount', 0)),
                'amount_open': fmt(i.get('amount_open', 0))
            })
    
    # Clean reminders
    reminders_clean = []
    for r in mr:
        reminders_clean.append({
            'member_id': str(r.get('member_id', '')),
            'year': str(r.get('year', '')),
            'level': str(r.get('level', '')),
            'open_amount': fmt(r.get('open_amount', 0)),
            'fee': fmt(r.get('fee', 0))
        })
    
    # Clean events
    events_clean = []
    for e in me:
        events_clean.append({
            'event_id': str(e.get('event_id', '')),
            'reg_id': str(e.get('reg_id', '')),
            'member_id': str(e.get('member_id', '')),
            'guest_name': str(e.get('guest_name', '')),
            'status': str(e.get('status', '')),
            'fee': fmt(e.get('fee', 0))
        })
    
    priv = {
        'member': member_clean,
        'changes': [{k: str(v) for k, v in a.items()} for a in mc],
        'fees': fees_clean,
        'allocations': [{
            'booking_id': str(a.get('booking_id', '')),
            'date': a['date'].isoformat() if isinstance(a.get('date'), date) else str(a.get('date', '')),
            'member_id': str(a.get('member_id', '')),
            'rule': str(a.get('rule', '')),
            'item_year': str(a.get('item_year', '')),
            'item_kind': str(a.get('item_kind', '')),
            'amount': fmt(a.get('amount', 0))
        } for a in ma],
        'open_items': open_items_clean,
        'reminders': reminders_clean,
        'events': events_clean
    }
    write_json_file(filepath, priv)

def serve_mode(output_dir, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'ok'}).encode())
            elif self.path.startswith('/members/'):
                mid = self.path.split('/')[-1]
                mp = os.path.join(output_dir, 'members_current.csv')
                if os.path.exists(mp):
                    rows = read_csv_file(mp)
                    for r in rows:
                        if r['member_id'] == mid:
                            op = os.path.join(output_dir, 'owed.csv')
                            owed = 0.0
                            if os.path.exists(op):
                                for o in read_csv_file(op):
                                    if o['member_id'] == mid:
                                        owed = float(o['amount'])
                                        break
                            r['owed'] = owed
                            self.send_response(200)
                            self.send_header('Content-Type', 'application/json')
                            self.end_headers()
                            self.wfile.write(json.dumps(r).encode())
                            return
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'not found'}).encode())
            elif self.path == '/open_items':
                op = os.path.join(output_dir, 'open_items.csv')
                if os.path.exists(op):
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(read_csv_file(op)).encode())
                else:
                    self.send_response(404)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'not found'}).encode())
            elif self.path == '/report':
                rp = os.path.join(output_dir, 'report.json')
                if os.path.exists(rp):
                    with open(rp, 'r') as f:
                        report = json.load(f)
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(report).encode())
                else:
                    self.send_response(404)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'error': 'no report'}).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'not found'}).encode())
        def log_message(self, fmt, *args):
            pass
    HTTPServer(('127.0.0.1', port), Handler).serve_forever()

if __name__ == '__main__':
    main()
