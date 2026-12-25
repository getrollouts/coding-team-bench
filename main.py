#!/usr/bin/env python3
import sys, os, csv, json, re, math
from collections import defaultdict
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET
import unicodedata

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
    t = t.replace(chr(228), 'ae').replace(chr(246), 'oe').replace(chr(252), 'ue').replace(chr(223), 'ss')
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
    lines = []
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
            lines.append({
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
    return lines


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
        age_at = date(birth_date.year + 18, birth_date.month, birth_date.day)
        if target_date < age_at:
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
    original_statuses = {}
    for m in members_raw:
        members[m['member_id']] = dict(m)
        original_statuses[m['member_id']] = m.get('status', 'regular')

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
            fee_h1 = fees_config.get(class_h1, 0) / 2
        else:
            class_h1 = ''
            fee_h1 = 0.0
        if h2_active:
            class_h2 = get_fee_class_for_date(m, h2_start, member_changes_map)
            fee_h2 = fees_config.get(class_h2, 0) / 2
        else:
            class_h2 = ''
            fee_h2 = 0.0

        fee_h1 = round2(fee_h1)
        fee_h2 = round2(fee_h2)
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
        regs.sort(key=lambda r: (r.get('registered_at', ''), r.get('cancelled_at', '') or 'ÿ', r['reg_id']))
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
                    elif birth_date and event_date and (event_date - birth_date).days // 365 < 12:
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
                    if guest_birth and event_date and (event_date - guest_birth).days // 365 < 12:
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

    # STEP 6: Bank lines (R-40 to R-45, R-47, R-48)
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
            pattern = re.compile(r'' + kw + r'', re.IGNORECASE)
            if pattern.search(reference):
                fm = re.search(r'' + kw + r'\s+(\S+)', reference, re.IGNORECASE)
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
                allocs_to_reverse = [a for a in allocations_out if a['booking_id'] == orig_bid]
                member_ids_reversed = set()
                for alloc in allocs_to_reverse:
                    mid = alloc.get('member_id')
                    if mid:
                        member_ids_reversed.add(mid)
                        for k, item in open_items.items():
                            if item['member_id'] == mid and item['year'] == alloc['item_year'] and item['kind'] == alloc['item_kind']:
                item['amount_open'] = round2(item['amount_open'] - pay)
                                break
                for alloc in list(allocations_out):
                    if alloc['booking_id'] == orig_bid and alloc.get('item_kind') == 'credit':
                        allocations_out.remove(alloc)
                returned_bookings[orig_bid] = list(member_ids_reversed)
                if member_ids_reversed:
                    min_mid = min(member_ids_reversed)
                    add_item(min_mid, year, 'return_fee', bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']), return_fee_amount)
                    allocations_out.append({
                        'booking_id': bid,
                        'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                        'member_id': min_mid, 'rule': 'R-48',
                        'item_year': year, 'item_kind': 'return_fee',
                        'amount': fmt(return_fee_amount),
                    })
            else:
                if bid in returned_bookings:
                    continue
                matched_orig = None
                for rb_bid in list(returned_bookings.keys()):
                    if rb_bid in ref:
                        matched_orig = rb_bid
                        break
                if matched_orig:
                    allocs_to_reverse = [a for a in allocations_out if a['booking_id'] == matched_orig]
                    member_ids_reversed = set()
                    for alloc in allocs_to_reverse:
                        mid = alloc.get('member_id')
                        if mid:
                            member_ids_reversed.add(mid)
                    returned_bookings[matched_orig] = list(member_ids_reversed)
                    for alloc in list(allocations_out):
                        if alloc['booking_id'] == matched_orig:
                            mid = alloc.get('member_id')
                            if mid:
                                for k, item in open_items.items():
                                    if item['member_id'] == mid and item['year'] == alloc['item_year'] and item['kind'] == alloc['item_kind']:
                item['amount_open'] = round2(item['amount_open'] - pay)
                                        break
                            allocations_out.remove(alloc)
                    if member_ids_reversed:
                        min_mid = min(member_ids_reversed)
                        add_item(min_mid, year, 'return_fee', bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']), return_fee_amount)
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
...[file continues: call read_file('main.py', 40000) for the next part; total 74894 characters]                remaining = round2(remaining - pay)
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

    # Use credits again (R-47) AFTER bank payments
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
                'booking_id': '', 'date': today_str,
                'member_id': mid, 'rule': 'R-47',
                'item_year': item['year'], 'item_kind': item['kind'],
                'amount': fmt(pay),
            })
        if remaining > 0:
            credits_prev[mid] = remaining
        else:
            credits_prev[mid] = 0

    # STEP 7: Reminders (R-60 to R-63)
    prev_reminders = {}
    for pr in reminders_prev_raw:
        mid = pr['member_id']
        yr = int(pr['year'])
        level = int(pr['level'])
        key = (mid, yr)
        if key not in prev_reminders or level > prev_reminders[key]:
            prev_reminders[key] = level

    reminder_blocks = set()
    for rb in reminder_blocks_raw:
        reminder_blocks.add(rb['member_id'])

    active_mandate_members = set()
    for md in mandates_raw:
        if md.get('status') == 'active' and md.get('signed', ''):
            signed_date = parse_date(md['signed'])
            if signed_date and signed_date <= today:
                mid = md['member_id']
                if mid in member_by_id:
                    member = member_by_id[mid]
                    left_date = parse_date(member.get('left', ''))
                    if not left_date or left_date >= collection_date:
                        active_mandate_members.add(mid)

    reminders_list = []
    for m in members_current:
        mid = m['member_id']
        if mid in reminder_blocks:
            continue
        if mid in active_mandate_members:
            continue
        oi_list = get_member_open_items(mid)
        total_open = sum(item['amount_open'] for _, item in oi_list if item['amount_open'] > 0)
        if total_open < 5.00:
            continue
        joined = parse_date(m.get('joined', ''))
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 0:
            continue
        if overdue_days > 74:
            new_level = 3
        elif overdue_days > 44:
            new_level = 2
        elif overdue_days > 14:
            new_level = 1
        else:
            new_level = 0
        prev_level = prev_reminders.get((mid, year), 0)
        if new_level > prev_level + 1:
            new_level = prev_level + 1
        if new_level <= prev_level:
            continue
        reminder_fee_val = reminder_fees_int.get(new_level, 0)
        if reminder_fee_val > 0:
            add_item(mid, year, 'reminder_fee', today_str, reminder_fee_val)
        oi_list_after = get_member_open_items(mid)
        open_amount_total = sum(item['amount_open'] for _, item in oi_list_after if item['amount_open'] > 0)
        reminders_list.append({
            'member_id': mid, 'year': year, 'level': new_level,
            'open_amount': open_amount_total, 'fee': reminder_fee_val,
        })

    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for rem in reminders_list:
        mid = rem['member_id']
        m = member_by_id[mid]
        level = rem['level']
        year_rem = rem['year']
        open_amount = rem['open_amount']
        fee = rem['fee']
        oi_list = get_member_open_items(mid)
        lines = []
        lines.append(f"{m.get('first_name', '')} {m.get('last_name', '')}")
        lines.append(m.get('street', ''))
        lines.append(f"{m.get('zip', '')} {m.get('city', '')}")
        lines.append('')
        lines.append(f"Reminder {level} for the membership fee {year_rem}")
        lines.append('')
        lines.append(f"Dear {m.get('first_name', '')} {m.get('last_name', '')},")
        lines.append('')
        lines.append('according to our records the following amounts are still open:')
        for _, item in oi_list:
            if item['amount_open'] > 0:
                lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee > 0:
            lines.append(f"  {year_rem} reminder_fee {fmt(fee)}")
        lines.append('')
        total = round2(open_amount + fee)
        lines.append(f"Total: {fmt(total)}")
        lines.append('')
        if level == 1:
            lines.append('Please pay within 30 days.')
        elif level == 2:
            lines.append('Please pay within 14 days.')
        elif level == 3:
            lines.append('This is our final notice. Please pay within 10 days.')
        lines.append('')
        lines.append('SC Example, treasurer')
        lines.append('')
        write_text_file(os.path.join(letters_dir, f'{mid}.txt'), chr(10).join(lines))

    # STEP 8: Direct debit (R-80 to R-82)
    active_mandates = []
    for md in mandates_raw:
        if md.get('status') == 'active' and md.get('signed', ''):
            signed_date = parse_date(md['signed'])
            if signed_date and signed_date <= today:
                mid = md['member_id']
                if mid in member_by_id:
                    member = member_by_id[mid]
                    left_date = parse_date(member.get('left', ''))
                    if not left_date or left_date >= collection_date:
                        active_mandates.append(md)
    member_mandates = defaultdict(list)
    for md in active_mandates:
        member_mandates[md['member_id']].append(md)
    best_mandates = {}
    for mid, mds in member_mandates.items():
        best = sorted(mds, key=lambda x: (x['signed'], x['mandate_id']))[-1]
        best_mandates[mid] = best
    collections_list = []
    for mid, md in best_mandates.items():
        oi_list = get_member_open_items(mid)
        total_open = sum(item['amount_open'] for _, item in oi_list if item['amount_open'] > 0)
        if total_open <= 0:
            continue
        if mid in returned_bookings:
            continue
        collections_prev_mandates = [c for c in collections_prev_raw if c['mandate_id'] == md['mandate_id']]
        seq_type = 'RCUR' if collections_prev_mandates else 'FRST'
        collections_list.append({
            'mandate_id': md['mandate_id'], 'member_id': mid,
            'sequence': seq_type, 'amount': total_open,
            'iban': md['iban'], 'signed': md['signed'],
            'first_name': member_by_id[mid].get('first_name', ''),
            'last_name': member_by_id[mid].get('last_name', ''),
        })
    collections_list.sort(key=lambda x: x['member_id'])

    # STEP 9: Bookkeeping (R-50, R-51)
    journal_entries = []
    def add_journal(date_str, debit, credit, amount, text):
        if isinstance(date_str, date):
            date_str = date_str.isoformat()
        if amount <= 0:
            return
        journal_entries.append({'date': date_str, 'debit': debit, 'credit': credit, 'amount': amount, 'text': text})

    for ob in opening_balances_raw:
        account = ob['account']
        balance = float(ob['balance'])
        if balance > 0:
            add_journal(f"{year}-01-01", account, '9100', balance, 'Opening balance')
        elif balance < 0:
            add_journal(f"{year}-01-01", '9100', account, abs(balance), 'Opening balance')

    for key, item in open_items.items():
        if item['kind'] == 'fee' and item['year'] == year:
            add_journal(item['date'], '1100', '3000', item['amount_original'], f"Fee {year} {item['member_id']}")

    for key, item in open_items.items():
        if item['kind'] in ('reminder_fee', 'return_fee'):
            text = f"Reminder fee {item['member_id']}" if item['kind'] == 'reminder_fee' else f"Return fee {item['member_id']}"
            add_journal(item['date'], '1100', '3100', item['amount_original'], text)

    for key, item in open_items.items():
        if item['kind'] == 'event' and item['member_id']:
            add_journal(item['date'], '1100', '3200', item['amount_original'], f"Event {item['event_id']} {item['member_id']}")

    for alloc in allocations_out:
        bid = alloc.get('booking_id', '')
        if not bid:
            continue
        mid = alloc.get('member_id')
        amount = float(alloc['amount'])
        if amount <= 0:
            continue
        date_str = alloc['date']
        if mid:
            if alloc.get('item_kind') == 'credit':
                add_journal(date_str, '1020', '2000', amount, f"Credit {bid}")
            else:
                add_journal(date_str, '1020', '1100', amount, f"Payment {bid}")
        else:
            add_journal(date_str, '1020', '2100', amount, f"Unassigned {bid}")

    for mid, credit_amt in sorted(credits_prev.items()):
        if credit_amt > 0:
            add_journal(today_str, '2000', '1100', credit_amt, f"Credit used {mid}")

    for exp in expenses_raw:
        account = exp['account']
        amount = float(exp['amount'])
        paid_from = exp.get('paid_from', 'bank')
        receipt_id = exp['receipt_id']
        text = exp.get('text', '')
        date_str = exp['date']
        credit_acc = '1000' if paid_from == 'cash' else '1020'
        add_journal(date_str, account, credit_acc, amount, f"Receipt {receipt_id} {text}")

    for reg in registrations_raw:
        if reg.get('member_id', '') == '' and reg.get('guest_name', ''):
            event_id = reg['event_id']
            if event_id in events_map:
                event = events_map[event_id]
                fee_guest = float(event['fee_guest'])
                guest_birth = parse_date(reg.get('guest_birth_date', ''))
                event_date_obj = parse_date(event['date'])
                if event_date_obj and event_date_obj <= today:
                    if guest_birth and event_date_obj and (event_date_obj - guest_birth).days // 365 < 12:
                        price = 0
                    else:
                        price = fee_guest
                    price = round2(price)
                    if price > 0:
                        add_journal(event['date'], '1000', '3200', price, f"Event {event_id} guest {reg['reg_id']}")

    table_numbers = {'Opening balance': 1, 'Fee ': 2, 'Reminder fee ': 3, 'Return fee ': 3,
                    'Event ': 4, 'Payment ': 5, 'Credit ': 6, 'Credit used ': 7,
                    'Unassigned ': 8, 'Receipt ': 10}
    def journal_sort_key(e):
        tbl_num = 999
        for prefix, num in table_numbers.items():
            if e['text'].startswith(prefix):
                tbl_num = num
                break
        if e['text'].startswith('Event ') and ' guest ' in e['text']:
            tbl_num = 11
        return (e['date'], tbl_num, e['text'])
    journal_entries.sort(key=journal_sort_key)
    for i, entry in enumerate(journal_entries, 1):
        entry['entry_id'] = i

    # STEP 10: Privacy requests (R-90, R-91)
    privacy_log = []
    deleted_members = set()
    privacy_requests_raw.sort(key=lambda r: (r.get('date', ''), r.get('request_id', '')))

    for req in privacy_requests_raw:
        req_id = req['request_id']
        req_date = req['date']
        mid = req['member_id']
        req_type = req['type']
        if mid not in member_by_id:
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                'type': req_type, 'result': 'unknown_member'})
            continue
        if req_type == 'access':
            member_data = member_by_id[mid]
            changes = [a for a in audit_entries if a['member_id'] == mid]
            fees_data = [f for f in fees_rows if f['member_id'] == mid]
            oi_list = get_member_open_items(mid)
            member_reminders = [r for r in reminders_list if r['member_id'] == mid]
            member_events = [ep for ep in event_participants if ep['member_id'] == mid]
            privacy_data = {
                'member': {k: str(v) for k, v in member_data.items()},
                'changes': [{k: str(v) for k, v in c.items()} for c in changes],
                'fees': [{k: str(v) for k, v in f.items()} for f in fees_data],
                'allocations': [],
                'open_items': [{kk: str(vv) if not isinstance(vv, dict) else str(vv.get('amount_open', '')) for kk, vv in item[1].items()} for item in oi_list],
                'reminders': [{k: str(v) for k, v in r.items()} for r in member_reminders],
                'events': [{k: str(v) for k, v in e.items()} for e in member_events],
            }
            os.makedirs(os.path.join(output_dir, 'privacy'), exist_ok=True)
            write_json_file(os.path.join(output_dir, 'privacy', f'{mid}.json'), privacy_data)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                'type': req_type, 'result': 'done'})
        elif req_type == 'delete':
            if mid in deleted_members:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                    'type': req_type, 'result': 'deleted'})
                continue
            member = member_by_id[mid]
            left_date = parse_date(member.get('left', ''))
            if not left_date or left_date > parse_date(req_date):
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                    'type': req_type, 'result': 'refused_member_active'})
                continue
            has_open_items = any(v['amount_open'] > 0 for k, v in open_items.items() if v['member_id'] == mid)
            has_credit = mid in credits_prev and credits_prev[mid] > 0
            if has_open_items or has_credit:
                privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                    'type': req_type, 'result': 'refused_open_items'})
                continue
            deleted_members.add(mid)
            privacy_log.append({'request_id': req_id, 'date': req_date, 'member_id': mid,
                                'type': req_type, 'result': 'deleted'})

    for mid in deleted_members:
        if mid in member_by_id:
            m = member_by_id[mid]
            m['first_name'] = 'deleted'
            m['last_name'] = ''
            m['street'] = ''
            m['zip'] = ''
            m['city'] = ''
            m['email'] = ''
            m['iban'] = ''

    for req in privacy_requests_raw:
        if req['type'] == 'delete' and req['member_id'] in deleted_members:
            audit_entries.append({
                'date': req['date'], 'change_id': req['request_id'],
                'member_id': req['member_id'], 'field': '*',
                'old_value': '', 'new_value': 'deleted',
            })

    # STEP 11: Write output files
    members_fields = ['member_id','first_name','last_name','birth_date','street','zip','city','email','iban','family_id','status','joined','left']
    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_current, members_fields)
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'),
                   [{'member_id_a': d['member_id_a'], 'member_id_b': d['member_id_b'], 'reason': d['reason']} for d in duplicates_list],
                   ['member_id_a', 'member_id_b', 'reason'])
    write_csv_file(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
                   ['change_id', 'member_id', 'field', 'reason'])
    write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_entries,
                   ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    write_csv_file(os.path.join(output_dir, 'fees.csv'), fees_rows,
                   ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                    'discount', 'family_reduction', 'fee'])
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), allocations_out,
                   ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched_out,
                   ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    credits_list = []
    for mid, amt in credits_prev.items():
        if amt > 0:
            credits_list.append({'member_id': mid, 'amount': fmt(float(amt))})
    credits_list.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_list,
                   ['member_id', 'amount'])

    owed_list = []
    for m in members_current:
        mid = m['member_id']
        total_owed = sum(v['amount_open'] for k, v in open_items.items() if v['member_id'] == mid and v['amount_open'] > 0)
        if total_owed > 0:
            owed_list.append({'member_id': mid, 'amount': fmt(total_owed)})
    owed_list.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_list,
                   ['member_id', 'amount'])

    def item_sort_key(item):
        return (item['member_id'], item['year'],
                ['fee','event','return_fee','reminder_fee'].index(item['kind']) if item['kind'] in ['fee','event','return_fee','reminder_fee'] else 999,
                item['date'])
    open_items_list = []
    for key, item in open_items.items():
        if item['amount_open'] > 0:
            open_items_list.append({
                'member_id': item['member_id'], 'year': item['year'],
                'kind': item['kind'], 'date': item['date'],
                'amount_original': fmt(item['amount_original']),
                'amount_open': fmt(item['amount_open']),
            })
    open_items_list.sort(key=item_sort_key)
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_list,
                   ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    write_csv_file(os.path.join(output_dir, 'journal.csv'),
                   [{'entry_id': e['entry_id'], 'date': e['date'], 'debit': e['debit'],
                     'credit': e['credit'], 'amount': fmt(e['amount']), 'text': e['text']} for e in journal_entries],
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    account_debit = defaultdict(float)
    account_credit = defaultdict(float)
    for entry in journal_entries:
        account_debit[entry['debit']] += entry['amount']
        account_credit[entry['credit']] += entry['amount']
    all_accounts = set(account_debit.keys()) | set(account_credit.keys())
    trial_balance = []
    for account in sorted(all_accounts):
        d = account_debit.get(account, 0)
        c = account_credit.get(account, 0)
        trial_balance.append({'account': account, 'debit': fmt(d), 'credit': fmt(c), 'balance': fmt(d - c)})
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                   ['account', 'debit', 'credit', 'balance'])

    income = sum(e['amount'] for e in journal_entries if e['credit'] in [str(i) for i in range(3000, 4000)])
    expenses = sum(e['amount'] for e in journal_entries if e['debit'] in [str(i) for i in range(4000, 5000)])
    result_val = round2(income - expenses)
    balances = {}
    for acc in ['1000', '1020', '1100', '2000', '2100']:
        d = account_debit.get(acc, 0)
        c = account_credit.get(acc, 0)
        balances[acc] = round2(d - c)
    write_json_file(os.path.join(output_dir, 'closing.json'), {
        'year': year, 'income': round2(income), 'expenses': round2(expenses),
        'result': result_val, 'balances': balances,
    })

    if collections_list:
        frst = [c for c in collections_list if c['sequence'] == 'FRST']
        rcur = [c for c in collections_list if c['sequence'] == 'RCUR']
        ctrl_sum = round2(sum(c['amount'] for c in frst) + sum(c['amount'] for c in rcur))
        all_txs = frst + rcur
        xml_lines = []
        xml_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
        xml_lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
        xml_lines.append('  <GrpHdr>')
        xml_lines.append(f'    <MsgId>DD-{year}-{collection_date}</MsgId>')
        xml_lines.append(f'    <CreDtTm>{today_str}T00:00:00</CreDtTm>')
        xml_lines.append(f'    <NbOfTxs>{len(all_txs)}</NbOfTxs>')
        xml_lines.append(f'    <CtrlSum>{fmt(ctrl_sum)}</CtrlSum>')
        xml_lines.append(f'    <InitgPty>')
        xml_lines.append(f'      <Nm>{creditor["name"]}</Nm>')
        xml_lines.append('    </InitgPty>')
        xml_lines.append('  </GrpHdr>')
        if frst:
            xml_lines.append('  <PmtInf>')
            xml_lines.append(f'    <PmtInfId>DD-{year}-FRST</PmtInfId>')
            xml_lines.append('    <PmtMtd>TRF</PmtMtd>')
            xml_lines.append('    <BtchBookg>false</BtchBookg>')
            xml_lines.append(f'    <NbOfTxs>{len(frst)}</NbOfTxs>')
            xml_lines.append(f'    <CtrlSum>{fmt(sum(c["amount"] for c in frst))}</CtrlSum>')
            xml_lines.append('    <PmtInfAttr>')
            xml_lines.append(f'      <ReqdColltnDt>{collection_date}</ReqdColltnDt>')
            xml_lines.append('    </PmtInfAttr>')
            for c in frst:
                xml_lines.append('    <DrctDbtTxInf>')
                xml_lines.append('      <PmtId>')
                xml_lines.append(f'        <EndToEndId>{c["member_id"]}-{year}</EndToEndId>')
                xml_lines.append('      </PmtId>')
                xml_lines.append(f'      <InstdAmt Ccy="CHF">{fmt(c["amount"])}</InstdAmt>')
                xml_lines.append('      <MndtId>')
                xml_lines.append(f'        <Nm>{c["mandate_id"]}</Nm>')
                xml_lines.append('      </MndtId>')
                xml_lines.append(f'      <DtOfSgntr>{c["signed"]}</DtOfSgntr>')
                xml_lines.append('      <Dbtr>')
                xml_lines.append(f'        <Nm>{c["first_name"]} {c["last_name"]}</Nm>')
                xml_lines.append('      </Dbtr>')
                xml_lines.append('      <DbtrAgt>')
                xml_lines.append('        <FinInstnId>')
                xml_lines.append('          <Id>')
                xml_lines.append('            <Othr>')
                xml_lines.append('              <Id>UNKNOWN</Id>')
                xml_lines.append('            </Othr>')
                xml_lines.append('          </Id>')
                xml_lines.append('        </FinInstnId>')
                xml_lines.append('      </DbtrAgt>')
                xml_lines.append('      <CdtrAgt>')
                xml_lines.append('        <FinInstnId>')
                xml_lines.append('          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>{creditor["creditor_id"]}</Id>')
                xml_lines.append('            </Othr>')
                xml_lines.append('          </Id>')
                xml_lines.append('        </FinInstnId>')
                xml_lines.append('      </CdtrAgt>')
                xml_lines.append('      <Cdtr>')
                xml_lines.append(f'        <Nm>{creditor["name"]}</Nm>')
                xml_lines.append('      </Cdtr>')
                xml_lines.append('      <CdtrAcct>')
                xml_lines.append('        <Id>')
                xml_lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
                xml_lines.append('        </Id>')
                xml_lines.append('      </CdtrAcct>')
                xml_lines.append('      <DbtrAcct>')
                xml_lines.append('        <Id>')
                xml_lines.append(f'          <IBAN>{c["iban"]}</IBAN>')
                xml_lines.append('        </Id>')
                xml_lines.append('      </DbtrAcct>')
                xml_lines.append('      <RmtInf>')
                xml_lines.append(f'        <Ustrd>DD {c["member_id"]} {year}</Ustrd>')
                xml_lines.append('      </RmtInf>')
                xml_lines.append('    </DrctDbtTxInf>')
            xml_lines.append('  </PmtInf>')
        if rcur:
            xml_lines.append('  <PmtInf>')
            xml_lines.append(f'    <PmtInfId>DD-{year}-RCUR</PmtInfId>')
            xml_lines.append('    <PmtMtd>TRF</PmtMtd>')
            xml_lines.append('    <BtchBookg>false</BtchBookg>')
            xml_lines.append(f'    <NbOfTxs>{len(rcur)}</NbOfTxs>')
            xml_lines.append(f'    <CtrlSum>{fmt(sum(c["amount"] for c in rcur))}</CtrlSum>')
            xml_lines.append('    <PmtInfAttr>')
            xml_lines.append(f'      <ReqdColltnDt>{collection_date}</ReqdColltnDt>')
            xml_lines.append('    </PmtInfAttr>')
            for c in rcur:
                xml_lines.append('    <DrctDbtTxInf>')
                xml_lines.append('      <PmtId>')
                xml_lines.append(f'        <EndToEndId>{c["member_id"]}-{year}</EndToEndId>')
                xml_lines.append('      </PmtId>')
                xml_lines.append(f'      <InstdAmt Ccy="CHF">{fmt(c["amount"])}</InstdAmt>')
                xml_lines.append('      <MndtId>')
                xml_lines.append(f'        <Nm>{c["mandate_id"]}</Nm>')
                xml_lines.append('      </MndtId>')
                xml_lines.append(f'      <DtOfSgntr>{c["signed"]}</DtOfSgntr>')
                xml_lines.append('      <Dbtr>')
                xml_lines.append(f'        <Nm>{c["first_name"]} {c["last_name"]}</Nm>')
                xml_lines.append('      </Dbtr>')
                xml_lines.append('      <DbtrAgt>')
                xml_lines.append('        <FinInstnId>')
                xml_lines.append('          <Id>')
                xml_lines.append('            <Othr>')
                xml_lines.append('              <Id>UNKNOWN</Id>')
                xml_lines.append('            </Othr>')
                xml_lines.append('          </Id>')
                xml_lines.append('        </FinInstnId>')
                xml_lines.append('      </DbtrAgt>')
                xml_lines.append('      <CdtrAgt>')
                xml_lines.append('        <FinInstnId>')
                xml_lines.append('          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>{creditor["creditor_id"]}</Id>')
                xml_lines.append('            </Othr>')
                xml_lines.append('          </Id>')
                xml_lines.append('        </FinInstnId>')
                xml_lines.append('      </CdtrAgt>')
                xml_lines.append('      <Cdtr>')
                xml_lines.append(f'        <Nm>{creditor["name"]}</Nm>')
                xml_lines.append('      </Cdtr>')
                xml_lines.append('      <CdtrAcct>')
                xml_lines.append('        <Id>')
                xml_lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
                xml_lines.append('        </Id>')
                xml_lines.append('      </CdtrAcct>')
                xml_lines.append('      <DbtrAcct>')
                xml_lines.append('        <Id>')
                xml_lines.append(f'          <IBAN>{c["iban"]}</IBAN>')
                xml_lines.append('        </Id>')
                xml_lines.append('      </DbtrAcct>')
                xml_lines.append('      <RmtInf>')
                xml_lines.append(f'        <Ustrd>DD {c["member_id"]} {year}</Ustrd>')
                xml_lines.append('      </RmtInf>')
                xml_lines.append('    </DrctDbtTxInf>')
            xml_lines.append('  </PmtInf>')
        xml_lines.append('</Document>')
        write_text_file(os.path.join(output_dir, 'pain008.xml'), chr(10).join(xml_lines) + chr(10))

    write_csv_file(os.path.join(output_dir, 'collections.csv'),
                   [{'mandate_id': c['mandate_id'], 'member_id': c['member_id'],
                     'sequence': c['sequence'], 'amount': fmt(c['amount'])} for c in collections_list],
                   ['mandate_id', 'member_id', 'sequence', 'amount'])

    event_participants.sort(key=lambda x: (x['event_id'], x.get('registered_at', ''), x['reg_id']))
    for ep in event_participants:
        ep.pop('registered_at', None)
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants,
                   ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])
    events_summary.sort(key=lambda x: x['event_id'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                   ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                    'income_members', 'income_guests'])

    members_on_today = [m for m in members_current if not parse_date(m.get('left', '')) or parse_date(m.get('left', '')) > today]
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    for m in members_on_today:
        cls = get_fee_class_for_date(m, today, member_changes_map)
        members_by_class[cls] = members_by_class.get(cls, 0) + 1

    joined_in_year = sum(1 for m in members_current if parse_date(m.get('joined', '')) and parse_date(m['joined']).year == year)
    left_in_year = sum(1 for m in members_current if parse_date(m.get('left', '')) and parse_date(m['left']).year == year)
    fees_billed = sum(float(f['fee']) for f in fees_rows)
    fees_collected = sum(item['amount_original'] - item['amount_open'] for k, item in open_items.items()
                         if item['kind'] == 'fee' and item['year'] == year)
    open_total = sum(v['amount_open'] for v in open_items.values() if v['amount_open'] > 0)
    open_previous_years = sum(v['amount_open'] for k, v in open_items.items()
                             if v['amount_open'] > 0 and v['year'] < year)
    event_income = sum(e['amount'] for e in journal_entries if e['credit'] == '3200' and 'Event ' in e['text'] and ' guest ' not in e['text'])
    unassigned_receipts = sum(e['amount'] for e in journal_entries if e['credit'] == '2100')

    write_json_file(os.path.join(output_dir, 'report.json'), {
        'year': year, 'members_total': len(members_on_today),
        'members_by_class': members_by_class, 'joined_in_year': joined_in_year,
        'left_in_year': left_in_year, 'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected), 'open_total': round2(open_total),
        'open_previous_years': round2(open_previous_years),
        'event_income': round2(event_income), 'unassigned_receipts': round2(unassigned_receipts),
    })

    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                   ['request_id', 'date', 'member_id', 'type', 'result'])

    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders_list,
                   ['member_id', 'year', 'level', 'open_amount', 'fee'])

    if mode == 'serve':
        start_server(input_dir, output_dir, port)

def start_server(input_dir, output_dir, port):
    from http.server import HTTPServer, BaseHTTPRequestHandler
    with open(os.path.join(output_dir, 'members_current.csv'), encoding='utf-8') as f:
        members = list(csv.DictReader(f))
    with open(os.path.join(output_dir, 'open_items.csv'), encoding='utf-8') as f:
        open_items_data = list(csv.DictReader(f))
    with open(os.path.join(output_dir, 'report.json'), encoding='utf-8') as f:
        report = json.load(f)
    with open(os.path.join(output_dir, 'owed.csv'), encoding='utf-8') as f:
        owed = {row['member_id']: float(row['amount']) for row in csv.DictReader(f)}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
            elif self.path.startswith('/members/'):
                member_id = self.path.split('/')[-1]
                member = next((m for m in members if m['member_id'] == member_id), None)
                if member:
                    resp = dict(member)
                    resp['owed'] = owed.get(member_id, 0)
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(resp).encode())
                else:
                    self.send_response(404)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "not found"}).encode())
            elif self.path == '/open_items':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(open_items_data).encode())
            elif self.path == '/report':
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(report).encode())
            else:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "not found"}).encode())
        def log_message(self, format, *args):
            pass

    server = HTTPServer(('127.0.0.1', port), Handler)
    print(f"Server running on port {port}")
    server.serve_forever()

if __name__ == '__main__':
    main()
