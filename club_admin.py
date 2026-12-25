#!/usr/bin/env python3
"""Club Administration System - Full Version (rewritten)"""
import csv
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict, OrderedDict
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
from http.server import HTTPServer, BaseHTTPRequestHandler
import unicodedata


def round2(v):
    """Round to 2 decimals, half up."""
    return float(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def fmt(v):
    """Format a number to 2 decimal places."""
    return f"{v:.2f}"


def normalize_text(text):
    """R-11: Normalise text for comparisons."""
    if not text:
        return ""
    s = str(text).lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def levenshtein(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (c1 != c2)))
        prev = curr
    return prev[-1]


def parse_date(s):
    """Parse a date string YYYY-MM-DD."""
    if not s or str(s).strip() == '':
        return None
    try:
        return datetime.strptime(str(s).strip(), '%Y-%m-%d').date()
    except:
        return None


def parse_datetime(s):
    """Parse a datetime string YYYY-MM-DDTHH:MM:SS."""
    if not s or str(s).strip() == '':
        return None
    try:
        return datetime.strptime(str(s).strip(), '%Y-%m-%dT%H:%M:%S')
    except:
        return None


def read_csv_file(fp):
    """Read a CSV file and return list of dicts."""
    if not os.path.exists(fp):
        return []
    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()
    if not content.strip():
        return []
    return [dict(r) for r in csv.DictReader(StringIO(content))]


def write_csv_file(fp, rows, fieldnames):
    """Write a CSV file."""
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, '') for k in fieldnames})


def write_json_file(fp, data):
    """Write a JSON file."""
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_text_file(fp, text):
    """Write a text file."""
    d = os.path.dirname(fp)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(text)


def extract_member_ids_from_reference(reference):
    """Extract member IDs from a reference string (R-40).
    Matches M followed by 4 digits, with optional space/dash between M and digits.
    Must not be part of a longer word or number."""
    if not reference:
        return []
    matches = []
    # Pattern: word boundary before M, optional space/dash, 4 digits, word boundary after
    for m in re.finditer(r'(?<![a-zA-Z0-9])[mM]([\s\-]?)([0-9]{4})(?![a-zA-Z0-9])', reference):
        mid = 'M' + m.group(2)
        matches.append(mid)
    return matches


def item_kind_order(kind):
    """Order for R-30."""
    return {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}.get(kind, 4)


# ============================================================
# MAIN
# ============================================================

def main():
    if len(sys.argv) < 3:
        print('Usage: python club_admin.py <input_dir> <output_dir> [serve <port>]', file=sys.stderr)
        sys.exit(1)
    mode = sys.argv[1]
    input_dir = sys.argv[2]
    if mode == 'serve':
        output_dir = sys.argv[3]
        port = int(sys.argv[4])
        batch_run(input_dir, output_dir)
        serve_mode(output_dir, port)
    else:
        output_dir = sys.argv[3] if len(sys.argv) > 3 else None
        if output_dir is None:
            print('Missing output directory', file=sys.stderr)
            sys.exit(1)
        batch_run(input_dir, output_dir)


def load_config(input_dir):
    p = os.path.join(input_dir, 'config.json')
    if not os.path.exists(p):
        print('Missing required file: config.json', file=sys.stderr)
        sys.exit(2)
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)


def compute_fee_class_for_day(initial_status, status_changes, birth_date_str, day):
    """R-20, R-24: Determine fee class for a given day."""
    effective_status = initial_status
    for sc in status_changes:
        if sc['date'] <= day:
            effective_status = sc['new_value']

    if effective_status == 'honorary':
        return 'honorary'
    if effective_status == 'passive':
        return 'passive'

    bd = parse_date(birth_date_str)
    age = 999
    if bd:
        birthday_this_year = date(day.year, bd.month, bd.day)
        age = day.year - bd.year if day >= birthday_this_year else day.year - bd.year - 1

    if age < 18:
        return 'youth'
    if effective_status == 'student':
        return 'student'
    if effective_status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def first_active(joined, left, half_start, half_end):
    """Check if member is active on a half and return the first active day."""
    if joined > half_end:
        return None
    if left is not None and left < half_start:
        return None
    f = max(joined, half_start)
    return f if f <= half_end else None


def apply_member_changes(members_raw, member_changes, today):
    """R-10: Apply member changes."""
    members = {}
    for m in members_raw:
        mid = m['member_id']
        members[mid] = dict(m)
        members[mid]['_initial_status'] = m.get('status', '')

    sc_sorted = sorted(member_changes, key=lambda c: (c.get('date', ''), c.get('change_id', '')))
    audit_lines = []
    rejected = []
    valid_fields = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left']

    for ch in sc_sorted:
        cid = ch.get('change_id', '')
        cd = parse_date(ch.get('date', ''))
        mid = ch.get('member_id', '')
        fld = ch.get('field', '')
        nv = ch.get('new_value', '').strip()

        if cd is None or cd > today:
            continue
        if mid not in members:
            rejected.append({'change_id': cid, 'member_id': mid, 'field': fld, 'reason': 'unknown_member'})
            continue
        if fld not in valid_fields or fld == 'member_id':
            rejected.append({'change_id': cid, 'member_id': mid, 'field': fld, 'reason': 'unknown_field'})
            continue

        ov = members[mid].get(fld, '')
        members[mid][fld] = nv
        audit_lines.append({
            'date': ch.get('date', ''),
            'change_id': cid,
            'member_id': mid,
            'field': fld,
            'old_value': ov,
            'new_value': nv
        })

    return members, rejected, audit_lines


def compute_fees(members, config, discounts, year, status_changes_by_member):
    """R-20 to R-23: Compute fees."""
    fee_classes = config['fees']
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
        sc_list = status_changes_by_member.get(mid, [])

        if fh1 is not None:
            c1 = compute_fee_class_for_day(m['_initial_status'], sc_list, m.get('birth_date', ''), fh1)
            f1 = fee_classes.get(c1, 120) / 2.0
        if fh2 is not None:
            c2 = compute_fee_class_for_day(m['_initial_status'], sc_list, m.get('birth_date', ''), fh2)
            f2 = fee_classes.get(c2, 120) / 2.0

        if fh1 is None and fh2 is None:
            continue

        fee_rows.append({
            'member_id': mid, 'year': year,
            'class_h1': c1, 'class_h2': c2,
            'fee_h1': f1, 'fee_h2': f2,
            'discount': 0.0, 'family_reduction': 0.0,
            'fee': 0.0,
            'birth_date': bd,
            'family_id': m.get('family_id', '').strip()
        })

    apply_fam_cap(fee_rows, fm, fcap)

    for r in fee_rows:
        r['fee'] = round2(r['fee_h1'] + r['fee_h2'] - r['discount'] - r['family_reduction'])

    return fee_rows


def apply_fam_cap(fee_rows, fm, fcap):
    """R-23: Family cap."""
    for fid, mids in fm.items():
        fr = [r for r in fee_rows if r['member_id'] in mids]
        if not fr:
            continue
        total = sum(r['fee_h1'] + r['fee_h2'] - r['discount'] for r in fr)
        if total <= fcap:
            continue
        # Sort by youngest first (latest birth date; equal birth dates: higher member_id first)
        fr.sort(key=lambda r: (r['birth_date'] or date(1900, 1, 1), r['member_id']))
        fr.reverse()  # youngest first

        reduction_needed = total - fcap
        for r in fr:
            if reduction_needed <= 0:
                break
            available = r['fee_h1'] + r['fee_h2'] - r['discount']
            reduc = min(reduction_needed, available)
            r['family_reduction'] = round2(r['family_reduction'] + reduc)
            reduction_needed = round2(reduction_needed - reduc)


def create_open_items(open_items_prev, fees, year):
    """Create open items from previous year and fees."""
    open_items = []

    # Previous year open items (no date column - use 01-01 of their year)
    for oi in open_items_prev:
        open_items.append({
            'member_id': oi['member_id'],
            'year': int(oi['year']),
            'kind': oi['kind'],
            'date': date(int(oi['year']), 1, 1),
            'amount': float(oi['amount']),
            'amount_open': float(oi['amount']),
            'event_id': ''
        })

    # Fee items for the billed year
    for f in fees:
        if f['fee'] > 0:
            jo = parse_date(f.get('member_joined', ''))
            date_val = jo if jo and jo > date(year, 1, 1) else date(year, 1, 1)
            open_items.append({
                'member_id': f['member_id'],
                'year': year,
                'kind': 'fee',
                'date': date_val,
                'amount': f['fee'],
                'amount_open': f['fee'],
                'event_id': ''
            })

    return open_items


def apply_credits_to_open_items(open_items, credits_prev, year):
    """R-47: Apply previous credits to open items. Returns (credit_usage, remaining_credits, credit_allocs)."""
    credit_usage = []
    remaining_credits = {}  # member_id -> remaining credit amount
    credit_allocs = []  # allocations for credit usage
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    for item in oi_by_member.values():
        item.sort(key=lambda i: (i['year'], item_kind_order(i['kind']), i['date'], i.get('event_id', '')))

    for cp in credits_prev:
        mid = cp['member_id']
        amt = float(cp['amount'])
        if amt <= 0:
            continue
        items = oi_by_member.get(mid, [])
        remaining = amt
        for item in items:
            if remaining <= 0:
                break
            if item['amount_open'] > 0:
                pay = min(remaining, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
                credit_usage.append({
                    'member_id': mid,
                    'amount': fmt(pay)
                })
                credit_allocs.append({
                    'booking_id': '',
                    'date': date(year, 1, 1).isoformat(),
                    'member_id': mid,
                    'rule': 'R-47',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': fmt(pay)
                })
        if remaining > 0:
            remaining_credits[mid] = round2(remaining)

    return credit_usage, remaining_credits, credit_allocs


def process_bank_lines(input_dir):
    """Read all bank CSV and CAMT files."""
    bank_lines = []
    bank_csv_map = {}

    csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    for fn in csv_files:
        fp = os.path.join(input_dir, fn)
        rows = read_csv_file(fp)
        for row in rows:
            bid = row['booking_id']
            if bid not in bank_csv_map:
                bank_csv_map[bid] = {
                    'booking_id': bid,
                    'date': parse_date(row['date']),
                    'amount': float(row['amount']),
                    'sender': row.get('sender', ''),
                    'sender_iban': row.get('sender_iban', ''),
                    'reference': row.get('reference', ''),
                    'is_return': False
                }

    camt_files = sorted([f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml')])
    for fn in camt_files:
        fp = os.path.join(input_dir, fn)
        tree = ET.parse(fp)
        root = tree.getroot()

        # Determine namespace
        ns_prefix = ''
        if root.tag.startswith('{'):
            ns_prefix = root.tag.split('}')[0][1:]

        def find_all(tag):
            if ns_prefix:
                return root.findall(f'{{{ns_prefix}}}{tag}')
            return root.findall(tag)

        all_ntrys = []
        for child in root.iter():
            if child.tag.endswith('Ntry'):
                all_ntrys.append(child)

        for ntry in all_ntrys:
            asvcr_ref = ntry.find('.//AcctSvcrRef')
            ntry_ref = ntry.find('.//NtryRef')
            booking_id = ''
            if asvcr_ref is not None and asvcr_ref.text:
                booking_id = asvcr_ref.text.strip()
            elif ntry_ref is not None and ntry_ref.text:
                booking_id = ntry_ref.text.strip()

            if not booking_id:
                continue

            bookg_dt = ntry.find('.//BookgDt/Dt')
            booking_date = parse_date(bookg_dt.text) if bookg_dt is not None and bookg_dt.text else date(2026, 1, 1)

            amt_el = ntry.find('.//Amt')
            amount = float(amt_el.text) if amt_el is not None else 0.0
            cdt_dbt = ntry.find('.//CdtDbtInd')
            if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                amount = -amount

            rvsl_ind = ntry.find('.//RvslInd')
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'

            tx_dtls = ntry.find('.//TxDtls')
            sender = ''
            sender_iban = ''
            reference = ''

            if tx_dtls is not None:
                dbtr_nm = tx_dtls.find('.//Dbtr/Nm')
                if dbtr_nm is None:
                    dbtr_nm = tx_dtls.find('.//Dbtr/Pty/Nm')
                if dbtr_nm is not None and dbtr_nm.text:
                    sender = dbtr_nm.text.strip()

                dbtr_acct = tx_dtls.find('.//DbtrAcct/Id/IBAN')
                if dbtr_acct is not None and dbtr_acct.text:
                    sender_iban = dbtr_acct.text.strip()

                ustrd_list = tx_dtls.findall('.//Ustrd')
                if ustrd_list:
                    reference = ' '.join(u.text.strip() for u in ustrd_list if u.text)

            camt_line = {
                'booking_id': booking_id,
                'date': booking_date,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'is_return': is_return
            }

            bank_csv_map[booking_id] = camt_line

    bank_lines = list(bank_csv_map.values())
    bank_lines.sort(key=lambda bl: (bl['date'] or date(2026, 1, 1), bl['booking_id']))

    return bank_lines


def process_matching(bank_lines, open_items, members, config, year, today):
    """R-40 to R-45: Match bank lines to open items."""
    allocs = []
    unmatched = []
    returned_booking_ids = set()
    new_credits = {}
    donations_list = []

    # Build lookup maps
    members_by_norm_last = defaultdict(list)
    members_by_iban = {}
    members_by_norm_name = {}

    for mid, m in members.items():
        norm_last = normalize_text(m.get('last_name', ''))
        if norm_last:
            members_by_norm_last[norm_last].append(mid)
        iban = m.get('iban', '').strip().upper().replace(' ', '')
        if iban:
            members_by_iban[iban] = mid
        norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
        norm_name2 = normalize_text(m.get('last_name', '') + ' ' + m.get('first_name', ''))
        if norm_name:
            members_by_norm_name[norm_name] = mid
        if norm_name2:
            members_by_norm_name[norm_name2] = mid

    family_members = defaultdict(list)
    for mid, m in members.items():
        fid = m.get('family_id', '').strip()
        if fid:
            family_members[fid].append(mid)

    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    for item in oi_by_member.values():
        item.sort(key=lambda i: (i['year'], item_kind_order(i['kind']), i['date'], i.get('event_id', '')))

    bank_lines_dict = {bl['booking_id']: bl for bl in bank_lines}

    for bl in bank_lines:
        bid = bl['booking_id']
        amount = bl['amount']
        norm_ref = normalize_text(bl['reference'])
        norm_sender = normalize_text(bl['sender'])
        sender_iban = bl['sender_iban'].upper().replace(' ', '') if bl['sender_iban'] else ''

        # Check for return
        if bl['is_return'] or amount < 0:
            ret_match = re.search(r'RETURN\s*(B[0-9]+)', bl['reference'], re.IGNORECASE)
            if ret_match:
                orig_bid = ret_match.group(1)
                if orig_bid in bank_lines_dict and orig_bid not in returned_booking_ids:
                    returned_booking_ids.add(orig_bid)
                    continue

            unmatched.append({
                'booking_id': bid,
                'date': bl['date'].isoformat() if bl['date'] else '',
                'amount': fmt(amount),
                'sender': bl['sender'],
                'reference': bl['reference'],
                'reason': 'unknown_return'
            })
            continue

        # R-39: Donations
        if ('spende' in norm_ref or 'donation' in norm_ref or
            'spende' in norm_sender or 'donation' in norm_sender):
            donations_list.append({
                'booking_id': bid,
                'date': bl['date'].isoformat() if bl['date'] else '',
                'amount': fmt(amount),
                'sender': bl['sender']
            })
            continue

        # R-40: Member number in reference
        member_ids_found = extract_member_ids_from_reference(bl['reference'])
        unique_mids = list(dict.fromkeys(member_ids_found))

        if len(unique_mids) == 1:
            mid = unique_mids[0]
            if mid in members:
                allocate_payment(bid, bl, mid, 'R-40', oi_by_member, allocs, new_credits, year)
                continue
            elif len(member_ids_found) > 1:
                allocate_multiple(bid, bl, member_ids_found, oi_by_member, allocs, new_credits)
                continue
        elif len(unique_mids) > 1:
            allocate_multiple(bid, bl, member_ids_found, oi_by_member, allocs, new_credits)
            continue

        # R-41: Family
        family_result = find_family(norm_ref, norm_sender, members_by_norm_last, members, sender_iban, family_members)
        if family_result:
            fid, f_mids = family_result
            # Use shared remaining across all family members
            remaining_family = amount
            for mid in sorted(f_mids):
                items = oi_by_member.get(mid, [])
                for item in items:
                    if remaining_family <= 0:
                        break
                    if item['amount_open'] > 0:
                        pay = min(remaining_family, item['amount_open'])
                        item['amount_open'] = round2(item['amount_open'] - pay)
                        remaining_family = round2(remaining_family - pay)
                        allocs.append({
                            'booking_id': bid,
                            'date': bl['date'].isoformat() if bl['date'] else '',
                            'member_id': mid,
                            'rule': 'R-41',
                            'item_year': str(item['year']),
                            'item_kind': item['kind'],
                            'amount': fmt(pay)
                        })
            if remaining_family > 0:
                # Credit to the member with lowest member_id (R-46)
                credit_mid = sorted(f_mids)[0]
                new_credits[credit_mid] = round2(new_credits.get(credit_mid, 0) + remaining_family)
                allocs.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if bl['date'] else '',
                    'member_id': credit_mid,
                    'rule': 'R-41',
                    'item_year': str(year),
                    'item_kind': 'credit',
                    'amount': fmt(remaining_family)
                })
            continue

        # R-42: IBAN
        if sender_iban and sender_iban in members_by_iban:
            mid = members_by_iban[sender_iban]
            allocate_payment(bid, bl, mid, 'R-42', oi_by_member, allocs, new_credits, year)
            continue

        # R-43: Name matching
        name_result = find_name(norm_ref, norm_sender, members_by_norm_name)
        if name_result:
            mid = name_result
            allocate_payment(bid, bl, mid, 'R-43', oi_by_member, allocs, new_credits, year)
            continue

        # R-44: Unmatched
        unmatched.append({
            'booking_id': bid,
            'date': bl['date'].isoformat() if bl['date'] else '',
            'amount': fmt(amount),
            'sender': bl['sender'],
            'reference': bl['reference'],
            'reason': 'no_match'
        })

    return allocs, unmatched, returned_booking_ids, new_credits, donations_list


def allocate_payment(bid, bl, mid, rule, oi_by_member, allocs, new_credits, year=2026):
    """Allocate a payment to a member's open items."""
    amount = bl['amount']
    items = oi_by_member.get(mid, [])
    remaining = amount

    for item in items:
        if remaining <= 0:
            break
        if item['amount_open'] > 0:
            pay = min(remaining, item['amount_open'])
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            allocs.append({
                'booking_id': bid,
                'date': bl['date'].isoformat() if bl['date'] else '',
                'member_id': mid,
                'rule': rule,
                'item_year': str(item['year']),
                'item_kind': item['kind'],
                'amount': fmt(pay)
            })

    if remaining > 0:
        new_credits[mid] = round2(new_credits.get(mid, 0) + remaining)
        allocs.append({
            'booking_id': bid,
            'date': bl['date'].isoformat() if bl['date'] else '',
            'member_id': mid,
            'rule': rule,
            'item_year': str(year),
            'item_kind': 'credit',
            'amount': fmt(remaining)
        })


def allocate_multiple(bid, bl, member_ids, oi_by_member, allocs, new_credits):
    """R-45: Allocate to multiple members."""
    amount = bl['amount']
    remaining = amount

    for mid in member_ids:
        if remaining <= 0:
            break
        items = oi_by_member.get(mid, [])
        for item in items:
            if remaining <= 0:
                break
            if item['amount_open'] > 0:
                pay = min(remaining, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
                allocs.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if bl['date'] else '',
                    'member_id': mid,
                    'rule': 'R-45',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': fmt(pay)
                })

    if remaining > 0:
        if member_ids:
            last_mid = member_ids[-1]
            new_credits[last_mid] = round2(new_credits.get(last_mid, 0) + remaining)


def find_family(norm_ref, norm_sender, members_by_norm_last, members, sender_iban, family_members):
    """R-41: Find family payment."""
    family_keywords = ['familie', 'family', 'fam']

    for kw in family_keywords:
        for text in [norm_ref, norm_sender]:
            idx = 0
            while True:
                pos = text.find(kw, idx)
                if pos < 0:
                    break
                rest = text[pos + len(kw):].lstrip()
                words = rest.split()
                if words:
                    last_name = words[0]
                    families_with_name = {}
                    for ln2, mids in members_by_norm_last.items():
                        if ln2 == last_name:
                            for mid in mids:
                                fid = members[mid].get('family_id', '').strip()
                                if fid:
                                    if fid not in families_with_name:
                                        families_with_name[fid] = []
                                    families_with_name[fid].append(mid)

                    if len(families_with_name) == 1:
                        fid = list(families_with_name.keys())[0]
                        return (fid, families_with_name[fid])
                    elif len(families_with_name) > 1:
                        # Try R-42 IBAN disambiguation
                        if sender_iban:
                            for fid, mids in families_with_name.items():
                                for mid in mids:
                                    m_iban = members[mid].get('iban', '').strip().upper().replace(' ', '')
                                    if m_iban == sender_iban:
                                        return (fid, mids)
                        # Try R-43 on sender only
                        # Find exactly one member whose normalized name matches sender
                        norm_words = norm_sender.split()
                        matches = []
                        for norm_full, mids in members_by_norm_name_from_dict(members).items():
                            norm_fw = norm_full.split()
                            for i in range(len(norm_words) - len(norm_fw) + 1):
                                seq = ' '.join(norm_words[i:i + len(norm_fw)])
                                if levenshtein(seq, norm_full) <= 2:
                                    # Check each mid that matches
                                    for mid in mids:
                                        mid_family = members[mid].get('family_id', '').strip()
                                        if mid_family in families_with_name:
                                            if mid not in [m[0] for m in matches]:
                                                matches.append((mid, mid_family))
                                    break
                        # Check if exactly one unique family is found
                        unique_families = set(m[1] for m in matches)
                        if len(unique_families) == 1:
                            fid = list(unique_families)[0]
                            return (fid, families_with_name.get(fid, [m[0] for m in matches]))
                        elif len(unique_families) > 1:
                            # Multiple matches from different families - no disambiguation
                            pass
                idx = pos + 1
    return None


def members_by_norm_name_from_dict(members):
    """Build norm_name -> list of member_ids mapping."""
    result = {}
    for mid, m in members.items():
        norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
        norm_name2 = normalize_text(m.get('last_name', '') + ' ' + m.get('first_name', ''))
        if norm_name:
            if norm_name not in result:
                result[norm_name] = []
            result[norm_name].append(mid)
        if norm_name2:
            if norm_name2 not in result:
                result[norm_name2] = []
            result[norm_name2].append(mid)
    return result


def find_name(norm_ref, norm_sender, members_by_norm_name):
    """R-43: Name matching. Returns member_id only if exactly one member matches."""
    all_matches = set()
    for text in [norm_ref, norm_sender]:
        words = text.split()
        for norm_full, mids in members_by_norm_name.items():
            norm_fw = norm_full.split()
            for i in range(len(words) - len(norm_fw) + 1):
                seq = ' '.join(words[i:i + len(norm_fw)])
                if levenshtein(seq, norm_full) <= 2:
                    for mid in mids:
                        all_matches.add(mid)
                    break
    if len(all_matches) == 1:
        return list(all_matches)[0]
    return None


def reprocess_credits(open_items, credits, year, today):
    """R-47: Use credits after all bank lines."""
    allocs = []

    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    for item in oi_by_member.values():
        item.sort(key=lambda i: (i['year'], item_kind_order(i['kind']), i['date'], i.get('event_id', '')))

    for mid, amt in sorted(credits.items()):
        if amt <= 0:
            continue
        items = oi_by_member.get(mid, [])
        remaining = amt
        for item in items:
            if remaining <= 0:
                break
            if item['amount_open'] > 0:
                pay = min(remaining, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
                allocs.append({
                    'booking_id': '',
                    'date': today.isoformat(),
                    'member_id': mid,
                    'rule': 'R-47',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': fmt(pay)
                })

    return allocs


def process_reminders(members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today):
    """R-60 to R-63: Process reminders."""
    due_date = parse_date(config['due_date'])
    reminder_fees = config.get('reminder_fees', {})
    reminder_blocks_set = set(rb['member_id'] for rb in reminder_blocks)

    collection_date = parse_date(config['collection_date'])
    active_mandate_members = set()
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

        jo = parse_date(members[mid].get('joined', ''))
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

        prev_levels = [int(rp['level']) for rp in reminders_prev if rp['member_id'] == mid and int(rp['year']) == year]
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
    """R-80 to R-82: Direct debit."""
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
    """R-70 to R-72: Events."""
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
                'fee': price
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


def process_bookkeeping(open_items, config, fees, expenses, opening_balances,
                       allocs, unmatched, credit_usage, returned_booking_ids, rem_items, event_items, donations_list, collections):
    """R-51: Bookkeeping."""
    year = config['year']
    today = parse_date(config['today'])
    journal_entries = []
    entry_num = [0]

    def add_entry(date_val, table_num, text, debit, credit, amount):
        entry_num[0] += 1
        journal_entries.append((date_val, table_num, entry_num[0], text, debit, credit, amount))

    # 1. Opening balance
    for ob in opening_balances:
        acct = ob['account']
        bal = float(ob['balance'])
        if bal > 0:
            add_entry(date(year, 1, 1), 1, 'Opening balance', acct, '9100', bal)
        elif bal < 0:
            add_entry(date(year, 1, 1), 1, 'Opening balance', '9100', acct, abs(bal))

    # 2. Fee items
    for item in open_items:
        if item['kind'] == 'fee':
            add_entry(item['date'], 2, f"Fee {item['year']} {item['member_id']}", '1100', '3000', item['amount'])

    # 3. Reminder/return fees
    for item in rem_items:
        if item['kind'] == 'reminder_fee':
            add_entry(item['date'], 3, f"Reminder fee {item['member_id']}", '1100', '3100', item['amount'])

    # 4. Event fees (member)
    for item in event_items:
        if item['kind'] == 'event':
            add_entry(item['date'], 4, f"Event {item.get('event_id', '')} {item['member_id']}", '1100', '3200', item['amount'])

    # 5. Payments that paid items
    for alloc in allocs:
        if alloc.get('booking_id') and alloc.get('item_kind') != 'credit':
            add_entry(parse_date(alloc['date']), 5, f"Payment {alloc['booking_id']}", '1020', '1100', float(alloc['amount']))

    # 6. Credit created
    for alloc in allocs:
        if alloc.get('item_kind') == 'credit':
            add_entry(parse_date(alloc['date']), 6, f"Credit {alloc['booking_id']}", '1020', '2000', float(alloc['amount']))

    # 7. Credit used
    for cu in credit_usage:
        add_entry(date(year, 1, 1), 7, f"Credit used {cu['member_id']}", '2000', '1100', cu['amount'])

    # 8. Unmatched receipts
    for um in unmatched:
        add_entry(parse_date(um['date']), 8, f"Unassigned {um['booking_id']}", '1020', '2100', float(um['amount']))

    # 8b. Donations
    for d in donations_list:
        add_entry(parse_date(d['date']), 8, f"Donation {d['booking_id']}", '1020', '3300', float(d['amount']))

    # 9. Expenses
    for exp in expenses:
        acct = exp['account']
        amt = float(exp['amount'])
        paid_from = exp.get('paid_from', '')
        credit_acct = '1000' if paid_from == 'cash' else '1020'
        add_entry(parse_date(exp['date']), 10, f"Receipt {exp['receipt_id']} {exp.get('text', '')}", acct, credit_acct, amt)

    # Direct debit
    for dd in collections:
        add_entry(today, 9, f"Direct debit {dd['member_id']}", '1020', '1100', float(dd['amount']))

    # Sort by date, then table_num, then entry_num
    journal_entries.sort(key=lambda x: (x[0] or date(year, 1, 1), x[1], x[2]))

    journal_rows = []
    for i, (d, tn, num, text, debit, credit, amount) in enumerate(journal_entries):
        amt = float(amount) if isinstance(amount, str) else amount
        if amt > 0:
            journal_rows.append({
                'entry_id': i + 1,
                'date': d.isoformat() if isinstance(d, date) else str(d),
                'debit': debit,
                'credit': credit,
                'amount': fmt(amt),
                'text': text
            })

    # Trial balance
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

    # Closing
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
        'balances': {k: v for k, v in sorted(balances.items())}
    }

    return journal_rows, trial_balance, closing, acct_totals


def generate_report(members, fees, open_items, acct_totals, config, year, today, donations_list, event_items):
    """F-70: Report."""
    active_members = []
    for mid, m in members.items():
        jo = parse_date(m.get('joined', ''))
        le = parse_date(m.get('left', ''))
        if jo and jo <= today and (le is None or le >= today):
            active_members.append(m)

    members_total = len(active_members)
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for m in active_members:
        fc = compute_fee_class_for_day(m.get('_initial_status', ''), [], m.get('birth_date', ''), today)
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

    fees_collected = 0.0
    for item in open_items:
        if item['kind'] == 'fee' and item['year'] == year:
            fees_collected += item['amount'] - item['amount_open']

    donations_total = round2(acct_totals['3300']['credit'] - acct_totals['3300']['debit']) if '3300' in acct_totals else 0.0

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


def generate_letters(members, open_items, reminders, config, year, today):
    """F-41: Generate reminder letters."""
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    for items in oi_by_member.values():
        items.sort(key=lambda i: (i['year'], item_kind_order(i['kind']), i['date'], i.get('event_id', '')))

    letters = []
    for rem in reminders:
        mid = rem['member_id']
        m = members.get(mid, {})
        fn = m.get('first_name', '')
        ln = m.get('last_name', '')
        street = m.get('street', '')
        zip_code = m.get('zip', '')
        city = m.get('city', '')

        items = oi_by_member.get(mid, [])

        letter_lines = [
            f"{fn} {ln}",
            f"{street}",
            f"{zip_code} {city}",
            "",
            f"Reminder {rem['level']} for the membership fee {rem['year']}",
            "",
            f"Dear {fn} {ln},",
            "",
            "according to our records the following amounts are still open:",
        ]

        for item in items:
            if item['amount_open'] > 0:
                letter_lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")

        if rem['fee'] > 0:
            letter_lines.append(f"  {rem['year']} reminder_fee {fmt(rem['fee'])}")

        letter_lines.append("")
        letter_lines.append(f"Total: {fmt(rem['open_amount'] + rem['fee'])}")
        letter_lines.append("")

        if rem['level'] == 1:
            letter_lines.append("Please pay within 30 days.")
        elif rem['level'] == 2:
            letter_lines.append("Please pay within 14 days.")
        elif rem['level'] == 3:
            letter_lines.append("This is our final notice. Please pay within 10 days.")

        letter_lines.append("")
        letter_lines.append("SC Example, treasurer")
        letter_lines.append("")

        letter_text = '\n'.join(letter_lines)
        letters.append((mid, letter_text))

    return letters


def find_dups(members):
    """R-12: Find duplicates."""
    dups = []
    mids = sorted(members.keys())
    for i in range(len(mids)):
        for j in range(i + 1, len(mids)):
            a, b = mids[i], mids[j]
            m_a, m_b = members[a], members[b]
            reason = None

            # Check email
            ea = (m_a.get('email') or '').strip().lower()
            eb = (m_b.get('email') or '').strip().lower()
            if ea and ea == eb:
                reason = 'email'

            if not reason:
                # Check name_birth
                na = normalize_text(m_a.get('first_name', '') + ' ' + m_a.get('last_name', ''))
                nb = normalize_text(m_b.get('first_name', '') + ' ' + m_b.get('last_name', ''))
                ba = m_a.get('birth_date', '')
                bb = m_b.get('birth_date', '')
                if ba and ba == bb and levenshtein(na, nb) <= 2:
                    reason = 'name_birth'

            if reason:
                dups.append({'member_id_a': a, 'member_id_b': b, 'reason': reason})

    dups.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))
    return dups


def generate_pain008(output_dir, dd_txs, config, year):
    """F-50: Generate pain.008 XML."""
    if not dd_txs:
        return

    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']
    today = parse_date(config['today'])

    frst = [t for t in dd_txs if t['seq_type'] == 'FRST']
    rcur = [t for t in dd_txs if t['seq_type'] == 'RCUR']

    total_amount = sum(t['amount'] for t in dd_txs)

    root = ET.Element('Document')

    grp_hdr = ET.SubElement(root, 'GrpHdr')
    ET.SubElement(grp_hdr, 'MsgId').text = f"DD-{year}-{collection_date.isoformat()}"
    ET.SubElement(grp_hdr, 'CreDtTm').text = f"{today.isoformat()}T00:00:00"
    ET.SubElement(grp_hdr, 'NbOfTxs').text = str(len(dd_txs))
    ET.SubElement(grp_hdr, 'CtrlSum').text = fmt(total_amount)

    for seq_type, txs in [('FRST', frst), ('RCUR', rcur)]:
        if not txs:
            continue
        txs.sort(key=lambda t: t['member_id'])

        pmt_inf = ET.SubElement(root, 'PmtInf')
        ET.SubElement(pmt_inf, 'PmtInfId').text = f"DD-{year}-{seq_type}"
        ET.SubElement(pmt_inf, 'PmtMtd').text = 'DD'
        pmt_tp_inf = ET.SubElement(pmt_inf, 'PmtTpInf')
        ET.SubElement(pmt_tp_inf, 'SvcLvl').text = 'SEPA'
        ET.SubElement(pmt_tp_inf, 'SeqTp').text = seq_type
        ET.SubElement(pmt_inf, 'NbOfTxs').text = str(len(txs))
        ET.SubElement(pmt_inf, 'CtrlSum').text = fmt(sum(t['amount'] for t in txs))
        ET.SubElement(pmt_inf, 'ReqdColltnDt').text = collection_date.isoformat()

        cdtr = ET.SubElement(pmt_inf, 'Cdtr')
        ET.SubElement(cdtr, 'Nm').text = creditor['name']

        cdtr_acct = ET.SubElement(pmt_inf, 'CdtrAcct')
        cdtr_acct_id = ET.SubElement(cdtr_acct, 'Id')
        ET.SubElement(cdtr_acct_id, 'IBAN').text = creditor['iban']

        cdtr_id = ET.SubElement(pmt_inf, 'CdtrAgt')
        cdtr_fin_inst = ET.SubElement(cdtr_id, 'FinInstnId')
        ET.SubElement(cdtr_fin_inst, 'ClrSysMmbId').text = creditor.get('creditor_id', '')

        for t in txs:
            drct_dbt_tx_inf = ET.SubElement(pmt_inf, 'DrctDbtTxInf')
            ET.SubElement(drct_dbt_tx_inf, 'InstdAmt', Ccy='CHF').text = fmt(t['amount'])

            mndt = ET.SubElement(drct_dbt_tx_inf, 'Mndrtr')
            ET.SubElement(mndt, 'MndtId').text = t['mandate_id']
            ET.SubElement(mndt, 'DtOfSgntr').text = t['signed']

            dbtr = ET.SubElement(drct_dbt_tx_inf, 'Dbtr')
            ET.SubElement(dbtr, 'Nm').text = f"{t['first_name']} {t['last_name']}"

            dbtr_acct = ET.SubElement(drct_dbt_tx_inf, 'DbtrAgt')
            dbtr_fin_inst = ET.SubElement(dbtr_acct, 'FinInstnId')
            ET.SubElement(dbtr_fin_inst, 'IBAN').text = t['iban']

            ET.SubElement(drct_dbt_tx_inf, 'EndToEndId').text = f"{t['member_id']}-{year}"

    ET.indent(root, space='  ')
    tree = ET.ElementTree(root)
    tree.write(os.path.join(output_dir, 'pain008.xml'), encoding='unicode', xml_declaration=True)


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

    # Step 1: Apply member changes
    members, rejected_changes, audit_lines = apply_member_changes(members_raw, member_changes, today)

    # Build status_changes per member
    status_changes_by_member = defaultdict(list)
    for ch in member_changes:
        fld = ch.get('field', '')
        cd = parse_date(ch.get('date', ''))
        if fld == 'status' and cd and cd <= today:
            status_changes_by_member[ch.get('member_id', '')].append({
                'date': cd,
                'new_value': ch.get('new_value', '').strip()
            })

    for mid in status_changes_by_member:
        status_changes_by_member[mid].sort(key=lambda s: s['date'])

    # Step 2: Compute fees
    fees = compute_fees(members, config, discounts, year, status_changes_by_member)

    # Step 3: Create open items from previous year and fees
    open_items = create_open_items(open_items_prev, fees, year)

    # Step 3b: Process events early
    event_participants, events_summary, event_items = process_events(
        events, registrations, members, year, today)
    for ei in event_items:
        open_items.append(ei)

    # Step 4: Apply previous credits (R-47)
    credit_usage, prev_credits, credit_allocs = apply_credits_to_open_items(open_items, credits_prev, year)

    # Step 5: Process bank lines
    bank_lines = process_bank_lines(input_dir)

    # Step 6: Process matching
    allocs, unmatched, returned_booking_ids, new_credits, donations_list = process_matching(
        bank_lines, open_items, members, config, year, today)
    # Merge previous credits with new credits
    for mid, amt in prev_credits.items():
        new_credits[mid] = round2(new_credits.get(mid, 0) + amt)
    # Add credit allocations from previous credits
    allocs.extend(credit_allocs)

    # Step 7: Process reminders
    reminders, rem_items = process_reminders(
        members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today)

    # Add reminder fee items
    for item in rem_items:
        open_items.append(item)

    # Step 8: Process direct debit
    collections, dd_txs = process_direct_debit(
        members, mandates, collections_prev, open_items, config, year, today, returned_booking_ids)

    # Step 9: Re-process credits (R-47 after bank lines)
    post_credit_allocs = reprocess_credits(open_items, new_credits, year, today)
    allocs.extend(post_credit_allocs)

    # Step 11: Generate letters
    letters = generate_letters(members, open_items, reminders, config, year, today)

    # Step 12: Bookkeeping
    journal, trial_balance, closing, acct_totals = process_bookkeeping(
        open_items, config, fees, expenses, opening_balances,
        allocs, unmatched, credit_usage, returned_booking_ids, rem_items, event_items, donations_list, collections)

    # Step 13: Report
    report = generate_report(members, fees, open_items, acct_totals, config, year, today, donations_list, event_items)

    # Step 14: Privacy
    credits_after_run = new_credits
    privacy_log, privacy_files, deleted_members = process_privacy(
        privacy_requests, members, audit_lines, open_items, year, today)

    # Add deletions to audit
    for mid in deleted_members:
        req_date = ''
        rid = ''
        for req in privacy_requests:
            if req.get('member_id') == mid and req.get('type') == 'delete':
                req_date = req.get('date', '')
                rid = req.get('request_id', '')
                break
        if rid:
            audit_lines.append({
                'date': req_date,
                'change_id': rid,
                'member_id': mid,
                'field': '*',
                'old_value': '',
                'new_value': 'deleted'
            })

    # Write all outputs
    os.makedirs(os.path.join(output_dir, 'letters'), exist_ok=True)
    duplicates = find_dups(members)
    write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees, reminders,
                     open_items, unmatched, allocs, credit_usage, rem_items, letters,
                     journal, trial_balance, closing, collections, dd_txs,
                     event_participants, events_summary, report, privacy_log,
                     deleted_members, config, year, today, donations_list, credits_after_run)


def process_privacy(privacy_requests, members, audit_lines, open_items, year, today):
    """R-90, R-91: Privacy."""
    pr_sorted = sorted(privacy_requests, key=lambda r: (r.get('date', ''), r.get('request_id', '')))
    privacy_log = []
    privacy_files = []
    deleted_members = set()

    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)

    credits_by_member = defaultdict(float)

    for req in pr_sorted:
        rid = req.get('request_id', '')
        rdate = parse_date(req.get('date', ''))
        mid = req.get('member_id', '')
        rtype = req.get('type', '')

        if mid not in members:
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'unknown_member'})
            continue

        if mid in deleted_members:
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'deleted'})
            continue

        if rtype == 'delete':
            m = members[mid]
            le = parse_date(m.get('left', ''))
            has_open = any(i['amount_open'] > 0 for i in oi_by_member.get(mid, []))
            has_credit = credits_by_member.get(mid, 0) > 0

            if le is not None and le <= rdate and not has_open and not has_credit:
                deleted_members.add(mid)
                privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'done'})
            else:
                if le is None or le > rdate:
                    privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'refused_member_active'})
                else:
                    privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'refused_open_items'})
        elif rtype == 'access':
            privacy_log.append({'request_id': rid, 'date': req.get('date', ''), 'member_id': mid, 'type': rtype, 'result': 'done'})

    return privacy_log, privacy_files, deleted_members


def write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees, reminders,
                     open_items, unmatched, allocs, credit_usage, rem_items, letters,
                     journal, trial_balance, closing, collections, dd_txs,
                     event_participants, events_summary, report, privacy_log,
                     deleted_members, config, year, today, donations_list, credits_after_run):
    """Write all output files."""

    # F-01: members_current.csv
    members_output = []
    for mid in sorted(members.keys()):
        m = members[mid]
        row = {
            'member_id': mid,
            'first_name': m.get('first_name', ''),
            'last_name': m.get('last_name', ''),
            'birth_date': m.get('birth_date', ''),
            'street': m.get('street', ''),
            'zip': m.get('zip', ''),
            'city': m.get('city', ''),
            'email': m.get('email', ''),
            'iban': m.get('iban', ''),
            'family_id': m.get('family_id', ''),
            'status': m.get('status', ''),
            'joined': m.get('joined', ''),
            'left': m.get('left', '')
        }
        if mid in deleted_members:
            row['first_name'] = 'deleted'
            row['last_name'] = ''
            row['street'] = ''
            row['zip'] = ''
            row['city'] = ''
            row['email'] = ''
            row['iban'] = ''
        members_output.append(row)
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_output,
                   ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'])

    # F-02: duplicates.csv
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates,
                   ['member_id_a', 'member_id_b', 'reason'])

    # F-03: rejected_changes.csv
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                   ['change_id', 'member_id', 'field', 'reason'])

    # F-04: audit.csv
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_lines,
                   ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    # F-10: fees.csv
    fees_output = []
    for f in fees:
        fees_output.append({
            'member_id': f['member_id'],
            'year': str(f['year']),
            'class_h1': f['class_h1'],
            'class_h2': f['class_h2'],
            'fee_h1': fmt(f['fee_h1']),
            'fee_h2': fmt(f['fee_h2']),
            'discount': fmt(f['discount']),
            'family_reduction': fmt(f['family_reduction']),
            'fee': fmt(f['fee'])
        })
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_output,
                   ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])

    # F-20: allocations.csv
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), allocs,
                   ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    # F-21: unmatched.csv
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched,
                   ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    # F-22: credits.csv
    credits_output = []
    for mid, amt in sorted(credits_after_run.items()):
        if amt > 0:
            credits_output.append({'member_id': mid, 'amount': fmt(amt)})
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_output,
                   ['member_id', 'amount'])

    # F-23: owed.csv
    oi_by_member = defaultdict(list)
    for item in open_items:
        oi_by_member[item['member_id']].append(item)
    owed_output = []
    for mid in sorted(oi_by_member.keys()):
        total = sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0)
        if total > 0:
            owed_output.append({'member_id': mid, 'amount': fmt(total)})
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_output,
                   ['member_id', 'amount'])

    # F-24: open_items.csv
    open_items_output = []
    for mid in sorted(oi_by_member.keys()):
        for item in oi_by_member[mid]:
            if item['amount_open'] > 0:
                open_items_output.append({
                    'member_id': mid,
                    'year': str(item['year']),
                    'kind': item['kind'],
                    'date': item['date'].isoformat() if isinstance(item['date'], date) else str(item['date']),
                    'amount_original': fmt(item['amount']),
                    'amount_open': fmt(item['amount_open'])
                })
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_output,
                   ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    # F-40: reminders.csv
    write_csv_file(os.path.join(output_dir, 'reminders.csv'),
                   [{'member_id': r['member_id'], 'year': str(r['year']), 'level': str(r['level']),
                     'open_amount': fmt(r['open_amount']), 'fee': fmt(r['fee'])} for r in reminders],
                   ['member_id', 'year', 'level', 'open_amount', 'fee'])

    # F-41: letters
    for mid, text in letters:
        write_text_file(os.path.join(output_dir, 'letters', f'{mid}.txt'), text)

    # F-30: journal.csv
    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal,
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    # F-31: trial_balance.csv
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                   ['account', 'debit', 'credit', 'balance'])

    # F-32: closing.json
    write_json_file(os.path.join(output_dir, 'closing.json'), closing)

    # F-50: pain008.xml
    generate_pain008(output_dir, dd_txs, config, year)

    # F-51: collections.csv
    write_csv_file(os.path.join(output_dir, 'collections.csv'),
                   [{'mandate_id': c['mandate_id'], 'member_id': c['member_id'],
                     'sequence': c['sequence'], 'amount': c['amount']} for c in collections],
                   ['mandate_id', 'member_id', 'sequence', 'amount'])

    # F-60: event_participants.csv
    ep_output = []
    for ep in event_participants:
        ep_output.append({
            'event_id': ep['event_id'],
            'reg_id': ep['reg_id'],
            'member_id': ep['member_id'],
            'guest_name': ep['guest_name'],
            'status': ep['status'],
            'fee': fmt(ep['fee'])
        })
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), ep_output,
                   ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    # F-61: events_summary.csv
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                   ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'])

    # F-70: report.json
    write_json_file(os.path.join(output_dir, 'report.json'), report)

    # F-25: donations.csv
    write_csv_file(os.path.join(output_dir, 'donations.csv'), donations_list,
                   ['booking_id', 'date', 'amount', 'sender'])

    # Privacy
    os.makedirs(os.path.join(output_dir, 'privacy'), exist_ok=True)
    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                   ['request_id', 'date', 'member_id', 'type', 'result'])


if __name__ == '__main__':
    main()
