#!/usr/bin/env python3
import sys, os, csv, json, re, math
from collections import defaultdict
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET
import unicodedata
from http.server import HTTPServer, BaseHTTPRequestHandler
import tempfile

def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{val:.2f}"

def parse_date(s):
    if not s or s.strip() == "":
        return None
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except:
        return None

def parse_datetime(s):
    if not s or s.strip() == "":
        return None
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%S")
    except:
        return None

def normalize_text(text):
    if not text:
        return ""
    t = text.lower()
    t = t.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = re.sub(r'[^a-z]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j+1]+1, curr_row[j]+1, prev_row[j]+(c1!=c2)))
        prev_row = curr_row
    return prev_row[-1]

def read_csv_file(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

def write_text_file(path, text):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def read_camt(path):
    lines_out = []
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        ns_match = re.match(r'\{(.+?)\}', root.tag)
        ns = ns_match.group(1) if ns_match else ''
        def find(elem, tag):
            if ns:
                return elem.find(f'{{{ns}}}{tag}')
            return elem.find(tag)
        def findtext(elem, tag, default=''):
            el = find(elem, tag)
            return el.text if el is not None and el.text else default
        for ntry in root.findall(f'{{{ns}}}Ntry'):
            booking_id = findtext(ntry, 'AcctSvcrRef') or findtext(ntry, 'NtryRef')
            bookg_dt = find(ntry, f'{{{ns}}}BookgDt')
            dt_elem = find(bookg_dt, 'Dt') if bookg_dt is not None else None
            booking_date = dt_elem.text if dt_elem is not None and dt_elem.text else ''
            amt_elem = find(ntry, f'{{{ns}}}Amt')
            amount = float(findtext(amt_elem, '.')) if amt_elem is not None else 0.0
            if findtext(ntry, 'CdtDbtInd', 'CRDT') == 'DBIT':
                amount = -amount
            is_return = False
            rvsl = find(ntry, f'{{{ns}}}RvslInd')
            if rvsl is not None and rvsl.text and rvsl.text.lower() == 'true':
                is_return = True
            sender = ''
            sender_iban = ''
            reference = ''
            txdtls = find(ntry, f'{{{ns}}}NtryDtls')
            if txdtls is not None:
                txdtls_inner = find(txdtls, f'{{{ns}}}TxDtls')
                if txdtls_inner is not None:
                    rlted_prties = find(txdtls_inner, f'{{{ns}}}RltdPties')
                    if rlted_prties is not None:
                        dbtr = find(rlted_prties, f'{{{ns}}}Dbtr')
                        if dbtr is not None:
                            nm = find(dbtr, f'{{{ns}}}Nm')
                            if nm is None:
                                pty = find(dbtr, f'{{{ns}}}Pty')
                                if pty is not None:
                                    nm = find(pty, f'{{{ns}}}Nm')
                            if nm is not None:
                                sender = nm.text
                    rmt_inf = find(txdtls_inner, f'{{{ns}}}RmtInf')
                    if rmt_inf is not None:
                        ustrd_list = []
                        for ustrd in rmt_inf.findall(f'{{{ns}}}Ustrd'):
                            if ustrd.text:
                                ustrd_list.append(ustrd.text)
                        reference = ' '.join(ustrd_list) if ustrd_list else ''
            lines_out.append({
                'booking_id': booking_id,
                'date': parse_date(booking_date) if booking_date else date.min,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'is_return': is_return,
            })
    except Exception as e:
        print(f"Error parsing CAMT file {path}: {e}", file=sys.stderr)
    return lines_out

def get_status_at_date(member, target_date, member_changes_map):
    original_status = member.get('_original_status', member.get('status', 'regular'))
    status = original_status
    mid = member['member_id']
    if mid in member_changes_map:
        for ch in member_changes_map[mid]:
            ch_date = parse_date(ch['date'])
            if ch_date is not None and ch_date <= target_date and ch['field'] == 'status':
                if ch['new_value'] and ch['new_value'].strip():
                    status = ch['new_value'].strip()
                else:
                    status = 'regular'
    return status

def get_fee_class_for_date(member, target_date, member_changes_map):
    status = get_status_at_date(member, target_date, member_changes_map)
    birth_date = parse_date(member.get('birth_date', ''))
    if status == 'honorary':
        return 'honorary'
    if status == 'passive':
        return 'passive'
    if birth_date:
        try:
            bday_18 = date(birth_date.year + 18, birth_date.month, birth_date.day)
        except ValueError:
            bday_18 = date(birth_date.year + 18, 2, 28)
        if target_date < bday_18:
            return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner':
        return 'pensioner'
    if birth_date:
        try:
            bday_65 = date(birth_date.year + 65, birth_date.month, birth_date.day)
        except ValueError:
            bday_65 = date(birth_date.year + 65, 2, 28)
        if target_date >= bday_65:
            return 'pensioner'
    return 'adult'

def extract_member_ids_in_reference(ref):
    member_ids = []
    for m in re.finditer(r'm[- ]?\d{4}', ref, re.IGNORECASE):
        start = m.start()
        end = m.end()
        before_ok = (start == 0 or not ref[start-1].isalnum())
        after_ok = (end == len(ref) or not ref[end].isalnum())
        if before_ok and after_ok:
            raw = m.group(0)
            digits = re.findall(r'\d+', raw)
            if digits:
                member_id = 'M' + digits[0].zfill(4)
                member_ids.append(member_id)
    seen = set()
    result = []
    for mid in member_ids:
        if mid not in seen:
            seen.add(mid)
            result.append(mid)
    return result

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_dir> <output_dir> [serve <port>]", file=sys.stderr)
        sys.exit(1)

    input_dir = sys.argv[1]
    mode = 'batch'
    port = None
    output_dir = None
    if len(sys.argv) >= 3 and sys.argv[2] == 'serve':
        mode = 'serve'
        port = int(sys.argv[3])
        output_dir = tempfile.mkdtemp()
    elif len(sys.argv) >= 3:
        output_dir = sys.argv[2]
    else:
        print("Usage: python main.py <input_dir> <output_dir> [serve <port>]", file=sys.stderr)
        sys.exit(1)

    os.makedirs(output_dir, exist_ok=True)

    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    with open(config_path, encoding='utf-8') as f:
        config = json.load(f)

    year = config['year']
    today_str = config['today']
    today = parse_date(today_str)
    fees_config = config['fees']
    family_cap = config['family_cap']
    due_date = parse_date(config['due_date'])
    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']
    return_fee_amount = config.get('return_fee', 5)
    reminder_fees_int = {int(k): float(v) for k, v in config.get('reminder_fees', {'1': 0, '2': 10, '3': 20}).items()}

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    member_changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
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

    # ========== STEP 3: Apply member changes ========== 
    members_current = []
    for m in members_raw:
        m_copy = dict(m)
        m_copy['_original_status'] = m.get('status', 'regular')
        members_current.append(m_copy)

    member_by_id = {m['member_id']: m for m in members_current}

    # Build changes map
    member_changes_map = defaultdict(list)
    for c in member_changes_raw:
        member_changes_map[c['member_id']].append(c)

    # Sort changes by date, then change_id
    for mid in member_changes_map:
        member_changes_map[mid].sort(key=lambda c: (parse_date(c['date']) or date.min, c['change_id']))

    audit_entries = []
    rejected_changes = []

    for mid in sorted(member_changes_map.keys()):
        for ch in member_changes_map[mid]:
            ch_date = parse_date(ch['date'])
            if ch_date is None or ch_date > today:
                continue

            if mid not in member_by_id:
                rejected_changes.append({
                    'change_id': ch['change_id'],
                    'member_id': mid,
                    'field': ch['field'],
                    'reason': 'unknown_member'
                })
                continue

            m = member_by_id[mid]
            field = ch['field']
            new_value = ch.get('new_value', '')

            if field == 'member_id':
                rejected_changes.append({
                    'change_id': ch['change_id'],
                    'member_id': mid,
                    'field': field,
                    'reason': 'unknown_field'
                })
                continue

            if field not in ['status', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'joined', 'left']:
                rejected_changes.append({
                    'change_id': ch['change_id'],
                    'member_id': mid,
                    'field': field,
                    'reason': 'unknown_field'
                })
                continue

            old_value = m.get(field, '')
            if field == 'status':
                if new_value and new_value.strip():
                    m['status'] = new_value.strip()
                else:
                    m['status'] = 'regular'
            elif field == 'left':
                m['left'] = new_value if new_value else ''
            else:
                m[field] = new_value

            audit_entries.append({
                'date': ch['date'],
                'change_id': ch['change_id'],
                'member_id': mid,
                'field': field,
                'old_value': old_value if old_value else '',
                'new_value': new_value if new_value else ''
            })

    # ========== Step 4: Compute fees ========== 
    family_id_to_members = defaultdict(list)
    for m in members_current:
        fid = m.get('family_id', '')
        if fid:
            family_id_to_members[fid].append(m)

    discounts_map = {}
    for d in discounts_raw:
        key = (d['member_id'], str(year))
        discounts_map[key] = float(d['percent'])

    open_items = {}  # key: (member_id, year, kind, date, event_id_or_empty)

    def add_item(member_id, item_year, kind, item_date, amount, event_id='', reg_id=''):
        key = (member_id, item_year, kind, item_date, event_id, reg_id)
        if key in open_items:
            open_items[key]['amount_original'] = round2(open_items[key]['amount_original'] + amount)
            open_items[key]['amount_open'] = round2(open_items[key]['amount_open'] + amount)
        else:
            open_items[key] = {
                'member_id': member_id,
                'year': item_year,
                'kind': kind,
                'date': item_date,
                'amount_original': amount,
                'amount_open': amount,
                'event_id': event_id,
                'reg_id': reg_id
            }

    fees_rows = []
    member_fees = {}

    for m in members_current:
        mid = m['member_id']
        birth_date = parse_date(m.get('birth_date', ''))
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))

        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)

        owes_h1 = False
        owes_h2 = False

        if joined:
            if joined <= h1_end:
                owes_h1 = True
            if joined <= h2_end:
                owes_h2 = True
        else:
            owes_h1 = True
            owes_h2 = True

        if left:
            if left < h1_start:
                owes_h1 = False
            if left < h2_start:
                owes_h2 = False

        if not owes_h1 and not owes_h2:
            continue

        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        if owes_h1:
            first_active_h1 = max(joined, h1_start) if joined else h1_start
            class_h1 = get_fee_class_for_date(m, first_active_h1, member_changes_map)
            annual_fee = fees_config.get(class_h1, 0)
            fee_h1 = round2(annual_fee / 2)

        if owes_h2:
            first_active_h2 = max(joined, h2_start) if joined else h2_start
            class_h2 = get_fee_class_for_date(m, first_active_h2, member_changes_map)
            annual_fee = fees_config.get(class_h2, 0)
            fee_h2 = round2(annual_fee / 2)

        total_fee = round2(fee_h1 + fee_h2)

        discount = 0.0
        key = (mid, str(year))
        if key in discounts_map:
            discount = round2(total_fee * discounts_map[key] / 100)

        member_fees[mid] = {'fee_h1': fee_h1, 'fee_h2': fee_h2, 'total_fee': total_fee, 'discount': discount}

    # Apply family cap
    family_reductions = defaultdict(list)
    for fid, members in family_id_to_members.items():
        if not fid:
            continue
        family_total = 0.0
        family_fee_details = []
        for m in members:
            mid = m['member_id']
            if mid in member_fees:
                mf = member_fees[mid]
                member_total = mf['total_fee'] - mf['discount']
                if member_total > 0:
                    family_total += member_total
                    family_fee_details.append((mid, member_total, m.get('birth_date', '')))

        if family_total > family_cap:
            family_fee_details.sort(key=lambda x: (x[2] or '', x[0]))
            family_fee_details.reverse()

            remaining_reduction = round2(family_total - family_cap)
            for mid, member_fee, _ in family_fee_details:
                if remaining_reduction <= 0:
                    break
                mf = member_fees[mid]
                member_total = mf['total_fee'] - mf['discount']
                reduc = round2(min(remaining_reduction, member_fee))
                reduc = round2(min(reduc, member_total))
                family_reductions[mid].append(reduc)
                remaining_reduction = round2(remaining_reduction - reduc)

    for m in members_current:
        mid = m['member_id']
        if mid not in member_fees:
            continue

        mf = member_fees[mid]
        family_red = sum(family_reductions.get(mid, []))
        fee = round2(mf['total_fee'] - mf['discount'] - family_red)

        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)

        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))

        owes_h1 = False
        owes_h2 = False
        if joined:
            if joined <= h1_end:
                owes_h1 = True
            if joined <= h2_end:
                owes_h2 = True
        else:
            owes_h1 = True
            owes_h2 = True
        if left:
            if left < h1_start:
                owes_h1 = False
            if left < h2_start:
                owes_h2 = False

        if owes_h1:
            first_active_h1 = max(joined, h1_start) if joined else h1_start
            class_h1 = get_fee_class_for_date(m, first_active_h1, member_changes_map)
            fee_h1 = round2(fees_config.get(class_h1, 0) / 2)

        if owes_h2:
            first_active_h2 = max(joined, h2_start) if joined else h2_start
            class_h2 = get_fee_class_for_date(m, first_active_h2, member_changes_map)
            fee_h2 = round2(fees_config.get(class_h2, 0) / 2)

        fees_rows.append({
            'member_id': mid,
            'year': str(year),
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fmt(fee_h1),
            'fee_h2': fmt(fee_h2),
            'discount': fmt(mf['discount']),
            'family_reduction': fmt(family_red),
            'fee': fmt(fee)
        })

    fees_rows.sort(key=lambda x: x['member_id'])

    # ========== Step 5: Create open items ========== 
    for oi in open_items_prev_raw:
        mid = oi['member_id']
        item_year = int(oi['year'])
        kind = oi['kind']
        amount = float(oi['amount'])
        item_date = f"{item_year}-01-01"
        add_item(mid, item_year, kind, item_date, amount)

    for f in fees_rows:
        mid = f['member_id']
        fee = float(f['fee'])
        if fee > 0:
            member_data = member_by_id.get(mid, {})
            joined = parse_date(member_data.get('joined', ''))
            if joined and joined > date(year, 1, 1):
                item_date = joined.isoformat()
            else:
                item_date = f"{year}-01-01"
            add_item(mid, year, 'fee', item_date, fee)

    # ========== Step 10: Events ========== 
    events_map = {}
    for e in events_raw:
        events_map[e['event_id']] = e

    event_participants = []
    events_summary = []

    for event_id, event in events_map.items():
        event_date = parse_date(event['date'])
        capacity = int(event['capacity'])
        fee_member = float(event['fee_member'])
        fee_guest = float(event['fee_guest'])
        deadline = parse_date(event['deadline'])

        regs = []
        for r in registrations_raw:
            if r['event_id'] == event_id:
                regs.append(r)

        def reg_sort_key(r):
            reg_at = r.get('registered_at', '')
            cancelled_at = r.get('cancelled_at', '')
            is_cancel = 1 if cancelled_at and cancelled_at.strip() else 0
            return (reg_at, is_cancel, r['reg_id'])

        regs.sort(key=reg_sort_key)

        places = []
        waitlist = []
        reg_status = {}
        reg_info = {}

        for r in regs:
            reg_id = r['reg_id']
            reg_info[reg_id] = r
            cancelled_at = r.get('cancelled_at', '')

            if cancelled_at and cancelled_at.strip():
                cancel_date = parse_datetime(cancelled_at)
                if cancel_date and cancel_date.date() <= today:
                    if reg_id in waitlist:
                        waitlist.remove(reg_id)
                        reg_status[reg_id] = ('cancelled', 0.0)
                    elif reg_id in places:
                        places.remove(reg_id)
                        if deadline and cancel_date.date() > deadline:
                            reg_status[reg_id] = ('cancelled_late', 0.0)
                        else:
                            reg_status[reg_id] = ('cancelled', 0.0)
                        if waitlist:
                            first_wait = waitlist.pop(0)
                            places.append(first_wait)
                            reg_status[first_wait] = ('place', reg_status.get(first_wait, ('waitlist', 0.0))[1])
                    else:
                        reg_status[reg_id] = ('cancelled', 0.0)
            else:
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_status[reg_id] = ('place', 0.0)
                else:
                    waitlist.append(reg_id)
                    reg_status[reg_id] = ('waitlist', 0.0)

        income_members = 0.0
        income_guests = 0.0

        for reg_id in list(places) + list(waitlist):
            r = reg_info[reg_id]
            member_id = r.get('member_id', '')
            guest_name = r.get('guest_name', '')
            status = reg_status[reg_id][0]

            if status in ('place', 'cancelled_late'):
                if member_id and member_id in member_by_id:
                    m = member_by_id[member_id]
                    birth_date = parse_date(m.get('birth_date', ''))
                    status_m = get_fee_class_for_date(m, event_date, member_changes_map) if event_date else 'adult'
                    price = 0.0
                    if birth_date and event_date and (event_date - birth_date).days < 12 * 365:
                        price = 0.0
                    elif status_m == 'honorary':
                        price = fee_member
                    else:
                        price = fee_member
                    reg_status[reg_id] = (status, price)
                    income_members += price
                    if price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id, reg_id)
                elif guest_name:
                    guest_birth = r.get('guest_birth_date', '')
                    price = fee_guest
                    if guest_birth:
                        gb = parse_date(guest_birth)
                        if gb and event_date and (event_date - gb).days < 12 * 365:
                            price = 0.0
                    reg_status[reg_id] = (status, price)
                    income_guests += price
            elif status == 'waitlist':
                reg_status[reg_id] = ('waitlist', 0.0)

        for reg_id in sorted(reg_info.keys(), key=lambda rid: (reg_info[rid].get('registered_at', ''), rid)):
            r = reg_info[reg_id]
            status, price = reg_status.get(reg_id, ('waitlist', 0.0))
            member_id = r.get('member_id', '')
            guest_name = r.get('guest_name', '')
            event_participants.append({
                'event_id': event_id,
                'reg_id': reg_id,
                'member_id': member_id,
                'guest_name': guest_name,
                'status': status,
                'fee': fmt(price),
                'registered_at': r.get('registered_at', ''),
            })

        places_taken = len(places)
        waitlist_count = len(waitlist)
        events_summary.append({
            'event_id': event_id,
            'name': event['name'],
            'date': event['date'],
            'capacity': event['capacity'],
            'places_taken': str(places_taken),
            'waitlist': str(waitlist_count),
            'income_members': fmt(income_members),
            'income_guests': fmt(income_guests),
        })

    event_participants.sort(key=lambda x: (x['event_id'], x.get('registered_at', ''), x['reg_id']))
    events_summary.sort(key=lambda x: x['event_id'])

    def sort_key_for_oi(item):
        kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
        return (item['year'], kind_order.get(item['kind'], 99), item['date'], item.get('event_id', ''), item.get('reg_id', ''))

    items_by_member = defaultdict(list)
    for key, item in open_items.items():
        items_by_member[item['member_id']].append((key, item))
    for mid in items_by_member:
        items_by_member[mid].sort(key=lambda x: sort_key_for_oi(x[1]))

    def get_sorted_open_items(mid):
        return items_by_member.get(mid, [])

    # ========== Step 5: Use previous credits (R-47) before bank lines ========== 
    credits_prev = {}
    for c in credits_prev_raw:
        credits_prev[c['member_id']] = float(c['amount'])

    allocations_out = []
    for mid in sorted(credits_prev.keys()):
        credit_amt = credits_prev[mid]
        if credit_amt <= 0:
            continue
        oi_list = get_sorted_open_items(mid)
        remaining = credit_amt
        for key, item in oi_list:
            if remaining <= 0:
                break
            pay = round2(min(remaining, item["amount_open"]))
            if pay <= 0:
                continue
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            allocations_out.append({
                "booking_id": "", "date": f"{year}-01-01",
                "member_id": mid, "rule": "R-47",
                "item_year": item["year"], "item_kind": item["kind"],
                "amount": fmt(pay),
            })
        credits_prev[mid] = remaining if remaining > 0 else 0

    # ========== Step 6: Process bank lines ========== 
    bank_lines_raw = []
    for fname in sorted(os.listdir(input_dir)):
        if fname.startswith('bank_') and fname.endswith('.csv'):
            bank_lines_raw.extend(read_csv_file(os.path.join(input_dir, fname)))

    camt_lines_raw = []
    for fname in sorted(os.listdir(input_dir)):
        if fname.startswith('camt_') and fname.endswith('.xml'):
            camt_lines_raw.extend(read_camt(os.path.join(input_dir, fname)))

    bank_lines_map = {}
    for bl in bank_lines_raw:
        bid = bl['booking_id']
        if bid not in bank_lines_map:
            bank_lines_map[bid] = bl

    for cl in camt_lines_raw:
        bid = cl['booking_id']
        if bid:
            bank_lines_map[bid] = cl

    bank_lines = sorted(bank_lines_map.values(), key=lambda x: (x['date'], x['booking_id']))

    unmatched_out = []
    returned_bookings = {}
    donations_out = []

    def match_reference(reference, sender, sender_iban, members_list, family_id_to_members):
        ref_norm = normalize_text(reference)
        sender_norm = normalize_text(sender) if sender else ''

        member_ids_in_ref = extract_member_ids_in_reference(reference)
        if len(member_ids_in_ref) == 1:
            return (member_ids_in_ref[0], 'R-40')
        elif len(member_ids_in_ref) > 1:
            return (member_ids_in_ref, 'R-45')

        family_words = ['familie', 'family', 'fam']
        matching_families_for_r41 = None

        for word in family_words:
            if word in ref_norm:
                pattern = re.compile(re.escape(word) + r'\s+(\w+)', re.IGNORECASE)
                m = pattern.search(reference)
                if m:
                    last_name_norm = normalize_text(m.group(1))
                    matching_families_for_r41 = set()
                    for m2 in members_list:
                        fid2 = m2.get('family_id', '')
                        if fid2:
                            ln2_norm = normalize_text(m2.get('last_name', ''))
                            if ln2_norm == last_name_norm:
                                matching_families_for_r41.add(fid2)
                    if len(matching_families_for_r41) == 1:
                        return (list(matching_families_for_r41)[0], 'R-41')
                    break

        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # Try IBAN first
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
            # R-43 applied to the sender only
            if sender:
                sender_norm = normalize_text(sender)
                sender_words = sender_norm.split()
                r43_matches = []
                for m2 in members_list:
                    fname = normalize_text(m2.get('first_name', ''))
                    lname = normalize_text(m2.get('last_name', ''))
                    if fname and lname:
                        n1 = f"{fname} {lname}".strip()
                        n2 = f"{lname} {fname}".strip()
                        for name_str in [n1, n2]:
                            name_words = name_str.split()
                            if len(name_words) == 0 or len(name_words) > len(sender_words):
                                continue
                            for i in range(len(sender_words) - len(name_words) + 1):
                                seq = ' '.join(sender_words[i:i+len(name_words)])
                                if levenshtein(name_str, seq) <= 2:
                                    if m2['member_id'] not in [x[0] for x in r43_matches]:
                                        r43_matches.append((m2['member_id'], name_str))
                                    break
                if len(r43_matches) == 1:
                    found_mid = r43_matches[0][0]
                    found_member = member_by_id.get(found_mid)
                    if found_member and found_member.get('family_id') in matching_families_for_r41:
                        return (found_member['family_id'], 'R-41')
            return (None, 'no_match')

        if sender:
            sender_norm = normalize_text(sender)
            for word in family_words:
                if word in sender_norm:
                    pattern = re.compile(re.escape(word) + r'\s+(\w+)', re.IGNORECASE)
                    m = pattern.search(sender)
                    if m:
                        last_name_norm = normalize_text(m.group(1))
                        matching_families = set()
                        for m2 in members_list:
                            fid2 = m2.get('family_id', '')
                            if fid2:
                                ln2_norm = normalize_text(m2.get('last_name', ''))
                                if ln2_norm == last_name_norm:
                                    matching_families.add(fid2)
                        if len(matching_families) == 1:
                            return (list(matching_families)[0], 'R-41')

        if sender_iban:
            for m in members_list:
                if m.get('iban', '') and m['iban'].strip().upper() == sender_iban.strip().upper():
                    return (m['member_id'], 'R-42')

        r43_matches = []
        for text in [sender, reference]:
            if not text:
                continue
            text_norm = normalize_text(text)
            text_words = text_norm.split()
            if len(text_words) == 0:
                continue
            for m in members_list:
                fname = normalize_text(m.get('first_name', ''))
                lname = normalize_text(m.get('last_name', ''))
                if fname and lname:
                    n1 = f"{fname} {lname}".strip()
                    n2 = f"{lname} {fname}".strip()
                    for name_str in [n1, n2]:
                        name_words = name_str.split()
                        if len(name_words) == 0 or len(name_words) > len(text_words):
                            continue
                        for i in range(len(text_words) - len(name_words) + 1):
                            seq = ' '.join(text_words[i:i+len(name_words)])
                            if levenshtein(name_str, seq) <= 2:
                                if m['member_id'] not in [x[0] for x in r43_matches]:
                                    r43_matches.append((m['member_id'], name_str))

        if len(r43_matches) == 1:
            return (r43_matches[0][0], 'R-43')

        return (None, 'no_match')

    def apply_payment(mid, amount, bid, rule, date_str, oi_list):
        remaining = amount
        allocs = []
        for key, item in oi_list:
            if remaining <= 0:
                break
            pay = round2(min(remaining, item['amount_open']))
            if pay <= 0:
                continue
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            alloc = {
                'booking_id': bid,
                'date': date_str,
                'member_id': mid, 'rule': rule,
                'item_year': item['year'], 'item_kind': item['kind'],
                'amount': fmt(pay),
            }
            allocs.append(alloc)
            allocations_out.append(alloc)
        return allocs, remaining

    def reverse_payment(orig_bid, return_bid, return_date):
        allocs_to_reverse = [a for a in allocations_out if a['booking_id'] == orig_bid and a['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45')]
        member_ids_reversed = set()
        for alloc in allocs_to_reverse:
            mid = alloc.get('member_id')
            if mid:
                member_ids_reversed.add(mid)
                for key, item in list(open_items.items()):
                    if item['member_id'] == mid and item['year'] == alloc['item_year'] and item['kind'] == alloc['item_kind']:
                        pay = float(alloc['amount'])
                        item['amount_open'] = round2(item['amount_open'] + pay)
                        break
        for alloc in list(allocations_out):
            if alloc['booking_id'] == orig_bid and alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45'):
                allocations_out.remove(alloc)
        if member_ids_reversed:
            min_mid = min(member_ids_reversed)
            add_item(min_mid, year, 'return_fee', return_date.isoformat(), return_fee_amount)
            allocations_out.append({
                'booking_id': return_bid,
                'date': return_date.isoformat(),
                'member_id': min_mid, 'rule': 'R-48',
                'item_year': year, 'item_kind': 'return_fee',
                'amount': fmt(return_fee_amount),
            })
        return member_ids_reversed

    for bl in bank_lines:
        bid = bl['booking_id']
        amount = float(bl['amount'])

        if bl.get('is_return', False) or amount < 0:
            ref = bl.get('reference', '')
            return_match = re.search(r'RETURN\s+([A-Za-z0-9_]+)', ref, re.IGNORECASE)
            if return_match:
                orig_bid = return_match.group(1)
                if orig_bid not in returned_bookings:
                    unmatched_out.append({
                        'booking_id': bid, 'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'amount': fmt(abs(amount)), 'sender': bl.get('sender', ''),
                        'reference': ref, 'reason': 'unknown_return',
                    })
                    continue
                member_ids_reversed = reverse_payment(orig_bid, bid, bl['date'])
                returned_bookings[orig_bid] = member_ids_reversed
                returned_member_ids.update(member_ids_reversed)
            else:
                if bid in returned_bookings:
                    continue
                matched_orig = None
                for rb_bid in list(returned_bookings.keys()):
                    if rb_bid and rb_bid in ref:
                        matched_orig = rb_bid
                        break
                if matched_orig:
                    member_ids_reversed = reverse_payment(matched_orig, bid, bl['date'])
                else:
                    unmatched_out.append({
                        'booking_id': bid, 'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'amount': fmt(abs(amount)), 'sender': bl.get('sender', ''),
                        'reference': ref, 'reason': 'unknown_return',
                    })
            continue

        date_str = bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date'])

        ref_norm_don = normalize_text(bl.get('reference', ''))
        sender_norm_don = normalize_text(bl.get('sender', ''))
        is_donation = False
        if amount > 0:
            if 'spende' in ref_norm_don or 'donation' in ref_norm_don:
                is_donation = True
            if 'spende' in sender_norm_don or 'donation' in sender_norm_don:
                is_donation = True

        if is_donation:
            donations_out.append({
                'booking_id': bid,
                'date': date_str,
                'amount': fmt(amount),
                'sender': bl.get('sender', ''),
            })
            continue

        result = match_reference(bl.get('reference', ''), bl.get('sender', ''), bl.get('sender_iban', ''), members_current, family_id_to_members)
        matched, rule = result

        if matched is None:
            unmatched_out.append({
                'booking_id': bid,
                'date': date_str,
                'amount': fmt(amount), 'sender': bl.get('sender', ''),
                'reference': bl.get('reference', ''), 'reason': rule,
            })
            continue

        if rule == 'R-45':
            member_ids_list = matched
            remaining = amount
            for idx, mid in enumerate(member_ids_list):
                oi_list = get_sorted_open_items(mid)
                allocs, remaining = apply_payment(mid, remaining, bid, rule, date_str, oi_list)
                if remaining <= 0:
                    break
            if remaining > 0 and member_ids_list:
                last_mid = member_ids_list[-1]
                credits_prev[last_mid] = credits_prev.get(last_mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': date_str,
                    'member_id': last_mid, 'rule': 'R-45',
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = member_ids_list
        elif rule == 'R-41':
            fid = matched
            if fid not in family_id_to_members:
                unmatched_out.append({
                    'booking_id': bid,
                    'date': date_str,
                    'amount': fmt(amount), 'sender': bl.get('sender', ''),
                    'reference': bl.get('reference', ''), 'reason': 'no_match',
                })
                continue
            family_mids = sorted([m["member_id"] for m in family_id_to_members[fid]])
            remaining = amount
            for mid in family_mids:
                oi_list = get_sorted_open_items(mid)
                allocs, remaining = apply_payment(mid, remaining, bid, rule, date_str, oi_list)
                if remaining <= 0:
                    break
            if remaining > 0:
                first_mid = family_mids[0]
                credits_prev[first_mid] = credits_prev.get(first_mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': date_str,
                    'member_id': first_mid, 'rule': 'R-41',
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = family_mids
        else:
            mid = matched
            oi_list = get_sorted_open_items(mid)
            allocs, remaining = apply_payment(mid, amount, bid, rule, date_str, oi_list)
            if remaining > 0:
                credits_prev[mid] = credits_prev.get(mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': date_str,
                    'member_id': mid, 'rule': rule,
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = [mid]

    # ========== Step 7: Use credits again (R-47) after bank lines ==========
    for mid in sorted(credits_prev.keys()):
        credit_amt = credits_prev[mid]
        if credit_amt <= 0:
            continue
        oi_list = get_sorted_open_items(mid)
        remaining = credit_amt
        for key, item in oi_list:
            if remaining <= 0:
                break
            pay = round2(min(remaining, item['amount_open']))
            if pay <= 0:
                continue
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            allocations_out.append({
                'booking_id': '', 'date': f"{year}-01-01",
                'member_id': mid, 'rule': 'R-47',
                'item_year': item['year'], 'item_kind': item['kind'],
                'amount': fmt(pay),
            })
        credits_prev[mid] = remaining if remaining > 0 else 0

    # ========== Step 8: Bookkeeping ==========
    journal_entries = []
    entry_counter = 0

    def add_journal(date_str, debit, credit, amount, text, table_num):
        nonlocal entry_counter
        if amount == 0:
            return
        entry_counter += 1
        journal_entries.append({
            'date': date_str,
            'debit': debit, 'credit': credit,
            'amount': amount, 'text': text,
            'table_num': table_num,
        })

    for ob in opening_balances_raw:
        acct = ob['account']
        bal = float(ob['balance'])
        if bal > 0:
            add_journal(f"{year}-01-01", acct, '9100', bal, 'Opening balance', 1)
        elif bal < 0:
            add_journal(f"{year}-01-01", '9100', acct, abs(bal), 'Opening balance', 1)

    for key, item in open_items.items():
        if item['kind'] == 'fee' and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3000', item['amount_original'], f"Fee {item['year']} {item['member_id']}", 2)

    for key, item in open_items.items():
        if item['kind'] in ('reminder_fee', 'return_fee') and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3100', item['amount_original'],
                       f"{'Reminder' if item['kind'] == 'reminder_fee' else 'Return'} fee {item['member_id']}", 3)

    for key, item in open_items.items():
        if item['kind'] == 'event' and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3200', item['amount_original'], f"Event {item.get('event_id', '').split('_')[0]} {item['member_id']}", 4)

    payment_totals = {}
    for alloc in allocations_out:
        if alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45') and alloc.get('item_kind') != 'credit':
            bid = alloc['booking_id']
            amt = float(alloc['amount'])
            if amt > 0:
                key = (alloc['date'], bid)
                payment_totals[key] = payment_totals.get(key, 0) + amt
    for (date_str, bid), total in payment_totals.items():
        add_journal(date_str, '1020', '1100', total, f"Payment {bid}", 5)

    for alloc in allocations_out:
        if alloc.get('item_kind') == 'credit':
            bid = alloc['booking_id']
            amt = float(alloc['amount'])
            if amt > 0:
                add_journal(alloc['date'], '1020', '2000', amt, f"Credit {bid}", 6)

    for alloc in allocations_out:
        if alloc['rule'] == 'R-47':
            mid = alloc['member_id']
            amt = float(alloc['amount'])
            if amt > 0:
                add_journal(alloc['date'], '2000', '1100', amt, f"Credit used {mid}", 7)

    for exp in expenses_raw:
        acct = exp['account']
        amt = float(exp['amount'])
        paid_from = exp.get('paid_from', 'bank')
        receipt_id = exp['receipt_id']
        text = exp.get('text', '')
        exp_date = parse_date(exp['date'])
        date_str = exp_date.isoformat() if exp_date else ''
        credit_acct = '1000' if paid_from == 'cash' else '1020'
        add_journal(date_str, acct, credit_acct, amt, f"Receipt {receipt_id} {text}", 10)

    matched_booking_ids = set()
    for alloc in allocations_out:
        if alloc.get('booking_id'):
            matched_booking_ids.add(alloc['booking_id'])
    donation_bids = set(d['booking_id'] for d in donations_out)
    for bl in bank_lines:
        bid = bl['booking_id']
        if bid not in matched_booking_ids and float(bl['amount']) > 0 and bid not in donation_bids:
            ref = bl.get('reference', '')
            member_ids_found = extract_member_ids_in_reference(ref)
            if not member_ids_found:
                add_journal(bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                           '1020', '2100', float(bl['amount']), f"Unassigned {bid}", 8)

    for d in donations_out:
        add_journal(d['date'], '1020', '3300', float(d['amount']), f"Donation {d['booking_id']}", 8)

    # Create return journal entries only for actual return bank lines
    # We need to find which bank lines are returns and create entries for those
    return_journal_created = set()
    for bl in bank_lines:
        bid = bl['booking_id']
        amount = float(bl['amount'])
        # Check if this is a return line (negative amount or is_return flag)
        if amount < 0 or bl.get('is_return', False):
            ref = bl.get('reference', '')
            # Find the original booking_id from the reference
            return_match = re.search(r'RETURN\s+([A-Za-z0-9_]+)', ref, re.IGNORECASE)
            if return_match:
                orig_bid = return_match.group(1)
            else:
                # Try to find original bid in reference
                orig_bid = None
                for rb_bid in returned_bookings.keys():
                    if rb_bid and rb_bid in ref:
                        orig_bid = rb_bid
                        break
            if orig_bid and orig_bid not in return_journal_created:
                return_journal_created.add(orig_bid)
                orig_allocs = [a for a in allocations_out if a['booking_id'] == orig_bid and a.get('item_kind') != 'credit']
                if orig_allocs:
                    return_date_str = bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date'])
                    # Sum up all non-credit allocations for this original booking
                    total_amount = sum(float(a['amount']) for a in orig_allocs if float(a['amount']) > 0)
                    if total_amount > 0:
                        add_journal(return_date_str, '1100', '1020', total_amount, f"Return {orig_bid}", 9)
                # Also handle credit allocations
                credit_allocs = [a for a in allocations_out if a['booking_id'] == orig_bid and a.get('item_kind') == 'credit']
                if credit_allocs:
                    return_date_str = bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date'])
                    total_credit = sum(float(a['amount']) for a in credit_allocs if float(a['amount']) > 0)
                    if total_credit > 0:
                        add_journal(return_date_str, '2000', '1020', total_credit, f"Return {orig_bid}", 9)

    for event_id, event in events_map.items():
        event_date = parse_date(event['date'])
        if event_date is None or event_date > today:
            continue
        for ep in event_participants:
            if ep['event_id'] == event_id and not ep['member_id'] and ep['guest_name']:
                reg_id = ep['reg_id']
                status = ep['status']
                price = float(ep['fee'])
                if status in ('place', 'cancelled_late') and price > 0:
                    add_journal(event_date.isoformat(), '1000', '3200', price,
                               f"Event {event_id} guest {reg_id}", 11)

    print(f"DEBUG: journal_entries has {len(journal_entries)} entries", file=sys.stderr)
    # Check if all entries have required keys
    for i, je in enumerate(journal_entries):
        if 'date' not in je or 'table_num' not in je or 'text' not in je:
            print(f"DEBUG: Entry {i} missing keys: {list(je.keys())}", file=sys.stderr)
    try:
        journal_entries.sort(key=lambda x: (x['date'], x['table_num'], x['text']))
        print(f"DEBUG: Sorting succeeded", file=sys.stderr)
        for i, je in enumerate(journal_entries):
            je['entry_id'] = i + 1
        print(f"DEBUG: Entry IDs assigned", file=sys.stderr)
    except Exception as e:
        print(f"DEBUG: Error sorting journal entries: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        for je in journal_entries:
            je['entry_id'] = 0

    # ========== Step 9: Reminders ==========
    reminder_blocks_set = set()
    for rb in reminder_blocks_raw:
        reminder_blocks_set.add(rb['member_id'])

    items_by_member = defaultdict(list)
    for key, item in open_items.items():
        items_by_member[item['member_id']].append((key, item))
    for mid in items_by_member:
        items_by_member[mid].sort(key=lambda x: sort_key_for_oi(x[1]))

    def get_sorted_open_items_after_reminders(mid):
        return items_by_member.get(mid, [])

    reminders_list = []
    for m in members_current:
        mid = m['member_id']
        if mid in reminder_blocks_set:
            continue
        if mid not in member_fees:
            continue
        has_active_mandate = False
        for mand in mandates_raw:
            if mand['member_id'] == mid and mand.get('status', '') == 'active':
                signed = parse_date(mand.get('signed', ''))
                if signed and signed <= today:
                    left = parse_date(m.get('left', ''))
                    if not left or left > collection_date:
                        has_active_mandate = True
                        break
        if has_active_mandate:
            continue

        oi_list = get_sorted_open_items_after_reminders(mid)
        open_amount = sum(item['amount_open'] for _, item in oi_list)
        if open_amount < 5.00:
            continue

        year_fee_items = [(k, i) for k, i in oi_list
                         if i['year'] == year and i['kind'] == 'fee' and i['amount_open'] > 0]
        if not year_fee_items:
            continue

        joined = parse_date(m.get('joined', ''))
        if joined and joined > due_date:
            join_plus_30 = joined + timedelta(days=30)
            overdue_days = (today - join_plus_30).days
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

        prev_levels = []
        for rp in reminders_prev_raw:
            if rp['member_id'] == mid and int(rp['year']) == year:
                prev_levels.append(int(rp['level']))
        max_prev_level = max(prev_levels) if prev_levels else 0
        new_level = min(level, max_prev_level + 1)
        if new_level <= max_prev_level:
            continue

        reminder_fee = reminder_fees_int.get(new_level, 0)
        if reminder_fee > 0:
            add_item(mid, year, 'reminder_fee', today.isoformat(), reminder_fee)
            open_amount += reminder_fee

        open_amount_before_fee = open_amount - reminder_fee if reminder_fee > 0 else open_amount

        reminders_list.append({
            'member_id': mid, 'year': year, 'level': new_level,
            'open_amount': fmt(open_amount_before_fee),
            'fee': fmt(reminder_fee),
        })

        first_name = m.get('first_name', '')
        last_name = m.get('last_name', '')
        street = m.get('street', '')
        zip_code = m.get('zip', '')
        city = m.get('city', '')

        open_items_text = ""
        for key, item in oi_list:
            if item['amount_open'] > 0:
                open_items_text += f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}\n"

        if reminder_fee > 0:
            open_items_text += f"  {year} reminder_fee {fmt(reminder_fee)}\n"

        total_val = open_amount
        level_text = ""
        if new_level == 1:
            level_text = "Please pay within 30 days."
        elif new_level == 2:
            level_text = "Please pay within 14 days."
        else:
            level_text = "This is our final notice. Please pay within 10 days."

        letter_text = f"{first_name} {last_name}\n{street}\n{zip_code} {city}\n\n"
        letter_text += f"Reminder {new_level} for the membership fee {year}\n\n"
        letter_text += f"Dear {first_name} {last_name},\n\n"
        letter_text += "according to our records the following amounts are still open:\n"
        letter_text += open_items_text
        letter_text += f"\nTotal: {fmt(total_val)}\n\n"
        letter_text += f"{level_text}\n\n"
        letter_text += "SC Example, treasurer\n"
        write_text_file(os.path.join(output_dir, 'letters', f"{mid}.txt"), letter_text)

    for r in reminders_list:
        if float(r['fee']) > 0:
            add_journal(today.isoformat(), '1100', '3100', float(r['fee']), f"Reminder fee {r['member_id']}", 3)

    # Re-sort and re-assign entry_id after adding reminder fee entries
    try:
        journal_entries.sort(key=lambda x: (x['date'], x['table_num'], x['text']))
        for i, je in enumerate(journal_entries):
            je['entry_id'] = i + 1
    except Exception:
        for je in journal_entries:
            je['entry_id'] = 0

    reminders_list.sort(key=lambda x: (x['member_id'], x['year']))

    # ========== Step 10: Direct debit ==========
    active_mandates = {}
    for mand in mandates_raw:
        mid = mand['member_id']
        if mand.get('status', '') != 'active':
            continue
        signed = parse_date(mand.get('signed', ''))
        if signed is None or signed > today:
            continue
        left = parse_date(member_by_id.get(mid, {}).get('left', ''))
        if left and left <= collection_date:
            continue
        m_id = mand['mandate_id']
        if mid not in active_mandates or (signed, m_id) > (parse_date(active_mandates[mid]['signed']), active_mandates[mid]['mandate_id']):
            active_mandates[mid] = mand

    collections_list = []
    # Track members whose payments were returned (R-48), not all matched payments
    returned_member_ids = set()

    for mid, mand in active_mandates.items():
        owed_amount = 0.0
        for key, item in get_sorted_open_items(mid):
            if item['amount_open'] > 0:
                owed_amount += item['amount_open']
        if owed_amount <= 0:
            continue
        if mid in returned_member_ids:
            continue
        has_prev = any(c['mandate_id'] == mand['mandate_id'] for c in collections_prev_raw)
        seq = 'RCUR' if has_prev else 'FRST'
        collections_list.append({'mandate_id': mand['mandate_id'], 'member_id': mid, 'sequence': seq, 'amount': fmt(owed_amount)})

    collections_list.sort(key=lambda x: (x['sequence'], x['member_id']))

    if collections_list:
        frst = [c for c in collections_list if c['sequence'] == 'FRST']
        rcur = [c for c in collections_list if c['sequence'] == 'RCUR']
        total_amount = sum(float(c['amount']) for c in collections_list)

        xml_lines = []
        xml_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        xml_lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
        xml_lines.append('  <CstmrDrctDbtTxInf>')
        xml_lines.append('    <GrpHdr>')
        xml_lines.append(f'      <MsgId>DD-{year}-{config["collection_date"]}</MsgId>')
        xml_lines.append(f'      <CreDtTm>{today_str}T00:00:00</CreDtTm>')
        xml_lines.append(f'      <NbOfTxs>{len(collections_list)}</NbOfTxs>')
        xml_lines.append(f'      <CtrlSum>{fmt(total_amount)}</CtrlSum>')
        xml_lines.append('    </GrpHdr>')

        for seq_type, txs in [('FRST', frst), ('RCUR', rcur)]:
            if not txs:
                continue
            xml_lines.append('    <PmtInf>')
            xml_lines.append(f'      <PmtInfId>{seq_type}-{year}</PmtInfId>')
            xml_lines.append(f'      <PmtMtd>SEPA</PmtMtd>')
            xml_lines.append(f'      <BtchBookg>false</BtchBookg>')
            xml_lines.append(f'      <NbOfTxs>{len(txs)}</NbOfTxs>')
            seq_total = sum(float(c['amount']) for c in txs)
            xml_lines.append(f'      <CtrlSum>{fmt(seq_total)}</CtrlSum>')
            xml_lines.append('      <PmtInfAttributes>')
            xml_lines.append(f'        <SeqTp>{seq_type}</SeqTp>')
            xml_lines.append('      </PmtInfAttributes>')
            xml_lines.append(f'      <ReqdColltnDt>{config["collection_date"]}</ReqdColltnDt>')
            xml_lines.append('      <Cdtr>')
            xml_lines.append(f'        <Nm>{creditor["name"]}</Nm>')
            xml_lines.append('      </Cdtr>')
            xml_lines.append('      <CdtrAcct>')
            xml_lines.append('        <Id>')
            xml_lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
            xml_lines.append('        </Id>')
            xml_lines.append('      </CdtrAcct>')
            xml_lines.append('      <CdtrAgt>')
            xml_lines.append('        <FinInstnId>')
            xml_lines.append('          <BIC>FIXME</BIC>')
            xml_lines.append('        </FinInstnId>')
            xml_lines.append('      </CdtrAgt>')
            xml_lines.append('      <CdtrScmId>')
            xml_lines.append(f'        <Id>{creditor["creditor_id"]}</Id>')
            xml_lines.append('      </CdtrScmId>')

            for c in sorted(txs, key=lambda x: x['member_id']):
                mid = c['member_id']
                mand = active_mandates[mid]
                m = member_by_id.get(mid, {})
                fname = m.get('first_name', '')
                lname = m.get('last_name', '')
                xml_lines.append('      <DrctDbtTxInf>')
                xml_lines.append('        <RmtId>')
                xml_lines.append(f'          <EndToEndId>{mid}-{year}</EndToEndId>')
                xml_lines.append('        </RmtId>')
                xml_lines.append(f'        <InstdAmt Ccy="CHF">{c["amount"]}</InstdAmt>')
                xml_lines.append('        <DrctDbtTx>')
                xml_lines.append(f'          <MndtId>{c["mandate_id"]}</MndtId>')
                signed_date = mand.get('signed', today_str)
                xml_lines.append(f'          <DtOfSgntr>{signed_date}</DtOfSgntr>')
                xml_lines.append('        </DrctDbtTx>')
                xml_lines.append('        <Dbtr>')
                xml_lines.append(f'          <Nm>{fname} {lname}</Nm>')
                xml_lines.append('        </Dbtr>')
                xml_lines.append('        <DbtrAcct>')
                xml_lines.append('          <Id>')
                xml_lines.append(f'            <IBAN>{mand.get("iban", "")}</IBAN>')
                xml_lines.append('          </Id>')
                xml_lines.append('        </DbtrAcct>')
                xml_lines.append('        <DbtrAgt>')
                xml_lines.append('          <FinInstnId>')
                xml_lines.append('            <BIC>FIXME</BIC>')
                xml_lines.append('          </FinInstnId>')
                xml_lines.append('        </DbtrAgt>')
                xml_lines.append('      </DrctDbtTxInf>')
            xml_lines.append('    </PmtInf>')

        xml_lines.append('  </CstmrDrctDbtTxInf>')
        xml_lines.append('</Document>')
        write_text_file(os.path.join(output_dir, 'pain008.xml'), '\n'.join(xml_lines) + '\n')

    # ========== Step 11: Privacy ==========
    privacy_log = []
    deleted_members = set()
    successful_delete_requests = set()
    privacy_dir = os.path.join(output_dir, 'privacy')
    privacy_requests_sorted = sorted(privacy_requests_raw, key=lambda r: (r.get('date', ''), r.get('request_id', '')))

    for pr in privacy_requests_sorted:
        req_id = pr['request_id']
        req_date = parse_date(pr['date'])
        mid = pr['member_id']
        req_type = pr['type']

        if mid not in member_by_id:
            privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'unknown_member'})
            continue

        if req_type == 'access':
            member_row = {k: str(v) if v is not None else '' for k, v in member_by_id[mid].items() if k != '_original_status'}
            changes_rows = [dict(ae) for ae in audit_entries if ae['member_id'] == mid]
            fees_rows_member = [{'member_id': f['member_id'], 'year': str(f['year']), 'class_h1': f['class_h1'], 'class_h2': f['class_h2'], 'fee_h1': f['fee_h1'], 'fee_h2': f['fee_h2'], 'discount': f['discount'], 'family_reduction': f['family_reduction'], 'fee': f['fee']} for f in fees_rows if f['member_id'] == mid]
            allocs_rows_member = [{'booking_id': a['booking_id'], 'date': a['date'], 'member_id': a['member_id'], 'rule': a['rule'], 'item_year': str(a['item_year']), 'item_kind': a['item_kind'], 'amount': a['amount']} for a in allocations_out if a.get('member_id') == mid]
            oi_rows_member = []
            for key, item in open_items.items():
                if item['member_id'] == mid and float(item['amount_open']) > 0:
                    oi_rows_member.append({'member_id': item['member_id'], 'year': str(item['year']), 'kind': item['kind'],
                                           'date': item['date'], 'amount_original': fmt(item['amount_original']),
                                           'amount_open': fmt(item['amount_open'])})
            reminders_rows_member = [{'member_id': str(r['member_id']), 'year': str(r['year']), 'level': str(r['level']), 'open_amount': str(r['open_amount']), 'fee': str(r['fee'])} for r in reminders_list if r['member_id'] == mid]
            events_rows_member = [{'event_id': e['event_id'], 'reg_id': e['reg_id'], 'member_id': e['member_id'], 'guest_name': e['guest_name'], 'status': e['status'], 'fee': e['fee']} for e in event_participants if e['member_id'] == mid]
            privacy_data = {
                'member': member_row,
                'changes': changes_rows,
                'fees': fees_rows_member,
                'allocations': allocs_rows_member,
                'open_items': oi_rows_member,
                'reminders': reminders_rows_member,
                'events': events_rows_member,
            }
            write_json_file(os.path.join(privacy_dir, f"{mid}.json"), privacy_data)
            privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'done'})

        elif req_type == 'delete':
            if mid in deleted_members:
                privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'deleted'})
                successful_delete_requests.add(req_id)
            else:
                m = member_by_id[mid]
                left_date = parse_date(m.get('left', ''))
                if left_date and req_date and left_date <= req_date:
                    has_open = any(item['member_id'] == mid and item['amount_open'] > 0 for key, item in open_items.items())
                    has_credit = mid in credits_prev and credits_prev[mid] > 0
                    if not has_open and not has_credit:
                        m['first_name'] = 'deleted'
                        m['last_name'] = ''
                        m['street'] = ''
                        m['zip'] = ''
                        m['city'] = ''
                        m['email'] = ''
                        m['iban'] = ''
                        privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'done'})
                        deleted_members.add(mid)
                        successful_delete_requests.add(req_id)
                    else:
                        privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'refused_open_items'})
                else:
                    privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'refused_member_active'})

    # ========== Write all output files ==========
    members_current_fields = ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                              'email', 'iban', 'family_id', 'status', 'joined', 'left']
    for m in members_current:
        mid = m['member_id']
        if mid in member_changes_map:
            latest_status = m.get('_original_status', m.get('status', 'regular'))
            for ch in member_changes_map[mid]:
                ch_date = parse_date(ch['date'])
                if ch_date and ch_date <= today and ch['field'] == 'status':
                    latest_status = ch['new_value'] if ch['new_value'] else 'regular'
            m['status'] = latest_status

    members_current_rows = []
    for m in sorted(members_current, key=lambda x: x['member_id']):
        row = {k: m.get(k, '') for k in members_current_fields}
        members_current_rows.append(row)
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_current_rows, members_current_fields)

    duplicates_list = []
    for i, m1 in enumerate(members_current):
        for j, m2 in enumerate(members_current):
            if j <= i:
                continue
            mid_a = m1['member_id']
            mid_b = m2['member_id']
            if mid_a > mid_b:
                mid_a, mid_b = mid_b, mid_a

            email1 = m1.get('email', '')
            email2 = m2.get('email', '')
            if email1 and email2 and email1.lower() == email2.lower():
                duplicates_list.append({'member_id_a': mid_a, 'member_id_b': mid_b, 'reason': 'email'})
                continue

            birth1 = m1.get('birth_date', '')
            birth2 = m2.get('birth_date', '')
            if birth1 and birth2 and birth1 == birth2:
                name1 = normalize_text(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                name2 = normalize_text(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                if levenshtein(name1, name2) <= 2:
                    duplicates_list.append({'member_id_a': mid_a, 'member_id_b': mid_b, 'reason': 'name_birth'})

    duplicates_list.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'), duplicates_list,
                   ['member_id_a', 'member_id_b', 'reason'])

    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                   ['change_id', 'member_id', 'field', 'reason'])

    audit_fields = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    audit_rows = list(audit_entries)
    for pr in privacy_requests_sorted:
        if pr['type'] == 'delete':
            mid = pr['member_id']
            req_date_str = pr['date']
            if pr["request_id"] not in successful_delete_requests:
                continue
            audit_rows.append({
                'date': req_date_str, 'change_id': pr['request_id'], 'member_id': mid,
                'field': '*', 'old_value': '', 'new_value': 'deleted',
            })
    # Sort audit rows: date ASC, change_id (numeric as int, text as string), deletions at end
    def audit_sort_key(row):
        is_deletion = row['field'] == '*'
        change_id = row['change_id']
        if change_id.isdigit():
            cid_key = (0, int(change_id), '')
        else:
            cid_key = (1, 0, change_id)
        return (row['date'], cid_key, row['member_id'], row['field']) if not is_deletion else (row['date'], (999, 0, ''), row['member_id'], row['field'], 1)
    
    # Separate deletions and regular entries
    regular_entries = [r for r in audit_rows if r['field'] != '*']
    deletion_entries = [r for r in audit_rows if r['field'] == '*']
    
    regular_entries.sort(key=lambda r: (r['date'], 
        (0, int(r['change_id']), '') if r['change_id'].isdigit() else (1, 0, r['change_id']),
        r['member_id']))
    
    audit_rows = regular_entries + deletion_entries

    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_rows, audit_fields)

    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_rows,
                   ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])

    # Aggregate allocations: one row per (booking_id, date, member_id, rule, item_year, item_kind)
    alloc_agg = {}
    alloc_keys = []
    seen_keys = set()
    for a in allocations_out:
        key = (a['booking_id'], a['date'], a['member_id'], a['rule'], a['item_year'], a['item_kind'])
        if key not in seen_keys:
            seen_keys.add(key)
            alloc_keys.append(key)
        alloc_agg[key] = alloc_agg.get(key, 0.0) + float(a['amount'])
    aggregated_allocs = []
    for key in alloc_keys:
        aggregated_allocs.append({'booking_id': key[0], 'date': key[1], 'member_id': key[2], 'rule': key[3], 'item_year': key[4], 'item_kind': key[5], 'amount': f"{alloc_agg[key]:.2f}"})
    # Sort allocations: date ASC, booking_id ASC, member_id ASC, item_year ASC, item_kind ASC
    # item_kind order: fee, event, credit, return_fee, reminder_fee
    _kind_order = {'fee': 0, 'event': 1, 'credit': 2, 'return_fee': 3, 'reminder_fee': 4}
    aggregated_allocs.sort(key=lambda x: (
        x['date'],
        x['booking_id'],
        x['member_id'],
        x['item_year'],
        _kind_order.get(x['item_kind'], 99)
    ))
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), aggregated_allocs, ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    unmatched_fields = ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason']
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched_out, unmatched_fields)

    credits_rows = []
    for mid in sorted(credits_prev.keys()):
        if credits_prev[mid] > 0:
            credits_rows.append({'member_id': mid, 'amount': fmt(credits_prev[mid])})
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_rows, ['member_id', 'amount'])

    open_items_rows = []
    for key, item in open_items.items():
        if item['amount_open'] > 0:
            open_items_rows.append({
                'member_id': item['member_id'], 'year': item['year'], 'kind': item['kind'],
                'date': item['date'], 'amount_original': fmt(item['amount_original']),
                'amount_open': fmt(item['amount_open']),
            })
    open_items_rows.sort(key=lambda x: (x['member_id'], x['year'], {'fee':0,'event':1,'return_fee':2,'reminder_fee':3}.get(x['kind'],99), x['date']))
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_rows,
                   ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    items_by_member = defaultdict(list)
    for key, item in open_items.items():
        items_by_member[item['member_id']].append((key, item))
    for mid in items_by_member:
        items_by_member[mid].sort(key=lambda x: sort_key_for_oi(x[1]))

    def get_sorted_open_items_after_reminders(mid):
        return items_by_member.get(mid, [])

    owed_rows = []
    for m in members_current:
        mid = m['member_id']
        oi_list = get_sorted_open_items_after_reminders(mid)
        total_owed = sum(item['amount_open'] for _, item in oi_list)
        if total_owed > 0:
            owed_rows.append({'member_id': mid, 'amount': fmt(total_owed)})
    owed_rows.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_rows, ['member_id', 'amount'])

    reminders_list.sort(key=lambda x: (x['member_id'], x['year']))
    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders_list,
                   ['member_id', 'year', 'level', 'open_amount', 'fee'])

    journal_rows = []
    for je in journal_entries:
        journal_rows.append({
            'entry_id': je['entry_id'], 'date': je['date'], 'debit': je['debit'],
            'credit': je['credit'], 'amount': fmt(je['amount']), 'text': je['text'],
        })
    write_csv_file(os.path.join(output_dir, 'journal.csv'), journal_rows,
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    account_totals = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
    for je in journal_entries:
        account_totals[je['debit']]['debit'] += float(je['amount'])
        account_totals[je['credit']]['credit'] += float(je['amount'])
    trial_balance_rows = []
    for acct in sorted(account_totals.keys()):
        d = account_totals[acct]['debit']
        c = account_totals[acct]['credit']
        trial_balance_rows.append({
            'account': acct, 'debit': fmt(d), 'credit': fmt(c), 'balance': fmt(d - c),
        })
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance_rows,
                   ['account', 'debit', 'credit', 'balance'])

    income = 0.0
    expenses = 0.0
    for acct, totals in account_totals.items():
        if 3000 <= int(acct) <= 3999:
            income += totals['credit'] - totals['debit']
        elif 4000 <= int(acct) <= 4999:
            expenses += totals['debit'] - totals['credit']
    result = round2(income - expenses)
    balances = {}
    for acct in ['1000', '1020', '1100', '2000', '2100']:
        if acct in account_totals:
            d = account_totals[acct]['debit']
            c = account_totals[acct]['credit']
            balances[acct] = round2(d - c)
        else:
            balances[acct] = 0.0
    closing_data = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': result,
        'balances': balances,
    }
    write_json_file(os.path.join(output_dir, 'closing.json'), closing_data)

    write_csv_file(os.path.join(output_dir, 'donations.csv'), donations_out,
                   ['booking_id', 'date', 'amount', 'sender'])

    write_csv_file(os.path.join(output_dir, 'collections.csv'), collections_list,
                   ['mandate_id', 'member_id', 'sequence', 'amount'])

    # Remove 'registered_at' from event_participants before writing
    ep_rows = []
    for ep in event_participants:
        ep_rows.append({k: v for k, v in ep.items() if k != 'registered_at'})
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), ep_rows,
                   ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                   ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist', 'income_members', 'income_guests'])

    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    members_total = 0
    joined_in_year = 0
    left_in_year = 0

    for m in members_current:
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        if joined and joined.year == year:
            joined_in_year += 1
        if left and left.year == year:
            left_in_year += 1

    for m in members_current:
        mid = m['member_id']
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        if (not joined or joined <= today) and (not left or left >= today):
            members_total += 1
            status_m = get_fee_class_for_date(m, today, member_changes_map)
            if status_m in members_by_class:
                members_by_class[status_m] += 1

    fees_billed = round2(sum(float(f['fee']) for f in fees_rows))

    fees_collected = 0.0
    for alloc in allocations_out:
        if alloc.get('item_kind') == 'fee' and alloc.get('item_year') == year:
            fees_collected += float(alloc['amount'])

    open_total = 0.0
    open_previous_years = 0.0
    for key, item in open_items.items():
        if item['amount_open'] > 0:
            open_total += item['amount_open']
            if item['year'] < year:
                open_previous_years += item['amount_open']

    event_income = 0.0
    for acct, totals in account_totals.items():
        if acct == '3200':
            event_income = totals['credit'] - totals['debit']

    unassigned_receipts = 0.0
    for acct, totals in account_totals.items():
        if acct == '2100':
            unassigned_receipts = totals['credit'] - totals['debit']

    donations_total = 0.0
    for d in donations_out:
        donations_total += float(d['amount'])

    report_data = {
        'year': year,
        'members_total': members_total,
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous_years),
        'event_income': round2(event_income),
        'unassigned_receipts': round2(unassigned_receipts),
        'donations': round2(donations_total),
    }
    write_json_file(os.path.join(output_dir, 'report.json'), report_data)

    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                   ['request_id', 'date', 'member_id', 'type', 'result'])

    if mode == 'serve':
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/health':
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(b'{"status": "ok"}')
                elif self.path.startswith('/members/'):
                    mid = self.path.split('/')[-1]
                    if mid in member_by_id:
                        m = member_by_id[mid]
                        resp = {k: str(v) if v is not None else '' for k, v in m.items()}
                        oi_list = get_sorted_open_items_after_reminders(mid)
                        total_owed = sum(item['amount_open'] for _, item in oi_list)
                        resp['owed'] = round2(total_owed)
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json')
                        self.end_headers()
                        self.wfile.write(json.dumps(resp).encode())
                    else:
                        self.send_response(404)
                        self.send_header('Content-Type', 'application/json')
                        self.end_headers()
                        self.wfile.write(b'{"error": "not found"}')
                elif self.path == '/open_items':
                    items = []
                    for key, item in open_items.items():
                        if item['amount_open'] > 0:
                            items.append({
                                'member_id': item['member_id'], 'year': item['year'],
                                'kind': item['kind'], 'date': item['date'],
                                'amount_original': fmt(item['amount_original']),
                                'amount_open': fmt(item['amount_open']),
                            })
                    items.sort(key=lambda x: (x['member_id'], x['year'], x['kind'], x['date']))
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
                    self.wfile.write(b'{"error": "not found"}')

            def log_message(self, format, *args):
                pass

        server = HTTPServer(('127.0.0.1', port), Handler)
        print(f"Serving on port {port}", file=sys.stderr)
        server.serve_forever()

if __name__ == '__main__':
    main()
