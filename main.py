#!/usr/bin/env python3
import sys, os, csv, json, re, math
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET
import unicodedata
from http.server import HTTPServer, BaseHTTPRequestHandler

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
    status = member.get('status', 'regular')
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
        birthday_18 = date(birth_date.year + 18, birth_date.month, birth_date.day)
        if target_date < birthday_18:
            return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner':
        return 'pensioner'
    if birth_date:
        age65 = date(birth_date.year + 65, birth_date.month, birth_date.day)
        if target_date >= age65:
            return 'pensioner'
    return 'adult'


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_dir> <output_dir> [serve <port>]", file=sys.stderr)
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    mode = 'batch'
    port = None
    if len(sys.argv) > 2 and sys.argv[2] == 'serve':
        mode = 'serve'
        port = int(sys.argv[3])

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

    bank_csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    bank_lines_raw = []
    for f in bank_csv_files:
        bank_lines_raw.extend(read_csv_file(os.path.join(input_dir, f)))

    camt_files = sorted([f for f in os.listdir(input_dir) if f.endswith('.xml')])
    camt_lines_raw = []
    for f in camt_files:
        camt_lines_raw.extend(read_camt(os.path.join(input_dir, f)))

    # STEP 1: Apply member changes (R-10)
    members = {}
    for m in members_raw:
        members[m['member_id']] = dict(m)

    valid_fields = {'first_name','last_name','birth_date','street','zip','city','email','iban','family_id','status','joined','left'}
    rejected_changes = []
    audit_entries = []

    def change_sort_key(c):
        d = c.get('date', '')
        cid = c.get('change_id', '')
        try:
            return (d, (0, int(cid)))
        except ValueError:
            return (d, (1, cid))

    for change in sorted(member_changes_raw, key=change_sort_key):
        cid = change['change_id']
        cdate = parse_date(change['date'])
        mid = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')
        if cdate is None or cdate > today:
            continue
        if mid not in members:
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_member'})
            continue
        if field not in valid_fields:
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue
        old_value = members[mid].get(field, '')
        members[mid][field] = new_value if new_value else ''
        audit_entries.append({
            'date': cdate.isoformat(), 'change_id': cid, 'member_id': mid,
            'field': field, 'old_value': old_value, 'new_value': new_value,
        })

    member_changes_map = defaultdict(list)
    for ch in sorted(member_changes_raw, key=change_sort_key):
        cdate = parse_date(ch['date'])
        if cdate is None or cdate > today:
            continue
        member_changes_map[ch['member_id']].append(ch)

    members_current = list(members.values())
    member_by_id = {m['member_id']: m for m in members_current}

    # STEP 2: Duplicates (R-12)
    duplicates_list = []
    seen_pairs = set()
    for i, m1 in enumerate(members_current):
        for j, m2 in enumerate(members_current):
            if j <= i:
                continue
            mid1, mid2 = m1['member_id'], m2['member_id']
            if mid1 > mid2:
                mid1, mid2 = mid2, mid1
            if (mid1, mid2) in seen_pairs:
                continue
            reason = None
            e1 = normalize_text(m1.get('email', ''))
            e2 = normalize_text(m2.get('email', ''))
            if e1 and e1 == e2:
                reason = 'email'
            else:
                bd1 = m1.get('birth_date', '')
                bd2 = m2.get('birth_date', '')
                if bd1 and bd2 and bd1 == bd2:
                    fn1 = normalize_text(m1.get('first_name', ''))
                    ln1 = normalize_text(m1.get('last_name', ''))
                    fn2 = normalize_text(m2.get('first_name', ''))
                    ln2 = normalize_text(m2.get('last_name', ''))
                    n1 = f"{fn1} {ln1}".strip()
                    n2 = f"{fn2} {ln2}".strip()
                    if n1 and n2 and levenshtein(n1, n2) <= 2:
                        reason = 'name_birth'
            if reason:
                seen_pairs.add((mid1, mid2))
                duplicates_list.append({'member_id_a': mid1, 'member_id_b': mid2, 'reason': reason})
    duplicates_list.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))

    # STEP 3: Compute fees (R-20 to R-23)
    member_fees = {}
    fees_rows = []

    for m in members_current:
        mid = m['member_id']
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        if not joined:
            continue
        h1_date = date(year, 1, 1)
        h2_date = date(year, 7, 1)
        h1_start = max(joined, h1_date)
        h1_end = min(left, date(year, 6, 30)) if left else date(year, 6, 30)
        h1_active = h1_start <= h1_end
        h2_start = max(joined, h2_date)
        h2_end = min(left, date(year, 12, 31)) if left else date(year, 12, 31)
        h2_active = h2_start <= h2_end
        if not h1_active and not h2_active:
            continue

        if h1_active:
            class_h1 = get_fee_class_for_date(m, h1_start, member_changes_map)
            fee_h1_raw = fees_config.get(class_h1, 0) / 2
        else:
            class_h1 = ''
            fee_h1_raw = 0.0
        if h2_active:
            class_h2 = get_fee_class_for_date(m, h2_start, member_changes_map)
            fee_h2_raw = fees_config.get(class_h2, 0) / 2
        else:
            class_h2 = ''
            fee_h2_raw = 0.0

        fee_h1 = round2(fee_h1_raw)
        fee_h2 = round2(fee_h2_raw)
        discount = 0.0
        for d in discounts_raw:
            if d['member_id'] == mid and int(d['year']) == year:
                pct = float(d['percent'])
                discount = round2((fee_h1 + fee_h2) * pct / 100)
                break

        year_fee = round2(fee_h1 + fee_h2 - discount)
        fees_rows.append({
            'member_id': mid, 'year': year,
            'class_h1': class_h1, 'class_h2': class_h2,
            'fee_h1': fmt(fee_h1), 'fee_h2': fmt(fee_h2),
            'discount': fmt(discount), 'family_reduction': '0.00', 'fee': fmt(year_fee),
        })
        member_fees[mid] = {'fee_h1': fee_h1, 'fee_h2': fee_h2, 'discount': discount,
                           'year_fee': year_fee, 'class_h1': class_h1, 'class_h2': class_h2}

    # Family cap (R-23)
    family_members = defaultdict(list)
    for m in members_current:
        fid = m.get('family_id', '')
        if fid:
            family_members[fid].append(m['member_id'])

    for fid, mids in family_members.items():
        if len(mids) < 2:
            continue
        members_with_fees = [mid for mid in mids if mid in member_fees]
        if not members_with_fees:
            continue
        total = sum(member_fees[mid]['year_fee'] for mid in members_with_fees)
        if total <= family_cap:
            continue
        members_with_birth = []
        for mid in members_with_fees:
            m = member_by_id[mid]
            bd = m.get('birth_date', '')
            members_with_birth.append((bd, mid))
        members_with_birth.sort(key=lambda x: (x[0], x[1]), reverse=True)
        remaining_reduction = round2(total - family_cap)
        for bd, mid in members_with_birth:
            if remaining_reduction <= 0:
                break
            if mid not in member_fees:
                continue
            fee_val = member_fees[mid]['year_fee']
            can_reduce = round2(min(fee_val, remaining_reduction))
            member_fees[mid]['year_fee'] = round2(fee_val - can_reduce)
            remaining_reduction = round2(remaining_reduction - can_reduce)
        for fr in fees_rows:
            if fr['member_id'] in mids:
                mid = fr['member_id']
                new_fee = member_fees[mid]['year_fee']
                fr['family_reduction'] = fmt(round2(float(fr['fee_h1']) + float(fr['fee_h2']) - float(fr['discount']) - new_fee))
                fr['fee'] = fmt(new_fee)
    fees_rows.sort(key=lambda x: x['member_id'])

    # STEP 4: Open items (R-30)
    open_items = {}

    def add_item(mid, item_year, kind, item_date, amount, event_id=''):
        if isinstance(item_date, date):
            item_date = item_date.isoformat()
        key = (mid, item_year, kind, item_date, event_id)
        if key in open_items:
            open_items[key]['amount_original'] = round2(open_items[key]['amount_original'] + amount)
            open_items[key]['amount_open'] = round2(open_items[key]['amount_open'] + amount)
        else:
            open_items[key] = {
                'member_id': mid, 'year': item_year, 'kind': kind, 'date': item_date,
                'amount_original': amount, 'amount_open': amount, 'event_id': event_id,
            }

    for oi in open_items_prev_raw:
        mid = oi['member_id']
        item_year = int(oi['year'])
        kind = oi['kind']
        amount = float(oi['amount'])
        add_item(mid, item_year, kind, f"{item_year}-01-01", amount)

    credits_prev = {}
    for cp in credits_prev_raw:
        credits_prev[cp['member_id']] = float(cp['amount'])

    for m in members_current:
        mid = m['member_id']
        if mid not in member_fees:
            continue
        fee = member_fees[mid]['year_fee']
        if fee > 0:
            joined = parse_date(m.get('joined', ''))
            item_date = date(year, 1, 1)
            if joined and joined > date(year, 1, 1):
                item_date = joined
            add_item(mid, year, 'fee', item_date, fee)

    # STEP 5: Events (R-70 to R-72)
    events_map = {e['event_id']: e for e in events_raw}
    event_participants = []
    events_summary = []

    for event_id, event in events_map.items():
        capacity = int(event['capacity'])
        fee_member = float(event['fee_member'])
        fee_guest = float(event['fee_guest'])
        event_date = parse_date(event['date'])
        deadline = parse_date(event['deadline'])
        regs = [r for r in registrations_raw if r['event_id'] == event_id]
        regs.sort(key=lambda r: (r.get('registered_at', ''), r.get('cancelled_at', '') or 'y', r['reg_id']))
        places = []
        waitlist = []
        reg_status = {}
        reg_map = {r['reg_id']: r for r in regs}

        for reg in regs:
            reg_id = reg['reg_id']
            cancelled_at = reg.get('cancelled_at', '')
            if cancelled_at and cancelled_at.strip():
                cancel_dt = parse_datetime(cancelled_at)
                if cancel_dt and cancel_dt.date() <= today:
                    if reg_id in places:
                        places.remove(reg_id)
                        if deadline and event_date and cancel_dt.date() <= deadline:
                            reg_status[reg_id] = ('cancelled', 0)
                        else:
                            reg_status[reg_id] = ('cancelled_late', 0)
                        if waitlist:
                            first_waitlist = waitlist.pop(0)
                            places.append(first_waitlist)
                    elif reg_id in waitlist:
                        waitlist.remove(reg_id)
                        reg_status[reg_id] = ('cancelled', 0)
                    else:
                        reg_status[reg_id] = ('cancelled', 0)
            if reg_id not in reg_status:
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_status[reg_id] = ('place', 0)
                else:
                    waitlist.append(reg_id)
                    reg_status[reg_id] = ('waitlist', 0)

        income_members = 0.0
        income_guests = 0.0

        for reg_id, (status, _) in list(reg_status.items()):
            reg = reg_map[reg_id]
            member_id = reg.get('member_id', '')
            guest_name = reg.get('guest_name', '')
            if status in ('place', 'cancelled_late'):
                if member_id and member_id in member_by_id:
                    m = member_by_id[member_id]
                    m_status = get_status_at_date(m, event_date, member_changes_map)
                    birth_date = parse_date(m.get('birth_date', ''))
                    if m_status == 'honorary':
                        price = fee_member
                    elif m_status == 'passive':
                        price = fee_member
                    elif birth_date and event_date and date(birth_date.year + 12, birth_date.month, birth_date.day) > event_date:
                        price = 0
                    else:
                        price = fee_member
                    price = round2(price)
                    reg_status[reg_id] = (status, price)
                    income_members += price
                    if event_date and event_date <= today and price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id)
                elif guest_name:
                    guest_birth = parse_date(reg.get('guest_birth_date', ''))
                    if guest_birth and event_date and date(guest_birth.year + 12, guest_birth.month, guest_birth.day) > event_date:
                        price = 0
                    else:
                        price = fee_guest
                    price = round2(price)
                    reg_status[reg_id] = (status, price)
                    income_guests += price

        for reg in regs:
            reg_id = reg['reg_id']
            status, price = reg_status.get(reg_id, ('waitlist', 0))
            if status in ('cancelled', 'cancelled_late'):
                price = 0
            event_participants.append({
                'event_id': event_id, 'reg_id': reg_id,
                'member_id': reg.get('member_id', ''), 'guest_name': reg.get('guest_name', ''),
                'status': status, 'fee': fmt(price),
                'registered_at': reg.get('registered_at', ''),
            })

        events_summary.append({
            'event_id': event_id, 'name': event['name'], 'date': event['date'],
            'capacity': capacity, 'places_taken': len(places), 'waitlist': len(waitlist),
            'income_members': fmt(income_members), 'income_guests': fmt(income_guests),
        })

    # STEP 6: Bank lines matching and payments (R-40 to R-48)
    bank_csv_map = {}
    for bl in bank_lines_raw:
        bid = bl['booking_id']
        if bid not in bank_csv_map:
            bank_csv_map[bid] = {
                'booking_id': bid,
                'date': parse_date(bl['date']) if bl.get('date') else date.min,
                'amount': float(bl['amount']),
                'sender': bl.get('sender', ''),
                'sender_iban': bl.get('sender_iban', ''),
                'reference': bl.get('reference', ''),
                'is_return': False,
            }

    camt_map = {}
    for bl in camt_lines_raw:
        camt_map[bl['booking_id']] = bl

    all_bank_ids = set(bank_csv_map.keys()) | set(camt_map.keys())
    bank_lines = []
    for bid in all_bank_ids:
        if bid in camt_map:
            bank_lines.append(camt_map[bid])
        elif bid in bank_csv_map:
            bank_lines.append(bank_csv_map[bid])
    bank_lines.sort(key=lambda x: (x['date'], x['booking_id']))

    def get_member_open_items(mid):
        result = []
        for key, item in open_items.items():
            if item['member_id'] == mid and item['amount_open'] > 0:
                result.append((key, item))
        result.sort(key=lambda x: (x[1]['year'],
                ['fee','event','return_fee','reminder_fee'].index(x[1]['kind']) if x[1]['kind'] in ['fee','event','return_fee','reminder_fee'] else 999,
                x[1]['date'], x[1].get('event_id', '')))
        return result

    def extract_member_ids_in_reference(reference):
        member_ids_found = set()
        for m in re.finditer(r'(?<![A-Za-z0-9])[Mm][\s\-]?([0-9]{4})(?![A-Za-z0-9])', reference):
            cleaned = 'M' + m.group(1)
            if cleaned in member_by_id:
                member_ids_found.add(cleaned)
        return sorted(member_ids_found)

    def match_reference(reference, sender, sender_iban=''):
        norm_ref = normalize_text(reference)
        norm_sender = normalize_text(sender)

        member_ids_found = extract_member_ids_in_reference(reference)
        if len(member_ids_found) == 1:
            return member_ids_found[0], 'R-40'
        if len(member_ids_found) > 1:
            return member_ids_found, 'R-45'

        family_keywords = ['familie', 'family', 'fam']
        for kw in family_keywords:
            pattern = re.compile(r'\b' + kw + r'\b', re.IGNORECASE)
            if pattern.search(reference):
                fm = re.search(r'\b' + kw + r'\s+(\S+)', reference, re.IGNORECASE)
                if fm:
                    candidate_last = normalize_text(fm.group(1))
                    candidates = []
                    for m in members_current:
                        ln = normalize_text(m.get('last_name', ''))
                        if ln == candidate_last:
                            candidates.append(m)
                    if candidates:
                        families_with_candidates = defaultdict(list)
                        for c in candidates:
                            fid = c.get('family_id', '')
                            if fid:
                                families_with_candidates[fid].append(c)
                        if len(families_with_candidates) == 1:
                            fid = list(families_with_candidates.keys())[0]
                            return fid, 'R-41'
                        elif len(families_with_candidates) > 1:
                            if sender_iban:
                                iban_upper = sender_iban.upper().replace(' ', '')
                                for m in members_current:
                                    if m.get('iban', '') and m['iban'].upper().replace(' ', '') == iban_upper:
                                        fid = m.get('family_id', '')
                                        if fid and fid in families_with_candidates:
                                            return fid, 'R-41'
                            if norm_sender:
                                words = norm_sender.split()
                                for m in members_current:
                                    if m.get('family_id', '') in families_with_candidates:
                                        fn = normalize_text(m.get('first_name', ''))
                                        ln = normalize_text(m.get('last_name', ''))
                                        if fn and ln:
                                            norm_full = f"{fn} {ln}"
                                            norm_rev = f"{ln} {fn}"
                                            if levenshtein(norm_full, norm_sender) <= 2:
                                                return m.get('family_id', ''), 'R-41'
                                            if levenshtein(norm_rev, norm_sender) <= 2:
                                                return m.get('family_id', ''), 'R-41'
                                            for i in range(len(words)):
                                                for j in range(i+1, len(words)+1):
                                                    sub = ' '.join(words[i:j])
                                                    if levenshtein(norm_full, sub) <= 2:
                                                        return m.get('family_id', ''), 'R-41'
                                                    if levenshtein(norm_rev, sub) <= 2:
                                                        return m.get('family_id', ''), 'R-41'
                break

        if sender_iban:
            iban_upper = sender_iban.upper().replace(' ', '')
            for m in members_current:
                if m.get('iban', '') and m['iban'].upper().replace(' ', '') == iban_upper:
                    return m['member_id'], 'R-42'

        for text_to_check in [norm_ref, norm_sender]:
            for m in members_current:
                fn = normalize_text(m.get('first_name', ''))
                ln = normalize_text(m.get('last_name', ''))
                if fn and ln:
                    norm_full = f"{fn} {ln}"
                    norm_rev = f"{ln} {fn}"
                    if levenshtein(norm_full, text_to_check) <= 2:
                        return m['member_id'], 'R-43'
                    if levenshtein(norm_rev, text_to_check) <= 2:
                        return m['member_id'], 'R-43'
                    words = text_to_check.split()
                    for i in range(len(words)):
                        for j in range(i+1, len(words)+1):
                            sub = ' '.join(words[i:j])
                            if levenshtein(norm_full, sub) <= 2:
                                return m['member_id'], 'R-43'
                            if levenshtein(norm_rev, sub) <= 2:
                                return m['member_id'], 'R-43'

        return None, 'no_match'

    # Use previous credits (R-47) BEFORE bank payments
    allocations_out = []

    for mid in sorted(credits_prev.keys()):
        credit_amt = credits_prev[mid]
        if credit_amt <= 0:
            continue
        oi_list = get_member_open_items(mid)
        remaining = credit_amt
        for key, item in oi_list:
            if remaining <= 0:
                break
            pay = round2(min(remaining, item['amount_open']))
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
            allocations_out.append({
                'booking_id': '', 'date': f"{year}-01-01",
                'member_id': mid, 'rule': 'R-47',
                'item_year': item['year'], 'item_kind': item['kind'],
                'amount': fmt(pay),
            })
        credits_prev[mid] = remaining if remaining > 0 else 0

    unmatched_out = []
    returned_bookings = {}

    def reverse_payment(orig_bid, return_bid, return_date):
        allocs_to_reverse = [a for a in allocations_out if a['booking_id'] == orig_bid]
        member_ids_reversed = set()
        for alloc in allocs_to_reverse:
            mid = alloc.get('member_id')
            if mid:
                member_ids_reversed.add(mid)
                for k, item in open_items.items():
                    if item['member_id'] == mid and item['year'] == alloc['item_year'] and item['kind'] == alloc['item_kind']:
                        pay = float(alloc['amount'])
                        item['amount_open'] = round2(item['amount_open'] + pay)
                        break
        for alloc in list(allocations_out):
            if alloc['booking_id'] == orig_bid:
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
        amount = bl['amount']

        if bl.get('is_return', False) or amount < 0:
            ref = bl.get('reference', '')
            return_match = re.search(r'RETURN\s+([A-Za-z0-9_]+)', ref, re.IGNORECASE)
            if return_match:
                orig_bid = return_match.group(1)
                if orig_bid in returned_bookings:
                    unmatched_out.append({
                        'booking_id': bid, 'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'amount': fmt(abs(amount)), 'sender': bl.get('sender', ''),
                        'reference': ref, 'reason': 'unknown_return',
                    })
                    continue
                if orig_bid not in returned_bookings:
                    unmatched_out.append({
                        'booking_id': bid, 'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'amount': fmt(abs(amount)), 'sender': bl.get('sender', ''),
                        'reference': ref, 'reason': 'unknown_return',
                    })
                    continue
                member_ids_reversed = reverse_payment(orig_bid, bid, bl['date'])
                returned_bookings[orig_bid] = member_ids_reversed
            else:
                if bid in returned_bookings:
                    continue
                matched_orig = None
                for rb_bid in list(returned_bookings.keys()):
                    if rb_bid in ref:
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

        result = match_reference(bl.get('reference', ''), bl.get('sender', ''), bl.get('sender_iban', ''))
        matched, rule = result

        if matched is None:
            unmatched_out.append({
                'booking_id': bid,
                'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                'amount': fmt(amount), 'sender': bl.get('sender', ''),
                'reference': bl.get('reference', ''), 'reason': rule,
            })
            continue

        if rule == 'R-45':
            member_ids_list = matched
            remaining = amount
            for idx, mid in enumerate(member_ids_list):
                oi_list = get_member_open_items(mid)
                for key, item in oi_list:
                    if remaining <= 0:
                        break
                    pay = round2(min(remaining, item['amount_open']))
                    if pay <= 0:
                        continue
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
                    allocations_out.append({
                        'booking_id': bid,
                        'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'member_id': mid, 'rule': 'R-45',
                        'item_year': item['year'], 'item_kind': item['kind'],
                        'amount': fmt(pay),
                    })
                if remaining <= 0:
                    break
            if remaining > 0 and member_ids_list:
                last_mid = member_ids_list[-1]
                credits_prev[last_mid] = credits_prev.get(last_mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': last_mid, 'rule': 'R-45',
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = member_ids_list
        elif rule == 'R-41':
            fid = matched
            if fid not in family_members:
                unmatched_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'amount': fmt(amount), 'sender': bl.get('sender', ''),
                    'reference': bl.get('reference', ''), 'reason': 'no_match',
                })
                continue
            family_ids_list = sorted(family_members[fid])
            remaining = amount
            for mid in family_ids_list:
                oi_list = get_member_open_items(mid)
                for key, item in oi_list:
                    if remaining <= 0:
                        break
                    pay = round2(min(remaining, item['amount_open']))
                    if pay <= 0:
                        continue
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
                    allocations_out.append({
                        'booking_id': bid,
                        'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'member_id': mid, 'rule': 'R-41',
                        'item_year': item['year'], 'item_kind': item['kind'],
                        'amount': fmt(pay),
                    })
            if remaining > 0:
                first_mid = family_ids_list[0]
                credits_prev[first_mid] = credits_prev.get(first_mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': first_mid, 'rule': 'R-41',
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = family_ids_list
        else:
            mid = matched
            oi_list = get_member_open_items(mid)
            remaining = amount
            for key, item in oi_list:
                if remaining <= 0:
                    break
                pay = round2(min(remaining, item['amount_open']))
                if pay <= 0:
                    continue
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': mid, 'rule': rule,
                    'item_year': item['year'], 'item_kind': item['kind'],
                    'amount': fmt(pay),
                })
            if remaining > 0:
                credits_prev[mid] = credits_prev.get(mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': mid, 'rule': rule,
                    'item_year': year, 'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
            returned_bookings[bid] = [mid]

    # Re-use credits again after bank lines (R-47)
    for mid in sorted(credits_prev.keys()):
        credit_amt = credits_prev[mid]
        if credit_amt <= 0:
            continue
        oi_list = get_member_open_items(mid)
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
                'booking_id': '', 'date': today.isoformat(),
                'member_id': mid, 'rule': 'R-47',
                'item_year': item['year'], 'item_kind': item['kind'],
                'amount': fmt(pay),
            })
        credits_prev[mid] = remaining if remaining > 0 else 0

    #

    # STEP 7: Bookkeeping (R-50, R-51)
    journal_entries = []
    entry_id = 0

    def add_journal(date_str, debit, credit, amount, text):
        nonlocal entry_id
        if amount == 0:
            return
        entry_id += 1
        journal_entries.append({
            'entry_id': entry_id, 'date': date_str,
            'debit': debit, 'credit': credit,
            'amount': fmt(amount), 'text': text,
        })

    # Opening balances from opening_balances.csv
    for ob in opening_balances_raw:
        acct = ob['account']
        bal = float(ob['balance'])
        if bal > 0:
            add_journal(f"{year}-01-01", acct, '9100', bal, 'Opening balance')
        elif bal < 0:
            add_journal(f"{year}-01-01", '9100', acct, abs(bal), 'Opening balance')

    # Fee items for current year only -> 1100 / 3000
    for key, item in open_items.items():
        if item['kind'] == 'fee' and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3000', item['amount_original'], f"Fee {item['year']} {item['member_id']}")

    # Reminder/return fees for current year only -> 1100 / 3100
    for key, item in open_items.items():
        if item['kind'] in ('reminder_fee', 'return_fee') and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3100', item['amount_original'],
                       f"{'Reminder' if item['kind'] == 'reminder_fee' else 'Return'} fee {item['member_id']}")

    # Event fees for current year only -> 1100 / 3200
    for key, item in open_items.items():
        if item['kind'] == 'event' and item['year'] == year and item['amount_original'] > 0:
            add_journal(item['date'], '1100', '3200', item['amount_original'], f"Event {item.get('event_id', '')} {item['member_id']}")

    # Payments -> 1020 / 1100
    for alloc in allocations_out:
        if alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45') and alloc.get('item_kind') != 'credit':
            bid = alloc['booking_id']
            amt = float(alloc['amount'])
            if amt > 0:
                add_journal(alloc['date'], '1020', '1100', amt, f"Payment {bid}")

    # Credits from payments -> 1020 / 2000
    for alloc in allocations_out:
        if alloc.get('item_kind') == 'credit':
            bid = alloc['booking_id']
            amt = float(alloc['amount'])
            if amt > 0:
                add_journal(alloc['date'], '1020', '2000', amt, f"Credit {bid}")

    # Credit used (R-47) -> 2000 / 1100
    for alloc in allocations_out:
        if alloc['rule'] == 'R-47':
            mid = alloc['member_id']
            amt = float(alloc['amount'])
            if amt > 0:
                add_journal(alloc['date'], '2000', '1100', amt, f"Credit used {mid}")

    # Expenses
    for exp in expenses_raw:
        acct = exp['account']
        amt = float(exp['amount'])
        paid_from = exp.get('paid_from', 'bank')
        receipt_id = exp['receipt_id']
        text = exp.get('text', '')
        exp_date = parse_date(exp['date'])
        date_str = exp_date.isoformat() if exp_date else ''
        credit_acct = '1000' if paid_from == 'cash' else '1020'
        add_journal(date_str, acct, credit_acct, amt, f"Receipt {receipt_id} {text}")

    # Unmatched receipts -> 1020 / 2100
    matched_booking_ids = set()
    for alloc in allocations_out:
        if alloc.get('booking_id'):
            matched_booking_ids.add(alloc['booking_id'])
    for bl in bank_lines:
        bid = bl['booking_id']
        if bid not in matched_booking_ids and bl['amount'] > 0:
            ref = bl.get('reference', '')
            member_ids_found = extract_member_ids_in_reference(ref)
            if not member_ids_found:
                add_journal(bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                           '1020', '2100', bl['amount'], f"Unassigned {bid}")

    # Returns (R-48) -> reverse entries 5, 6, 8
    for bid_reversed, member_ids_set in returned_bookings.items():
        if bid_reversed == '' or bid_reversed is None:
            continue
        orig_allocs = [a for a in allocations_out if a['booking_id'] == bid_reversed]
        if not orig_allocs:
            continue
        return_date_str = ''
        for bl in bank_lines:
            if bl['booking_id'] == bid_reversed:
                continue
            ref = bl.get('reference', '')
            if re.search(r'RETURN\s+' + re.escape(bid_reversed), ref, re.IGNORECASE):
                return_date_str = bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date'])
                break
        if not return_date_str:
            return_date_str = today.isoformat()
        for alloc in orig_allocs:
            if alloc.get('item_kind') == 'credit':
                amt = float(alloc['amount'])
                if amt > 0:
                    add_journal(return_date_str, '2000', '1020', amt, f"Return {alloc['booking_id']}")
            elif alloc.get('item_kind') != 'credit' and alloc['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45'):
                amt = float(alloc['amount'])
                if amt > 0:
                    add_journal(return_date_str, '1100', '1020', amt, f"Return {alloc['booking_id']}")

    # Guest event fees -> 1000 / 3200
    for event_id, event in events_map.items():
        event_date = parse_date(event['date'])
        if event_date is None or event_date > today:
            continue
        regs = [r for r in registrations_raw if r['event_id'] == event_id]
        for reg in regs:
            member_id = reg.get('member_id', '')
            if not member_id:
                guest_name = reg.get('guest_name', '')
                if guest_name:
                    reg_id = reg['reg_id']
                    status, price = ('place', 0)
                    for ep in event_participants:
                        if ep['reg_id'] == reg_id:
                            status, price_str = ep['status'], ep['fee']
                            price = float(price_str)
                            break
                    if status in ('place', 'cancelled_late') and price > 0:
                        add_journal(event_date.isoformat(), '1000', '3200', price,
                                   f"Event {event_id} guest {reg_id}")

    journal_entries.sort(key=lambda x: (x['date'], x['entry_id']))
    for i, je in enumerate(journal_entries):
        je['entry_id'] = i + 1

    # STEP 8: Reminders (R-60 to R-63)
    reminder_blocks_set = set()
    for rb in reminder_blocks_raw:
        reminder_blocks_set.add(rb['member_id'])

    reminders_list = []
    letters_dir = os.path.join(output_dir, 'letters')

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
        open_items_for_member = get_member_open_items(mid)
        open_amount = sum(float(item['amount_open']) for _, item in open_items_for_member)
        if open_amount < 5.00:
            continue
        year_fee_items = [(k, i) for k, i in open_items.items()
                         if i['member_id'] == mid and i['year'] == year and i['kind'] == 'fee' and i['amount_open'] > 0]
        if not year_fee_items:
            continue
        joined = parse_date(m.get('joined', ''))
        if joined and joined > due_date:
            join_plus_30 = joined + timedelta(days=30)
            overdue_days = (today - join_plus_30).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 0:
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
        reminders_list.append({
            'member_id': mid, 'year': year, 'level': new_level,
            'open_amount': fmt(open_amount - reminder_fee if reminder_fee > 0 else open_amount),
            'fee': fmt(reminder_fee),
        })
        first_name = m.get('first_name', '')
        last_name = m.get('last_name', '')
        street = m.get('street', '')
        zip_code = m.get('zip', '')
        city = m.get('city', '')
        open_items_text = ""
        for key, item in open_items.items():
            if item['member_id'] == mid and item['amount_open'] > 0:
                open_items_text += f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}\n"
        level_text = ""
        if new_level == 1:
            level_text = "Please pay within 30 days."
        elif new_level == 2:
            level_text = "Please pay within 14 days."
        else:
            level_text = "This is our final notice. Please pay within 10 days."
        total_val = open_amount
        letter_text = f"{first_name} {last_name}\n{street}\n{zip_code} {city}\n\n"
        letter_text += f"Reminder {new_level} for the membership fee {year}\n\n"
        letter_text += f"Dear {first_name} {last_name},\n\n"
        letter_text += "according to our records the following amounts are still open:\n"
        letter_text += open_items_text
        if reminder_fee > 0:
            letter_text += f"  {year} reminder_fee {fmt(reminder_fee)}\n"
        letter_text += f"\nTotal: {fmt(total_val)}\n\n"
        letter_text += f"{level_text}\n\n"
        letter_text += "SC Example, treasurer\n"
        write_text_file(os.path.join(letters_dir, f"{mid}.txt"), letter_text)


    # STEP 9: Direct debit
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
    for mid, mand in active_mandates.items():
        owed_amount = 0.0
        for key, item in open_items.items():
            if item['member_id'] == mid and item['amount_open'] > 0:
                owed_amount += item['amount_open']
        if owed_amount <= 0:
            continue
        if mid in returned_bookings.values():
            continue
        has_prev = any(c['mandate_id'] == mand['mandate_id'] for c in collections_prev_raw)
        seq = 'RCUR' if has_prev else 'FRST'
        collections_list.append({'mandate_id': mand['mandate_id'], 'member_id': mid, 'sequence': seq, 'amount': fmt(owed_amount)})
    collections_list.sort(key=lambda x: (x['sequence'], x['member_id']))
    if collections_list:
        frst = [c for c in collections_list if c['sequence'] == 'FRST']
        rcur = [c for c in collections_list if c['sequence'] == 'RCUR']
        xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">', '  <CstmrDrctDbtTxInf>', '    <GrpHdr>', f'      <MsgId>DD-{year}-{config["collection_date"]}</MsgId>', f'      <CreDtTm>{today_str}T00:00:00</CreDtTm>', f'      <NbOfTxs>{len(collections_list)}</NbOfTxs>', f'      <CtrlSum>{fmt(sum(float(c["amount"]) for c in collections_list))}</CtrlSum>', '    </GrpHdr>']
        for seq_type, txs in [('FRST', frst), ('RCUR', rcur)]:
            if not txs: continue
            xml_parts.extend(['    <PmtInf>', f'      <PmtInfId>{seq_type}-{year}</PmtInfId>', f'      <PmtMtd>SEPA</PmtMtd>', f'      <BtchBookg>false</BtchBookg>', f'      <NbOfTxs>{len(txs)}</NbOfTxs>', f'      <CtrlSum>{fmt(sum(float(c["amount"]) for c in txs))}</CtrlSum>', '      <PmtInfAttributes>', f'        <SeqTp>{seq_type}</SeqTp>', '      </PmtInfAttributes>', f'      <ReqdColltnDt>{config["collection_date"]}</ReqdColltnDt>', '      <Cdtr>', f'        <Nm>{creditor["name"]}</Nm>', '      </Cdtr>', '      <CdtrAcct>', '        <Id>', f'          <IBAN>{creditor["iban"]}</IBAN>', '        </Id>', '      </CdtrAcct>', '      <CdtrAgt>', '        <FinInstnId>', '          <BIC>FIXME</BIC>', '        </FinInstnId>', '      </CdtrAgt>', '      <CdtrScmId>', f'        <Id>{creditor["creditor_id"]}</Id>', '      </CdtrScmId>'])
            for c in sorted(txs, key=lambda x: x['member_id']):
                mid = c['member_id']
                m = member_by_id.get(mid, {})
                fname = m.get('first_name', '')
                lname = m.get('last_name', '')
                xml_parts.extend(['      <DrctDbtTxInf>', '        <RmtId>', f'          <EndToEndId>{mid}-{year}</EndToEndId>', '        </RmtId>', f'        <InstdAmt Ccy="CHF">{c["amount"]}</InstdAmt>', '        <DrctDbtTx>', f'          <MndtId>{c["mandate_id"]}-{year}</MndtId>', f'          <DtOfSgntr>{today_str}</DtOfSgntr>', '        </DrctDbtTx>', '        <Dbtr>', f'          <Nm>{fname} {lname}</Nm>', '        </Dbtr>', '        <DbtrAcct>', '          <Id>', f'            <IBAN>{m.get("iban", "")}</IBAN>', '          </Id>', '        </DbtrAcct>', '        <DbtrAgt>', '          <FinInstnId>', '            <BIC>FIXME</BIC>', '          </FinInstnId>', '        </DbtrAgt>', '      </DrctDbtTxInf>'])
            xml_parts.append('    </PmtInf>')
        xml_parts.extend(['  </CstmrDrctDbtTxInf>', '</Document>'])
        write_text_file(os.path.join(output_dir, 'pain008.xml'), '
'.join(xml_parts) + '
')

    # STEP 10: Privacy
    privacy_log = []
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
            member_row = {k: str(v) if v is not None else '' for k, v in members[mid].items()}
            changes_rows = [dict(ae) for ae in audit_entries if ae['member_id'] == mid]
            fees_rows_member = [dict(f) for f in fees_rows if f['member_id'] == mid]
            allocs_rows_member = [dict(a) for a in allocations_out if a.get('member_id') == mid]
            oi_rows_member = []
            for key, item in open_items.items():
                if item['member_id'] == mid:
                    oi_rows_member.append({'member_id': item['member_id'], 'year': item['year'], 'kind': item['kind'], 'date': item['date'], 'amount_original': fmt(item['amount_original']), 'amount_open': fmt(item['amount_open'])})
            reminders_rows_member = [dict(r) for r in reminders_list if r['member_id'] == mid]
            events_rows_member = [dict(e) for e in event_participants if e['member_id'] == mid]
            privacy_data = {'member': member_row, 'changes': changes_rows, 'fees': fees_rows_member, 'allocations': allocs_rows_member, 'open_items': oi_rows_member, 'reminders': reminders_rows_member, 'events': events_rows_member}
            write_json_file(os.path.join(privacy_dir, f"{mid}.json"), privacy_data)
            privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'done'})
        elif req_type == 'delete':
            m = member_by_id[mid]
            left_date = parse_date(m.get('left', ''))
            if left_date and left_date <= req_date:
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
                    privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'deleted'})
                else:
                    privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'refused_open_items'})
            else:
                privacy_log.append({'request_id': req_id, 'date': pr['date'], 'member_id': mid, 'type': req_type, 'result': 'refused_member_active'})
