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
    return "{:.2f}".format(round2(v))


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
    if not s or str(s).strip() == '':
        return None
    try:
        return datetime.strptime(str(s).strip(), '%Y-%m-%d').date()
    except:
        return None


def parse_datetime(s):
    if not s or str(s).strip() == '':
        return None
    try:
        return datetime.strptime(str(s).strip(), '%Y-%m-%dT%H:%M:%S')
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


def load_config(input_dir):
    p = os.path.join(input_dir, 'config.json')
    if not os.path.exists(p):
        print('Missing required file: config.json', file=sys.stderr)
        sys.exit(2)
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_fee_class_on_day(member, day, status_changes_list):
    st = member.get('_initial_status', '')
    if status_changes_list:
        for sc in status_changes_list:
            if sc['member_id'] == member['member_id'] and sc['field'] == 'status':
                sc_date = parse_date(sc['date'])
                if sc_date is not None and sc_date <= day:
                    st = sc['new_value']

    bd = parse_date(member.get('birth_date', ''))

    if st == 'honorary':
        return 'honorary'
    if st == 'passive':
        return 'passive'

    age = 999
    if bd:
        by = date(day.year, bd.month, bd.day)
        age = day.year - bd.year if day >= by else day.year - bd.year - 1

    if age < 18:
        return 'youth'
    if st == 'student':
        return 'student'
    if st == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def first_active_day(jo, le, half_start, half_end):
    if jo > half_end:
        return None
    if le is not None and le < half_start:
        return None
    f = max(jo, half_start)
    return f if f <= half_end else None


def apply_member_changes(members_raw, member_changes, today):
    members = {m['member_id']: dict(m) for m in members_raw}
    for mid, m in members.items():
        m['_initial_status'] = m.get('status', '')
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
        if fld == 'status':
            members[mid]['_initial_status'] = ov
        members[mid][fld] = nv
        audit_lines.append({'date': ch.get('date', ''), 'change_id': cid, 'member_id': mid,
                           'field': fld, 'old_value': ov, 'new_value': nv})
    return members, rejected, audit_lines


def build_status_changes(members, member_changes, today):
    status_changes = []
    for ch in member_changes:
        fld = ch.get('field', '')
        if fld != 'status':
            continue
        cd = parse_date(ch.get('date', ''))
        mid = ch.get('member_id', '')
        if cd is not None and cd <= today and mid in members:
            status_changes.append({
                'member_id': mid,
                'date': ch.get('date', ''),
                'field': 'status',
                'new_value': ch.get('new_value', '').strip()
            })
    return status_changes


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
        fh1 = first_active_day(jo, le, h1s, h1e)
        fh2 = first_active_day(jo, le, h2s, h2e)
        f1, f2 = 0.0, 0.0
        c1, c2 = '', ''
        if fh1 is not None:
            c1 = get_fee_class_on_day(m, fh1, status_changes)
            f1 = fc.get(c1, 120) / 2.0
        if fh2 is not None:
            c2 = get_fee_class_on_day(m, fh2, status_changes)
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
    for a, b in email_dups:
        result.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
    for a, b in name_birth_dups:
        if (a, b) not in email_dups:
            result.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})
    result.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))
    return result


def create_open_items(oi_prev, fees, year):
    open_items = []
    for oi in oi_prev:
        mid = oi['member_id']
        oy = int(oi['year'])
        open_items.append({
            'member_id': mid,
            'year': oy,
            'kind': oi['kind'],
            'date': date(oy, 1, 1),
            'amount': float(oi['amount']),
            'amount_open': float(oi['amount']),
            'event_id': ''
        })
    for f in fees:
        if f['fee'] > 0:
            jo = f['joined']
            item_date = jo if jo and jo > date(year, 1, 1) else date(year, 1, 1)
            open_items.append({
                'member_id': f['member_id'],
                'year': year,
                'kind': 'fee',
                'date': item_date,
                'amount': f['fee'],
                'amount_open': f['fee'],
                'event_id': ''
            })
    return open_items


def apply_credits_r47(open_items, credits_input, year, apply_date):
    allocs = []
    credit_used = {}
    if isinstance(credits_input, dict):
        credits_map = credits_input
    else:
        credits_map = {}
        for c in credits_input:
            credits_map[c['member_id']] = float(c['amount'])
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    for mid, credit_amt in sorted(credits_map.items()):
        if credit_amt <= 0:
            continue
        remaining_credit = credit_amt
        items = oi_by_member.get(mid, [])
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        for item in items:
            if remaining_credit <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(item['amount_open'], remaining_credit)
            allocs.append({
                'booking_id': '',
                'date': apply_date.isoformat() if hasattr(apply_date, 'isoformat') else apply_date,
                'member_id': mid,
                'rule': 'R-47',
                'item_year': str(item['year']),
                'item_kind': item['kind'],
                'amount': pay
            })
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining_credit = round2(remaining_credit - pay)
        if mid not in credit_used:
            credit_used[mid] = 0.0
        credit_used[mid] = round2(credit_used[mid] + (credit_amt - remaining_credit))
    return allocs, credit_used


def process_bank_lines(input_dir, year, today):
    bank_lines = []
    camt_lines = {}
    csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    for cf in csv_files:
        fp = os.path.join(input_dir, cf)
        rows = read_csv_file(fp)
        for r in rows:
            bid = r['booking_id']
            if bid not in camt_lines:
                bank_lines.append({
                    'booking_id': bid,
                    'date': parse_date(r['date']),
                    'amount': float(r['amount']),
                    'sender': r.get('sender', ''),
                    'sender_iban': r.get('sender_iban', ''),
                    'reference': r.get('reference', ''),
                    'is_return': False,
                    'rvt_ind': False
                })
    camt_files = sorted([f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml')])
    for cf in camt_files:
        fp = os.path.join(input_dir, cf)
        try:
            tree = ET.parse(fp)
            root = tree.getroot()
            ns = {'camt': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08',
                  'camt04': 'urn:iso:std:iso:20022:tech:xsd:camt.053.004.02'}
            for tag in ['camt:Document', 'camt04:Document']:
                doc = root.find(tag, ns)
                if doc is not None:
                    break
            if doc is None:
                doc = root
            for ntry in doc.iter('{' + ns['camt'] + '}Ntry'):
                bid = ntry.find('.//' + '{' + ns['camt'] + '}AcctSvcrRef')
                if bid is None:
                    bid = ntry.find('.//' + '{' + ns['camt'] + '}NtryRef')
                bid_text = bid.text if bid is not None else ''
                bookg_dt = ntry.find('.//' + '{' + ns['camt'] + '}BookgDt/' + '{' + ns['camt'] + '}Dt')
                book_date = parse_date(bookg_dt.text) if bookg_dt is not None and bookg_dt.text else today
                amt_el = ntry.find('.//' + '{' + ns['camt'] + '}Amt')
                amt_text = amt_el.text if amt_el is not None else '0'
                cdt_dbt = ntry.find('.//' + '{' + ns['camt'] + '}CdtDbtInd')
                is_debit = cdt_dbt is not None and cdt_dbt.text == 'DBIT'
                amount = -float(amt_text) if is_debit else float(amt_text)
                rvtl = ntry.find('.//' + '{' + ns['camt'] + '}RvslInd')
                is_return = rvtl is not None and rvtl.text.lower() == 'true'
                txdtls = ntry.find('.//' + '{' + ns['camt'] + '}NtryDtls/' + '{' + ns['camt'] + '}TxDtls')
                sender = ''
                sender_iban = ''
                reference = ''
                if txdtls is not None:
                    rmt = txdtls.find('.//' + '{' + ns['camt'] + '}RmtInf/' + '{' + ns['camt'] + '}Ustrd')
                    if rmt is not None:
                        reference = rmt.text or ''
                    for dbtr_path in [
                        './/' + '{' + ns['camt'] + '}RltdPties/' + '{' + ns['camt'] + '}Dbtr/' + '{' + ns['camt'] + '}Nm',
                        './/' + '{' + ns['camt'] + '}RltdPties/' + '{' + ns['camt'] + '}Pty/' + '{' + ns['camt'] + '}Nm',
                        './/' + '{' + ns['camt'] + '}Dbtr/' + '{' + ns['camt'] + '}Nm',
                    ]:
                        nm = txdtls.find(dbtr_path)
                        if nm is not None:
                            sender = nm.text or ''
                            break
                    for ib_path in [
                        './/' + '{' + ns['camt'] + '}RltdPties/' + '{' + ns['camt'] + '}DbtrAcct/' + '{' + ns['camt'] + '}Id/' + '{' + ns['camt'] + '}IBAN',
                        './/' + '{' + ns['camt'] + '}DbtrAcct/' + '{' + ns['camt'] + '}Id/' + '{' + ns['camt'] + '}IBAN',
                    ]:
                        ib = txdtls.find(ib_path)
                        if ib is not None:
                            sender_iban = ib.text or ''
                            break
                if bid_text not in camt_lines:
                    camt_lines[bid_text] = {
                        'booking_id': bid_text,
                        'date': book_date,
                        'amount': amount,
                        'sender': sender,
                        'sender_iban': sender_iban,
                        'reference': reference,
                        'is_return': is_return,
                        'rvt_ind': is_return
                    }
        except Exception:
            pass
    all_bl = []
    camt_bids = set(camt_lines.keys())
    for b in bank_lines:
        if b['booking_id'] in camt_bids:
            camt_bids.discard(b['booking_id'])
        else:
            all_bl.append(b)
    for bid, cl in sorted(camt_lines.items()):
        all_bl.append(cl)
    all_bl.sort(key=lambda x: (x['date'] or date(9999, 1, 1), x['booking_id']))
    return all_bl


def extract_original_booking_id(reference):
    if not reference:
        return None
    m = re.search(r'(BK\d+|R\d+|\d+)', reference)
    if m:
        return m.group(1)
    return None


def find_family_payment(norm_ref, norm_sender, members, oi_by_member, sender_iban=None):
    """R-41: Family payment matching.
    The reference or sender contains 'familie', 'family' or 'fam' followed by
    a word equal to the normalised last_name of a member with a family_id.
    If members of exactly one family have that last name -> that family.
    If several families have that last name -> check IBAN match.
    If still ambiguous -> no match."""
    keywords = ['familie', 'family', 'fam']
    for text in [norm_ref, norm_sender]:
        if not text:
            continue
        words = text.split()
        for i, w in enumerate(words):
            if w in keywords:
                if i + 1 < len(words):
                    norm_lname = words[i + 1]
                    # Find all families with members having this normalised last name
                    families_with_lname = defaultdict(list)
                    for mid, m in members.items():
                        m_lname = normalize_text(m.get('last_name', ''))
                        fid = m.get('family_id', '').strip()
                        if m_lname == norm_lname and fid:
                            families_with_lname[fid].append(mid)
                    if len(families_with_lname) == 1:
                        fid, mids = list(families_with_lname.items())[0]
                        return (fid, mids)
                    elif len(families_with_lname) > 1:
                        if sender_iban:
                            # Check which family's member has matching IBAN
                            matching_families = []
                            for fid, mids in families_with_lname.items():
                                for mid in mids:
                                    m = members.get(mid, {})
                                    if m.get('iban', '').strip().upper() == sender_iban.upper():
                                        matching_families.append((fid, mids))
                                        break
                            if len(matching_families) == 1:
                                return matching_families[0]
    return None


def find_iban_match(sender_iban, members, oi_by_member):
    if not sender_iban:
        return None
    sender_iban_upper = sender_iban.upper()
    matching_mids = []
    for mid, m in members.items():
        m_iban = m.get('iban', '').strip()
        if m_iban and m_iban.upper() == sender_iban_upper:
            if mid in oi_by_member:
                matching_mids.append(mid)
    if len(matching_mids) == 1:
        return matching_mids[0]
    return None


def find_name_match(norm_ref, norm_sender, members, oi_by_member):
    """R-43: Name match.
    Match based on normalised name appearing in reference or sender.
    Only match if exactly one member's name matches and they have open items."""
    all_words = set()
    if norm_ref:
        all_words.update(norm_ref.split())
    if norm_sender:
        all_words.update(norm_sender.split())
    if not all_words:
        return None
    matching_mids = []
    for mid, m in members.items():
        if mid not in oi_by_member:
            continue
        norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
        norm_name_rev = normalize_text(m.get('last_name', '') + ' ' + m.get('first_name', ''))
        name_parts = norm_name.split()
        if len(name_parts) == 0:
            continue
        matched = False
        if len(name_parts) == 1:
            if name_parts[0] in all_words:
                matched = True
        else:
            if norm_name in all_words or norm_name_rev in all_words:
                matched = True
            else:
                all_words_list = sorted(all_words)
                for i in range(len(all_words_list) - len(name_parts) + 1):
                    seq = all_words_list[i:i+len(name_parts)]
                    if levenshtein(norm_name, ' '.join(seq)) <= 2:
                        matched = True
                        break
        if matched:
            matching_mids.append(mid)
    if len(matching_mids) == 1:
        return matching_mids[0]
    return None


def is_donation(norm_ref, norm_sender):
    for text in [norm_ref, norm_sender]:
        if 'spende' in text or 'donation' in text:
            return True
    return False


def process_matching(all_bl, open_items, members, config, year, today, credit_used_map, credits_prev, original_members):
    allocs = []
    unmatched = []
    returned_booking_ids = set()
    donations_list = []
    new_credits = defaultdict(float)

    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    for bl in all_bl:
        if bl['is_return']:
            bid = bl['booking_id']
            ref = bl.get('reference', '')
            orig_bid = extract_original_booking_id(ref)
            if orig_bid:
                returned_booking_ids.add(orig_bid)
                to_remove = []
                for i, a in enumerate(allocs):
                    if a.get('booking_id') == orig_bid:
                        to_remove.append(i)
                for i in reversed(to_remove):
                    allocs.pop(i)
                to_remove2 = []
                for i, u in enumerate(unmatched):
                    if u.get('booking_id') == orig_bid:
                        to_remove2.append(i)
                for i in reversed(to_remove2):
                    unmatched.pop(i)
                continue

        norm_ref = normalize_text(bl.get('reference', ''))
        norm_sender = normalize_text(bl.get('sender', ''))
        sender = bl.get('sender', '')
        ref = bl.get('reference', '')

        if bl['amount'] > 0 and is_donation(norm_ref, norm_sender):
            donations_list.append({
                'booking_id': bl['booking_id'],
                'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                'amount': bl['amount'],
                'sender': sender
            })
            continue

        member_ids_in_ref = extract_member_ids_from_text(bl.get('reference', ''))
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            remaining = bl['amount']
            if mid in oi_by_member and remaining > 0:
                for item in oi_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item['amount_open'] <= 0:
                        continue
                    pay = min(item['amount_open'], remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'],
                        'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                        'member_id': mid,
                        'rule': 'R-40',
                        'item_year': str(item['year']),
                        'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
            if remaining > 0 and mid in members:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'member_id': mid,
                    'rule': 'R-40',
                    'item_year': str(year),
                    'item_kind': 'credit',
                    'amount': round2(remaining)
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
                            'booking_id': bl['booking_id'],
                            'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                            'member_id': mid,
                            'rule': 'R-45',
                            'item_year': str(item['year']),
                            'item_kind': item['kind'],
                            'amount': pay
                        })
                        item['amount_open'] = round2(item['amount_open'] - pay)
                        remaining = round2(remaining - pay)
            if remaining > 0:
                unmatched.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'amount': round2(remaining),
                    'sender': sender,
                    'reference': ref,
                    'reason': 'no_match'
                })
            continue

        family_match = find_family_payment(norm_ref, norm_sender, members, oi_by_member, bl.get('sender_iban', ''))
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
                        'booking_id': bl['booking_id'],
                        'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                        'member_id': mid,
                        'rule': 'R-41',
                        'item_year': str(item['year']),
                        'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
            if remaining > 0:
                unmatched.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'amount': round2(remaining),
                    'sender': sender,
                    'reference': ref,
                    'reason': 'no_match'
                })
            continue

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
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'member_id': mid,
                    'rule': 'R-42',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            if remaining > 0:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'member_id': mid,
                    'rule': 'R-42',
                    'item_year': str(year),
                    'item_kind': 'credit',
                    'amount': round2(remaining)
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
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'member_id': mid,
                    'rule': 'R-43',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            if remaining > 0:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
                    'member_id': mid,
                    'rule': 'R-43',
                    'item_year': str(year),
                    'item_kind': 'credit',
                    'amount': round2(remaining)
                })
            continue

        unmatched.append({
            'booking_id': bl['booking_id'],
            'date': bl['date'] if isinstance(bl['date'], date) else bl['date'],
            'amount': bl['amount'],
            'sender': sender,
            'reference': ref,
            'reason': 'no_match'
        })

    return allocs, unmatched, returned_booking_ids, dict(new_credits), donations_list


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
            'member_id': mid,
            'year': year,
            'level': new_level,
            'open_amount': total_open,
            'fee': fee_amount
        })
        if fee_amount > 0:
            rem_items.append({
                'member_id': mid,
                'year': year,
                'kind': 'reminder_fee',
                'date': today,
                'amount': fee_amount,
                'amount_open': fee_amount,
                'event_id': ''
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
            'mandate_id': mand['mandate_id'],
            'member_id': mid,
            'sequence': seq,
            'amount': fmt(total_open)
        })
        m = members[mid]
        dd_txs.append({
            'mandate_id': mand['mandate_id'],
            'member_id': mid,
            'seq_type': seq,
            'amount': total_open,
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
                            'member_id': mid,
                            'year': year,
                            'kind': 'event',
                            'date': event_date,
                            'amount': price,
                            'amount_open': price,
                            'event_id': eid
                        })
                    else:
                        income_guests += price
            event_participants.append({
                'event_id': eid,
                'reg_id': rid,
                'member_id': mid,
                'guest_name': guest_name,
                'status': status,
                'fee': fmt(price)
            })
        event_participants.sort(key=lambda x: (x['event_id'],
            next((r.get('registered_at', '') for r in regs if r['reg_id'] == x['reg_id']), ''),
            x['reg_id']))
        events_summary.append({
            'event_id': eid,
            'name': ev.get('name', ''),
            'date': ev.get('date', ''),
            'capacity': capacity,
            'places_taken': len(place_members),
            'waitlist': len(waitlist),
            'income_members': fmt(income_members),
            'income_guests': fmt(income_guests)
        })
    return event_participants, events_summary, event_items


def process_bookkeeping(config, open_items, expenses, opening_balances,
                       unmatched, allocs, credit_usage, returned_booking_ids, rem_items, event_items, donations_list):
    year = config['year']
    today = parse_date(config['today'])
    journal_entries = []
    entry_counter = [0]
    def add_entry(d, text, debit, credit, amount):
        entry_counter[0] += 1
        journal_entries.append((d, entry_counter[0], text, debit, credit, amount))

    for ob in opening_balances:
        acct = ob['account']
        bal = float(ob['balance'])
        if bal > 0:
            add_entry(date(year, 1, 1), 'Opening balance', acct, '9100', bal)
        elif bal < 0:
            add_entry(date(year, 1, 1), 'Opening balance', '9100', acct, abs(bal))

    for item in open_items:
        if item['kind'] == 'fee':
            d = item['date']
            if isinstance(d, str):
                d = parse_date(d)
            if d:
                add_entry(d, f"Fee {item['year']} {item['member_id']}", '1100', '3000', item['amount'])

    for item in rem_items:
        if item['kind'] == 'reminder_fee':
            d = item['date']
            if isinstance(d, str):
                d = parse_date(d)
            if d:
                add_entry(d, f"Reminder fee {item['member_id']}", '1100', '3100', item['amount'])

    for item in event_items:
        d = item['date']
        if isinstance(d, str):
            d = parse_date(d)
        if d:
            add_entry(d, f"Event {item.get('event_id', '')} {item['member_id']}", '1100', '3200', item['amount'])

    for alloc in allocs:
        if alloc.get('booking_id'):
            d = alloc['date']
            if isinstance(d, str):
                d = parse_date(d)
            if d:
                add_entry(d, f"Payment {alloc['booking_id']}", '1020', '1100', alloc['amount'])

    for um in unmatched:
        d = um['date']
        if isinstance(d, str):
            d = parse_date(d)
        if d:
            add_entry(d, f"Unassigned {um['booking_id']}", '1020', '2100', um['amount'])

    for exp in expenses:
        acct = exp['account']
        amt = float(exp['amount'])
        paid_from = exp.get('paid_from', '')
        credit_acct = '1000' if paid_from == 'cash' else '1020'
        d = parse_date(exp['date'])
        if d:
            add_entry(d, f"Receipt {exp['receipt_id']} {exp.get('text', '')}", acct, credit_acct, amt)

    for don in donations_list:
        d = don['date']
        if isinstance(d, str):
            d = parse_date(d)
        if d:
            add_entry(d, f"Donation {don['booking_id']}", '1020', '3300', don['amount'])

    journal_entries.sort(key=lambda x: (x[0], x[1]))
    journal_rows = []
    for i, (d, num, text, debit, credit, amount) in enumerate(journal_entries):
        if amount > 0:
            journal_rows.append({
                'entry_id': i + 1,
                'date': d.isoformat() if isinstance(d, date) else str(d),
                'debit': debit,
                'credit': credit,
                'amount': fmt(amount),
                'text': text
            })

    acct_totals = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
    for row in journal_rows:
        acct_totals[row['debit']]['debit'] += float(row['amount'])
        acct_totals[row['credit']]['credit'] += float(row['amount'])
    trial_balance = []
    for acct in sorted(acct_totals.keys()):
        d = acct_totals[acct]['debit']
        c = acct_totals[acct]['credit']
        trial_balance.append({
            'account': acct,
            'debit': fmt(d),
            'credit': fmt(c),
            'balance': fmt(d - c)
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


def generate_report(members, fees, open_items, acct_totals, config, year, today, donations):
    active_members = []
    for mid, m in members.items():
        jo = parse_date(m.get('joined', ''))
        le = parse_date(m.get('left', ''))
        if jo and jo <= today and (le is None or le >= today):
            active_members.append(m)
    members_total = len(active_members)
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for m in active_members:
        fc = get_fee_class_on_day(m, today, [])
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
        'year': year,
        'members_total': members_total,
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
        items = [i for i in open_items if i['member_id'] == mid and i['amount_open'] > 0]
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        lines = [
            f'{first_name} {last_name}',
            street,
            f'{zip_code} {city}',
            '',
            f'Reminder {level} for the membership fee {year}',
            '',
            f'Dear {first_name} {last_name},',
            '',
            'according to our records the following amounts are still open:'
        ]
        for item in items:
            lines.append(f'  {item["year"]} {item["kind"]} {fmt(item["amount_open"])}')
        if fee > 0:
            lines.append(f'  {year} reminder_fee {fmt(fee)}')
        lines.append('')
        lines.append(f'Total: {fmt(open_amount + fee)}')
        lines.append('')
        if level == 1:
            lines.append('Please pay within 30 days.')
        elif level == 2:
            lines.append('Please pay within 14 days.')
        elif level == 3:
            lines.append('This is our final notice. Please pay within 10 days.')
        lines.append('')
        lines.append(f'{creditor}, treasurer')
        letter_text = '\n'.join(lines) + '\n'
        letters.append((mid, letter_text))
    return letters


def write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees,
                     open_items, unmatched, allocs, credits_csv, returned_booking_ids,
                     reminders, rem_items, letters, journal, trial_balance, closing,
                     collections, dd_txs, event_participants, events_summary, report,
                     privacy_log, privacy_files, deleted_members, config, year, today, donations_list,
                     acct_totals):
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
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rc,
                  ['change_id', 'member_id', 'field', 'reason'])
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_lines,
                  ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    fees_out = []
    for f in fees:
        fees_out.append({
            'member_id': f['member_id'], 'year': f['year'],
            'class_h1': f['class_h1'], 'class_h2': f['class_h2'],
            'fee_h1': fmt(f['fee_h1']), 'fee_h2': fmt(f['fee_h2']),
            'discount': fmt(f['discount']), 'family_reduction': fmt(f['family_reduction']),
            'fee': fmt(f['fee'])
        })
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_out,
                  ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                   'discount', 'family_reduction', 'fee'])
    allocs_out = []
    for a in allocs:
        allocs_out.append({
            'booking_id': a['booking_id'],
            'date': a['date'] if isinstance(a['date'], str) else a['date'].isoformat() if hasattr(a['date'], 'isoformat') else str(a['date']),
            'member_id': a['member_id'],
            'rule': a['rule'],
            'item_year': a['item_year'],
            'item_kind': a['item_kind'],
            'amount': fmt(a['amount'])
        })
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), allocs_out,
                  ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    unmatched_out = []
    for u in unmatched:
        unmatched_out.append({
            'booking_id': u['booking_id'],
            'date': u['date'] if isinstance(u['date'], str) else u['date'].isoformat() if hasattr(u['date'], 'isoformat') else str(u['date']),
            'amount': fmt(u['amount']),
            'sender': u['sender'],
            'reference': u['reference'],
            'reason': u['reason']
        })
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched_out,
                  ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
    credits_out = []
    for mid, amt in sorted(credits_csv.items()):
        if amt > 0:
            credits_out.append({'member_id': mid, 'amount': fmt(amt)})
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_out,
                  ['member_id', 'amount'])
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    owed_out = []
    for mid in sorted(oi_by_member.keys()):
        total = sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0)
        if total > 0:
            owed_out.append({'member_id': mid, 'amount': fmt(total)})
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_out,
                  ['member_id', 'amount'])
    open_items_out = []
    for item in open_items:
        if item['amount_open'] > 0:
            d = item['date']
            open_items_out.append({
                'member_id': item['member_id'],
                'year': item['year'],
                'kind': item['kind'],
                'date': d if isinstance(d, str) else d.isoformat(),
                'amount_original': fmt(item['amount']),
                'amount_open': fmt(item['amount_open'])
            })
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_out,
                  ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])
    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders,
                  ['member_id', 'year', 'level', 'open_amount', 'fee'])
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for mid, text in letters:
        write_text_file(os.path.join(letters_dir, f'{mid}.txt'), text)
    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal,
                  ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                  ['account', 'debit', 'credit', 'balance'])
    write_json_file(os.path.join(output_dir, 'closing.json'), closing)
    if dd_txs:
        write_pain008(os.path.join(output_dir, 'pain008.xml'), dd_txs, config)
    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections,
                  ['mandate_id', 'member_id', 'sequence', 'amount'])
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants,
                  ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                  ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                   'income_members', 'income_guests'])
    write_json_file(os.path.join(output_dir, 'report.json'), report)
    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                  ['request_id', 'date', 'member_id', 'type', 'result'])
    privacy_dir = os.path.join(output_dir, 'privacy')
    for pf in privacy_files:
        if pf[0] == 'access':
            mid = pf[1]
            fp = os.path.join(privacy_dir, f'{mid}.json')
            write_privacy_access(fp, members.get(mid, {}), audit_lines, fees, allocs,
                               open_items, reminders, event_participants)
    donations_out = []
    for don in donations_list:
        donations_out.append({
            'booking_id': don['booking_id'],
            'date': don['date'] if isinstance(don['date'], str) else don['date'].isoformat() if hasattr(don['date'], 'isoformat') else str(don['date']),
            'amount': fmt(don['amount']),
            'sender': don['sender']
        })
    write_csv_file(os.path.join(output_dir, 'donations.csv'), donations_out,
                  ['booking_id', 'date', 'amount', 'sender'])


def write_pain008(filepath, txs, config):
    root = ET.Element('Document')
    grphdr = ET.SubElement(root, 'GrpHdr')
    ET.SubElement(grphdr, 'MsgId').text = f"DD-{config['year']}-{config['collection_date']}"
    ET.SubElement(grphdr, 'CreDtTm').text = f"{config['today']}T00:00:00"
    ET.SubElement(grphdr, 'NbOfTxs').text = str(len(txs))
    ctrlsum = sum(t['amount'] for t in txs)
    ET.SubElement(grphdr, 'CtrlSum').text = fmt(ctrlsum)
    creditor = config['creditor']
    frst = [t for t in txs if t['seq_type'] == 'FRST']
    rcvr = [t for t in txs if t['seq_type'] == 'RCUR']
    if frst:
        pmtinf = ET.SubElement(root, 'PmtInf')
        ET.SubElement(pmtinf, 'PmtInfId').text = f"DD-{config['year']}-FRST"
        ET.SubElement(pmtinf, 'PmtMtd').text = 'DD'
        ET.SubElement(pmtinf, 'NbOfTxs').text = str(len(frst))
        ET.SubElement(pmtinf, 'CtrlSum').text = fmt(sum(t['amount'] for t in frst))
        ET.SubElement(pmtinf, 'PmtInfData').text = 'PMT'
        ET.SubElement(pmtinf, 'ReqdColltnDt').text = config['collection_date']
        ET.SubElement(pmtinf, 'SeqTp').text = 'FRST'
        cdtr = ET.SubElement(pmtinf, 'Cdtr')
        ET.SubElement(cdtr, 'Nm').text = creditor['name']
        cdtr_acct = ET.SubElement(pmtinf, 'CdtrAcct')
        cdtr_id = ET.SubElement(cdtr_acct, 'Id')
        ET.SubElement(cdtr_id, 'IBAN').text = creditor['iban']
        cdtr_agnt = ET.SubElement(pmtinf, 'CdtrAgt')
        fin_inst_id = ET.SubElement(cdtr_agnt, 'FinInstId')
        ET.SubElement(fin_inst_id, 'BIC').text = creditor.get('creditor_id', '')
        for t in frst:
            drct_dbt_tx_inf = ET.SubElement(pmtinf, 'DrctDbtTxInf')
            ET.SubElement(drct_dbt_tx_inf, 'PmtId').text = ''
            end_to_end = ET.SubElement(drct_dbt_tx_inf, 'EndToEndId')
            end_to_end.text = f"{t['member_id']}-{config['year']}"
            instd_amt = ET.SubElement(drct_dbt_tx_inf, 'InstdAmt')
            instd_amt.set('Ccy', 'CHF')
            instd_amt.text = fmt(t['amount'])
            mndt_id = ET.SubElement(drct_dbt_tx_inf, 'MndtId')
            ET.SubElement(mndt_id, 'DrctDbtSchemId').text = ''
            ET.SubElement(mndt_id, 'Prtry').text = f"MD-{t['mandate_id']}"
            ET.SubElement(drct_dbt_tx_inf, 'DtOfSgntr').text = t['signed']
            dbtr = ET.SubElement(drct_dbt_tx_inf, 'Dbtr')
            ET.SubElement(dbtr, 'Nm').text = f"{t['first_name']} {t['last_name']}"
            dbtr_agnt = ET.SubElement(drct_dbt_tx_inf, 'DbtrAgt')
            fin_inst_id3 = ET.SubElement(dbtr_agnt, 'FinInstId')
            ET.SubElement(fin_inst_id3, 'BIC').text = 'BIC'
            dbtr_acct = ET.SubElement(drct_dbt_tx_inf, 'DbtrAcct')
            ET.SubElement(dbtr_acct, 'Id').text = ''
            ET.SubElement(dbtr_acct, 'IBAN').text = t['iban']
    if rcvr:
        pmtinf = ET.SubElement(root, 'PmtInf')
        ET.SubElement(pmtinf, 'PmtInfId').text = f"DD-{config['year']}-RCUR"
        ET.SubElement(pmtinf, 'PmtMtd').text = 'DD'
        ET.SubElement(pmtinf, 'NbOfTxs').text = str(len(rcvr))
        ET.SubElement(pmtinf, 'CtrlSum').text = fmt(sum(t['amount'] for t in rcvr))
        ET.SubElement(pmtinf, 'PmtInfData').text = 'PMT'
        ET.SubElement(pmtinf, 'ReqdColltnDt').text = config['collection_date']
        ET.SubElement(pmtinf, 'SeqTp').text = 'RCUR'
        cdtr = ET.SubElement(pmtinf, 'Cdtr')
        ET.SubElement(cdtr, 'Nm').text = creditor['name']
        cdtr_acct = ET.SubElement(pmtinf, 'CdtrAcct')
        cdtr_id = ET.SubElement(cdtr_acct, 'Id')
        ET.SubElement(cdtr_id, 'IBAN').text = creditor['iban']
        cdtr_agnt = ET.SubElement(pmtinf, 'CdtrAgt')
        fin_inst_id = ET.SubElement(cdtr_agnt, 'FinInstId')
        ET.SubElement(fin_inst_id, 'BIC').text = creditor.get('creditor_id', '')
        for t in rcvr:
            drct_dbt_tx_inf = ET.SubElement(pmtinf, 'DrctDbtTxInf')
            ET.SubElement(drct_dbt_tx_inf, 'PmtId').text = ''
            end_to_end = ET.SubElement(drct_dbt_tx_inf, 'EndToEndId')
            end_to_end.text = f"{t['member_id']}-{config['year']}"
            instd_amt = ET.SubElement(drct_dbt_tx_inf, 'InstdAmt')
            instd_amt.set('Ccy', 'CHF')
            instd_amt.text = fmt(t['amount'])
            mndt_id = ET.SubElement(drct_dbt_tx_inf, 'MndtId')
            ET.SubElement(mndt_id, 'DrctDbtSchemId').text = ''
            ET.SubElement(mndt_id, 'Prtry').text = f"MD-{t['mandate_id']}"
            ET.SubElement(drct_dbt_tx_inf, 'DtOfSgntr').text = t['signed']
            dbtr = ET.SubElement(drct_dbt_tx_inf, 'Dbtr')
            ET.SubElement(dbtr, 'Nm').text = f"{t['first_name']} {t['last_name']}"
            dbtr_agnt = ET.SubElement(drct_dbt_tx_inf, 'DbtrAgt')
            fin_inst_id3 = ET.SubElement(dbtr_agnt, 'FinInstId')
            ET.SubElement(fin_inst_id3, 'BIC').text = 'BIC'
            dbtr_acct = ET.SubElement(drct_dbt_tx_inf, 'DbtrAcct')
            ET.SubElement(dbtr_acct, 'Id').text = ''
            ET.SubElement(dbtr_acct, 'IBAN').text = t['iban']
    tree = ET.ElementTree(root)
    ET.indent(tree, space='  ')
    tree.write(filepath, encoding='utf-8', xml_declaration=True)


def write_privacy_access(filepath, member, audit_lines, fees, allocs, open_items, reminders, events):
    mid = member.get('member_id', '')
    member_data = {k: str(v) for k, v in member.items()}
    def to_str(obj):
        if isinstance(obj, date):
            return obj.isoformat()
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, dict):
            return {k: to_str(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [to_str(i) for i in obj]
        return obj
    changes = [to_str(a) for a in audit_lines if a.get('member_id') == mid]
    member_fees = [to_str(f) for f in fees if f.get('member_id') == mid]
    member_allocs = [to_str(a) for a in allocs if a.get('member_id') == mid]
    member_items = [to_str(i) for i in open_items if i.get('member_id') == mid]
    member_reminders = [to_str(r) for r in reminders if r.get('member_id') == mid]
    member_events = [to_str(e) for e in events if e.get('member_id') == mid]
    priv = {
        'member': member_data,
        'changes': changes,
        'fees': member_fees,
        'allocations': member_allocs,
        'open_items': member_items,
        'reminders': member_reminders,
        'events': member_events
    }
    write_json_file(filepath, priv)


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
    status_changes = build_status_changes(members, member_changes, today)
    fees, duplicates = compute_fees(members, config, discounts, year, status_changes)
    open_items = create_open_items(open_items_prev, fees, year)

    r47_allocs_1, credit_used_map = apply_credits_r47(open_items, credits_prev, year, date(year, 1, 1))

    event_participants, events_summary, event_items = process_events(
        events, registrations, members, year, today)
    for ei in event_items:
        open_items.append(ei)

    all_bl = process_bank_lines(input_dir, year, today)
    allocs_bank, unmatched, returned_booking_ids, new_credits, donations_list = process_matching(
        all_bl, open_items, members, config, year, today, credit_used_map, credits_prev, members)

    r47_allocs_2, _ = apply_credits_r47(open_items, new_credits, year, today)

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
        unmatched, allocs_bank, credit_usage_total, returned_booking_ids, rem_items, event_items, donations_list)

    report = generate_report(members, fees, open_items, acct_totals, config, year, today, donations_list)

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

    write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees,
                     open_items, unmatched, all_allocs, credits_csv, returned_booking_ids,
                     reminders, rem_items, letters, journal, trial_balance, closing,
                     collections, dd_txs, event_participants, events_summary, report,
                     privacy_log, privacy_files, deleted_members_set, config, year, today, donations_list,
                     acct_totals)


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
                    self.wfile.write(json.dumps({'error': 'not found'}).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'not found'}).encode())
        def log_message(self, fmt, *args):
            pass
    HTTPServer(('127.0.0.1', port), Handler).serve_forever()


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


if __name__ == '__main__':
    main()
