# Club administration system - full version
import sys, os, csv, json, re, math
from collections import defaultdict
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET
import unicodedata

def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{val:.2f}"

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

def normalize_text(text):
    if not text:
        return ''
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
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')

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

def get_fee_class_for_date(member, target_date, fees_config):
    """R-20: Determine fee class for a member on a given date, considering status changes."""
    status = member.get('status', 'regular')
    birth_date = parse_date(member.get('birth_date', ''))
    if status == 'honorary':
        return 'honorary'
    if status == 'passive':
        return 'passive'
    if birth_date and (target_date - birth_date).days // 365 < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner':
        return 'pensioner'
    if birth_date and (target_date - birth_date).days // 365 >= 65:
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

    # Load config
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

    # Load all inputs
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

    # ============================================================
    # STEP 1: Apply member changes (R-10)
    # ============================================================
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
        if field not in valid_fields or field == 'member_id':
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue
        old_value = members[mid].get(field, '')
        members[mid][field] = new_value if new_value else ''
        audit_entries.append({'date': change['date'], 'change_id': cid, 'member_id': mid,
                              'field': field, 'old_value': old_value, 'new_value': new_value})

    members_current = sorted(members.values(), key=lambda m: m['member_id'])
    members_fields = ['member_id','first_name','last_name','birth_date','street','zip','city','email','iban','family_id','status','joined','left']
    member_by_id = {m['member_id']: m for m in members_current}

    # ============================================================
    # STEP 2: Duplicates (R-12) - F-02
    # ============================================================
    duplicates = []
    normalized_names = {}
    for m in members_current:
        mid = m['member_id']
        name = normalize_text(f"{m.get('first_name', '')} {m.get('last_name', '')}")
        normalized_names[mid] = name

    member_ids = sorted(member_by_id.keys())
    for mid_a in member_ids:
        m_a = member_by_id[mid_a]
        for mid_b in member_ids:
            if mid_a >= mid_b:
                continue
            m_b = member_by_id[mid_b]
            reason = None
            if m_a.get('email', '').strip() and m_b.get('email', '').strip():
                if normalize_text(m_a['email']) == normalize_text(m_b['email']):
                    reason = 'email'
            if reason is None:
                if m_a.get('birth_date') and m_b.get('birth_date') and m_a['birth_date'] == m_b['birth_date']:
                    name_a = normalized_names.get(mid_a, '')
                    name_b = normalized_names.get(mid_b, '')
                    if name_a and name_b and levenshtein(name_a, name_b) <= 2:
                        reason = 'name_birth'
            if reason:
                duplicates.append((min(mid_a, mid_b), max(mid_a, mid_b), reason))
    duplicates.sort(key=lambda x: (x[0], x[1]))

    # ============================================================
    # STEP 3: Compute fees (R-20 to R-23) - F-10
    # ============================================================
    # For fee class per half, we need to consider status changes
    # R-21: "The fee for a half is half the annual fee of the class valid on the first day of that half on which the member is a member"
    # R-10: "field = status changes the status from date on (the old status applies until the day before)"
    # So for each half, we need to find the first day the member is a member and check their status on that day

    discount_map = {}
    for d in discounts_raw:
        mid = d['member_id']
        if mid not in discount_map:
            discount_map[mid] = {}
        discount_map[mid][int(d['year'])] = float(d['percent'])

    family_map = defaultdict(list)
    for m in members_current:
        fid = m.get('family_id', '')
        if fid:
            family_map[fid].append(m['member_id'])

    # For each member, build a list of status changes
    def get_status_at_date(member, check_date, changes_for_member):
        """Get the effective status of a member on a given date, considering changes."""
        status = member.get('status', 'regular')
        for c in changes_for_member:
            cdate = parse_date(c['date'])
            if cdate is not None and cdate <= check_date and c['field'] == 'status':
                status = c.get('new_value', '') or status
        return status

    # Collect status changes per member
    status_changes = defaultdict(list)
    for change in sorted(member_changes_raw, key=change_sort_key):
        cdate = parse_date(change['date'])
        if cdate and cdate <= today and change['field'] == 'status':
            status_changes[change['member_id']].append(change)

    fees_rows = []
    member_fees = {}

    for m in members_current:
        mid = m['member_id']
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))
        if not joined:
            continue

        h1_active = False
        h1_class = ''
        fee_h1 = 0.0
        if joined <= date(year, 6, 30):
            if not left or left >= date(year, 1, 1):
                h1_active = True
                first_active_h1 = max(joined, date(year, 1, 1))
                status = get_status_at_date(m, first_active_h1, status_changes.get(mid, []))
                h1_class = get_fee_class_for_date({**m, 'status': status}, first_active_h1, fees_config)
                if h1_class == 'honorary':
                    fee_h1 = 0.0
                else:
                    fee_h1 = round2(fees_config.get(h1_class, 0) / 2)

        h2_active = False
        h2_class = ''
        fee_h2 = 0.0
        if joined <= date(year, 12, 31):
            if not left or left >= date(year, 7, 1):
                h2_active = True
                first_active_h2 = max(joined, date(year, 7, 1))
                status = get_status_at_date(m, first_active_h2, status_changes.get(mid, []))
                h2_class = get_fee_class_for_date({**m, 'status': status}, first_active_h2, fees_config)
                if h2_class == 'honorary':
                    fee_h2 = 0.0
                else:
                    fee_h2 = round2(fees_config.get(h2_class, 0) / 2)

        if not h1_active and not h2_active:
            continue

        discount = 0.0
        if mid in discount_map and year in discount_map[mid]:
            total_fee_raw = fee_h1 + fee_h2
            discount = round2(total_fee_raw * discount_map[mid][year] / 100)

        fee_before_family = round2(fee_h1 + fee_h2 - discount)

        fees_rows.append({
            'member_id': mid,
            'year': year,
            'class_h1': h1_class if h1_active else '',
            'class_h2': h2_class if h2_active else '',
            'fee_h1': fmt(fee_h1),
            'fee_h2': fmt(fee_h2),
            'discount': fmt(discount),
            'family_reduction': '0.00',
            'fee': '0.00',
        })
        member_fees[mid] = {
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'total_before_family': fee_before_family,
            'h1_class': h1_class,
            'h2_class': h2_class,
            'h1_active': h1_active,
            'h2_active': h2_active,
        }

    # Family cap (R-23)
    for fid, mids in family_map.items():
        family_members = []
        for mid in mids:
            if mid in member_fees:
                mf = member_fees[mid]
                total = mf['total_before_family']
                # Honorary counts as 0
                if mf.get('h1_class') == 'honorary' and mf.get('h2_class') == 'honorary':
                    total = 0.0
                family_members.append((mid, total, member_by_id[mid]))

        if not family_members:
            continue

        total_family_fees = sum(f[1] for f in family_members)

        if total_family_fees > family_cap:
            def sort_key(family_entry):
                mid, _, m = family_entry
                bd = m.get('birth_date', '')
                return (bd, mid)
            family_members.sort(key=sort_key, reverse=True)

            reductions = [0.0] * len(family_members)
            remaining = total_family_fees - family_cap

            for i, (mid, total, m) in enumerate(family_members):
                if remaining <= 0:
                    break
                can_reduce = total
                actual_reduce = min(can_reduce, remaining)
                reductions[i] = round2(actual_reduce)
                remaining = round2(remaining - actual_reduce)

            for i, (mid, _, _) in enumerate(family_members):
                if i < len(reductions):
                    member_fees[mid]['family_reduction'] = reductions[i]

    for fr in fees_rows:
        mid = fr['member_id']
        fr_reduction = member_fees[mid].get('family_reduction', 0.0)
        fr['family_reduction'] = fmt(fr_reduction)
        total = round2(member_fees[mid]['total_before_family'] - fr_reduction)
        fr['fee'] = fmt(total)
        member_fees[mid]['final_fee'] = total

    # ============================================================
    # STEP 4: Open items (R-30) - F-24
    # ============================================================
    open_items = {}
    item_id_counter = [0]

    def add_item(mid, item_year, kind, item_date, amount, event_id=""):
        item_id_counter[0] += 1
        key = (mid, item_year, kind, item_date, str(item_id_counter[0]))
        open_items[key] = {
            'member_id': mid,
            'year': item_year,
            'kind': kind,
            'date': item_date,
            'amount_original': amount,
            'amount_open': amount,
            'item_id': str(item_id_counter[0]),
            'event_id': event_id,
        }

    def get_member_open_items(mid):
        """Get open items for a member, ordered by R-30."""
        items = []
        for key, item in open_items.items():
            if item['member_id'] == mid and item['amount_open'] > 0:
                items.append((key, item))
        items.sort(key=lambda x: (x[1]['year'],
                                  ['fee','event','return_fee','reminder_fee'].index(x[1]['kind']) if x[1]['kind'] in ['fee','event','return_fee','reminder_fee'] else 999,
                                  x[1]['date'],
                                  x[1]['item_id']))
        return items

    # Previous open items
    for oi in open_items_prev_raw:
        mid = oi['member_id']
        item_year = int(oi['year'])
        kind = oi['kind']
        amount = float(oi['amount'])
        item_date = date(item_year, 1, 1)
        item_id_counter[0] += 1
        key = (mid, item_year, kind, item_date, str(item_id_counter[0]))
        open_items[key] = {
            'member_id': mid,
            'year': item_year,
            'kind': kind,
            'date': item_date,
            'amount_original': amount,
            'amount_open': amount,
            'item_id': str(item_id_counter[0]),
            'event_id': '',
        }

    # Previous credits
    credits_prev = {}
    for cp in credits_prev_raw:
        mid = cp['member_id']
        amt = float(cp['amount'])
        credits_prev[mid] = amt

    # Fee items for current year
    for m in members_current:
        mid = m['member_id']
        if mid not in member_fees:
            continue
        fee = member_fees[mid]['final_fee']
        if fee > 0:
            joined = parse_date(m.get('joined', ''))
            item_date = date(year, 1, 1)
            if joined and joined > date(year, 1, 1):
                item_date = joined
            add_item(mid, year, 'fee', item_date, fee)

    # ============================================================
    # STEP 5: Events (R-70 to R-72) - F-60, F-61
    # ============================================================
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
        regs.sort(key=lambda r: (r.get('registered_at', ''), r.get('cancelled_at', '') or '\xff', r['reg_id']))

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
                    m_status = m.get('status', 'regular')
                    birth_date = parse_date(m.get('birth_date', ''))

                    if m_status == 'honorary':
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
                'event_id': event_id,
                'reg_id': reg_id,
                'member_id': reg.get('member_id', ''),
                'guest_name': reg.get('guest_name', ''),
                'status': status,
                'fee': fmt(price),
                'registered_at': reg.get('registered_at', ''),
            })

        events_summary.append({
            'event_id': event_id,
            'name': event['name'],
            'date': event['date'],
            'capacity': capacity,
            'places_taken': len(places),
            'waitlist': len(waitlist),
            'income_members': fmt(income_members),
            'income_guests': fmt(income_guests),
        })

    # ============================================================
    # STEP 6: Bank lines (R-40 to R-45, R-47, R-48)
    # ============================================================
    bank_lines = []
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
    for bid in all_bank_ids:
        if bid in camt_map:
            bank_lines.append(camt_map[bid])
        elif bid in bank_csv_map:
            bank_lines.append(bank_csv_map[bid])

    bank_lines.sort(key=lambda x: (x['date'], x['booking_id']))

    def match_reference(reference, sender):
        norm_ref = normalize_text(reference)
        norm_sender = normalize_text(sender)

        # R-40: Member number in reference
        member_refs = re.findall(r'[mM]\s*[\-\s]?\d{4}', reference)
        member_ids_found = set()
        for ref in member_refs:
            cleaned = re.sub(r'[^0-9]', '', ref)
            mid = 'M' + cleaned
            if mid in member_by_id:
                member_ids_found.add(mid)

        if len(member_ids_found) == 1:
            return list(member_ids_found)[0], 'R-40'
        if len(member_ids_found) > 1:
            return None, 'multi_member'

        # R-41: Family
        family_keywords = ['familie', 'family', 'fam']
        for kw in family_keywords:
            pattern = re.compile(r'\b' + kw + r'\b', re.IGNORECASE)
            if pattern.search(reference):
                norm_sender_last = norm_sender.split()[-1] if norm_sender else ''
                norm_ref_last = ''
                parts = norm_ref.split()
                for p in parts:
                    if p not in family_keywords:
                        norm_ref_last = p
                        break

                candidates = []
                for fid, mids in family_map.items():
                    last_names = set()
                    for mid in mids:
                        m = member_by_id[mid]
                        ln = normalize_text(m.get('last_name', ''))
                        last_names.add(ln)
                    if len(last_names) == 1:
                        only_name = last_names.pop()
                        if only_name == norm_ref_last or only_name == norm_sender_last:
                            candidates.extend(mids)

                if len(candidates) == 1:
                    return candidates[0], 'R-41'

        # R-42: Sender IBAN matches
        for m in members_current:
            if m.get('iban', '') and m['iban'] == sender:
                return m['member_id'], 'R-42'

        # R-43: Normalised reference matches normalised "first last"
        for m in members_current:
            fn = normalize_text(m.get('first_name', ''))
            ln = normalize_text(m.get('last_name', ''))
            if fn and ln:
                norm_full = f"{fn} {ln}"
                if norm_full in norm_ref or norm_ref in norm_full:
                    return m['member_id'], 'R-43'

        # R-44: Normalised sender matches normalised "first last"
        for m in members_current:
            fn = normalize_text(m.get('first_name', ''))
            ln = normalize_text(m.get('last_name', ''))
            if fn and ln:
                norm_full = f"{fn} {ln}"
                if norm_full in norm_sender or norm_sender in norm_full:
                    return m['member_id'], 'R-44'

        return None, 'no_match'

    # Use previous credits (R-47) BEFORE bank payments
    allocations_out = []
    for mid, credit_amt in sorted(credits_prev.items()):
        if credit_amt <= 0:
            continue
        oi_list = get_member_open_items(mid)
        remaining_credit = credit_amt
        for key, item in oi_list:
            if remaining_credit <= 0:
                break
            pay = round2(min(remaining_credit, item['amount_open']))
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining_credit = round2(remaining_credit - pay)
            allocations_out.append({
                'booking_id': '',
                'date': today_str,
                'member_id': mid,
                'rule': 'R-47',
                'item_year': item['year'],
                'item_kind': item['kind'],
                'amount': fmt(pay),
            })
        if remaining_credit > 0:
            credits_prev[mid] = remaining_credit
        else:
            credits_prev[mid] = 0

    # Process bank lines
    unmatched_out = []
    returned_bookings = set()

    for bl in bank_lines:
        bid = bl['booking_id']
        amount = bl['amount']

        if bl.get('is_return', False):
            orig_bid = None
            for alloc in allocations_out:
                if alloc.get('return_booking_id') == bid:
                    orig_bid = alloc['booking_id']
                    break
            if orig_bid:
                returned_bookings.add(orig_bid)
                for alloc in allocations_out:
                    if alloc.get('booking_id') == orig_bid:
                        alloc['amount'] = -alloc['amount']
                        alloc['return_booking_id'] = bid
            continue

        if amount <= 0:
            ref = bl.get('reference', '')
            for alloc in allocations_out:
                if bid in ref or ref in bid:
                    alloc['amount'] = -alloc['amount']
                    alloc['return_booking_id'] = bid
                    returned_bookings.add(alloc['booking_id'])
                    break
            continue

        mid, rule = match_reference(bl.get('reference', ''), bl.get('sender', ''))

        if mid and rule in ('R-40', 'R-41', 'R-42', 'R-43', 'R-44'):
            oi_list = get_member_open_items(mid)
            remaining = amount
            for key, item in oi_list:
                if remaining <= 0:
                    break
                pay = round2(min(remaining, item['amount_open']))
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if bl['date'] else '',
                    'member_id': mid,
                    'rule': rule,
                    'item_year': item['year'],
                    'item_kind': item['kind'],
                    'amount': fmt(pay),
                })

            if remaining > 0 and rule == 'R-41':
                fid = member_by_id[mid].get('family_id', '')
                if fid and fid in family_map:
                    for other_mid in family_map[fid]:
                        if other_mid == mid:
                            continue
                        other_items = get_member_open_items(other_mid)
                        for okey, oitem in other_items:
                            if remaining <= 0:
                                break
                            pay = round2(min(remaining, oitem['amount_open']))
                            oitem['amount_open'] = round2(oitem['amount_open'] - pay)
                            remaining = round2(remaining - pay)
                            allocations_out.append({
                                'booking_id': bid,
                                'date': bl['date'].isoformat() if bl['date'] else '',
                                'member_id': other_mid,
                                'rule': rule,
                                'item_year': oitem['year'],
                                'item_kind': oitem['kind'],
                                'amount': fmt(pay),
                            })

            if remaining > 0:
                credits_prev[mid] = credits_prev.get(mid, 0) + remaining
                allocations_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if bl['date'] else '',
                    'member_id': mid,
                    'rule': 'R-47',
                    'item_year': year,
                    'item_kind': 'credit',
                    'amount': fmt(remaining),
                })
        else:
            unmatched_out.append({
                'booking_id': bid,
                'date': bl['date'].isoformat() if bl['date'] else '',
                'amount': fmt(amount),
                'sender': bl.get('sender', ''),
                'reference': bl.get('reference', ''),
                'reason': rule,
            })

    # ============================================================
    # STEP 7: Reminders (R-60 to R-63) - F-40, F-41
    # ============================================================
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

    reminders_list = []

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

    for m in members_current:
        mid = m['member_id']
        oi_list = get_member_open_items(mid)
        total_open = sum(item['amount_open'] for _, item in oi_list if item['amount_open'] > 0)

        if total_open < 5.00:
            continue
        if mid in reminder_blocks:
            continue
        if mid in active_mandate_members:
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

        reminder_fee = reminder_fees_int.get(new_level, 0)
        if reminder_fee > 0:
            add_item(mid, year, 'reminder_fee', today_str, reminder_fee)

        reminders_list.append({
            'member_id': mid,
            'year': year,
            'level': new_level,
            'open_amount': total_open,
            'fee': reminder_fee,
        })

    # Write reminder letters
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

        write_text_file(os.path.join(letters_dir, f'{mid}.txt'), '\n'.join(lines))

    # ============================================================
    # STEP 8: Direct debit (R-80 to R-82) - F-50, F-51
    # ============================================================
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
            'mandate_id': md['mandate_id'],
            'member_id': mid,
            'sequence': seq_type,
            'amount': total_open,
            'iban': md['iban'],
            'signed': md['signed'],
            'first_name': member_by_id[mid].get('first_name', ''),
            'last_name': member_by_id[mid].get('last_name', ''),
        })

    collections_list.sort(key=lambda x: x['member_id'])

    # ============================================================
    # STEP 9: Bookkeeping (R-50, R-51) - F-30, F-31, F-32
    # ============================================================
    journal_entries = []
    entry_id_counter = [0]

    def add_journal(date_str, debit, credit, amount, text):
        if isinstance(date_str, date):
            date_str = date_str.isoformat()
        if amount <= 0:
            return
        entry_id_counter[0] += 1
        journal_entries.append({
            'entry_id': entry_id_counter[0],
            'date': date_str,
            'debit': debit,
            'credit': credit,
            'amount': fmt(amount),
            'text': text,
        })

    # 1. Opening balance
    for ob in opening_balances_raw:
        account = ob['account']
        balance = float(ob['balance'])
        if balance > 0:
            add_journal(f"{year}-01-01", account, '9100', balance, 'Opening balance')
        elif balance < 0:
            add_journal(f"{year}-01-01", '9100', account, abs(balance), 'Opening balance')

    # 2. Year fee (R-51 #2)
    for m in members_current:
        mid = m['member_id']
        if mid not in member_fees:
            continue
        fee = member_fees[mid]['final_fee']
        if fee > 0:
            for key, item in open_items.items():
                if item['member_id'] == mid and item['kind'] == 'fee' and item['year'] == year:
                    add_journal(item['date'], '1100', '3000', fee, f'Fee {year} {mid}')
                    break

    # 3. Reminder/return fees (R-51 #3)
    for key, item in open_items.items():
        if item['kind'] in ('reminder_fee', 'return_fee'):
            text = f"Reminder fee {item['member_id']}" if item['kind'] == 'reminder_fee' else f"Return fee {item['member_id']}"
            add_journal(item['date'], '1100', '3100', item['amount_original'], text)

    # 4. Event fees (R-51 #4)
    for key, item in open_items.items():
        if item['kind'] == 'event' and item['member_id']:
            add_journal(item['date'], '1100', '3200', item['amount_original'], f"Event {item['event_id']} {item['member_id']}")

    # 5. Payments (R-51 #5)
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
            add_journal(date_str, '1020', '1100', amount, f'Payment {bid}')
        else:
            add_journal(date_str, '1020', '2100', amount, f'Unassigned {bid}')

    # 6. Credits used (R-51 #7) - after bank payments
    for mid, credit_amt in sorted(credits_prev.items()):
        if credit_amt > 0:
            add_journal(today_str, '2000', '1100', credit_amt, f'Credit used {mid}')

    # 7. Expenses (R-51 #10)
    for exp in expenses_raw:
        account = exp['account']
        amount = float(exp['amount'])
        paid_from = exp.get('paid_from', 'bank')
        receipt_id = exp['receipt_id']
        text = exp.get('text', '')
        date_str = exp['date']
        credit_acc = '1000' if paid_from == 'cash' else '1020'
        add_journal(date_str, account, credit_acc, amount, f'Receipt {receipt_id} {text}')

    # 8. Guest event fees (R-51 #11)
    for reg in registrations_raw:
        if reg.get('member_id', '') == '' and reg.get('guest_name', ''):
            event_id = reg['event_id']
            if event_id in events_map:
                event = events_map[event_id]
                fee_guest = float(event['fee_guest'])
                guest_birth = parse_date(reg.get('guest_birth_date', ''))
                event_date_obj = parse_date(event['date'])
                if guest_birth and event_date_obj and (event_date_obj - guest_birth).days // 365 < 12:
                    price = 0
                else:
                    price = fee_guest
                price = round2(price)
                if price > 0:
                    add_journal(event['date'], '1000', '3200', price, f"Event {event_id} guest {reg['reg_id']}")

    # Sort journal by date, then text, re-number
    date_groups = defaultdict(list)
    for entry in journal_entries:
        date_groups[entry['date']].append(entry)
    sorted_entries = []
    for date_str in sorted(date_groups.keys()):
        entries = sorted(date_groups[date_str], key=lambda e: e['text'])
        sorted_entries.extend(entries)
    for i, entry in enumerate(sorted_entries, 1):
        entry['entry_id'] = i

    # ============================================================
    # STEP 10: Privacy requests (R-90, R-91) - F-80
    # ============================================================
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
                                'type': req_type, 'result': 'done'})

    # Anonymize deleted members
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

    # Add deletion audit entries
    for req in privacy_requests_raw:
        if req['type'] == 'delete' and req['member_id'] in deleted_members:
            audit_entries.append({
                'date': req['date'],
                'change_id': req['request_id'],
                'member_id': req['member_id'],
                'field': '*',
                'old_value': '',
                'new_value': 'deleted',
            })

    # ============================================================
    # STEP 11: Write all output files
    # ============================================================

    write_csv_file(os.path.join(output_dir, 'members_current.csv'), members_current, members_fields)
    write_csv_file(os.path.join(output_dir, 'duplicates.csv'),
                   [{'member_id_a': d[0], 'member_id_b': d[1], 'reason': d[2]} for d in duplicates],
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
                'member_id': item['member_id'],
                'year': item['year'],
                'kind': item['kind'],
                'date': item['date'],
                'amount_original': fmt(item['amount_original']),
                'amount_open': fmt(item['amount_open']),
            })
    open_items_list.sort(key=item_sort_key)
    write_csv_file(os.path.join(output_dir, 'open_items.csv'), open_items_list,
                   ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

    write_csv_file(os.path.join(output_dir, 'journal.csv'),
                   [{'entry_id': e['entry_id'], 'date': e['date'], 'debit': e['debit'],
                     'credit': e['credit'], 'amount': e['amount'], 'text': e['text']} for e in sorted_entries],
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    account_debit = defaultdict(float)
    account_credit = defaultdict(float)
    for entry in sorted_entries:
        account_debit[entry['debit']] += float(entry['amount'])
        account_credit[entry['credit']] += float(entry['amount'])
    all_accounts = set(account_debit.keys()) | set(account_credit.keys())
    trial_balance = []
    for account in sorted(all_accounts):
        d = account_debit.get(account, 0)
        c = account_credit.get(account, 0)
        trial_balance.append({'account': account, 'debit': fmt(d), 'credit': fmt(c), 'balance': fmt(d - c)})
    write_csv_file(os.path.join(output_dir, 'trial_balance.csv'), trial_balance,
                   ['account', 'debit', 'credit', 'balance'])

    income = sum(float(e['amount']) for e in sorted_entries if e['credit'] in [str(i) for i in range(3000, 4000)])
    expenses = sum(float(e['amount']) for e in sorted_entries if e['debit'] in [str(i) for i in range(4000, 5000)])
    result = round2(income - expenses)
    balances = {}
    for acc in ['1000', '1020', '1100', '2000', '2100']:
        d = account_debit.get(acc, 0)
        c = account_credit.get(acc, 0)
        balances[acc] = round2(d - c)

    write_json_file(os.path.join(output_dir, 'closing.json'), {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': result,
        'balances': balances,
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
        xml_lines.append(f'    </InitgPty>')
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
                xml_lines.append(f'    <DrctDbtTxInf>')
                xml_lines.append(f'      <PmtId>')
                xml_lines.append(f'        <EndToEndId>{c["member_id"]}-{year}</EndToEndId>')
                xml_lines.append(f'      </PmtId>')
                xml_lines.append(f'      <InstdAmt Ccy="CHF">{fmt(c["amount"])}</InstdAmt>')
                xml_lines.append(f'      <MndtId>')
                xml_lines.append(f'        <Nm>{c["mandate_id"]}</Nm>')
                xml_lines.append(f'      </MndtId>')
                xml_lines.append(f'      <DtOfSgntr>{c["signed"]}</DtOfSgntr>')
                xml_lines.append(f'      <Dbtr>')
                xml_lines.append(f'        <Nm>{c["first_name"]} {c["last_name"]}</Nm>')
                xml_lines.append(f'      </Dbtr>')
                xml_lines.append(f'      <DbtrAgt>')
                xml_lines.append(f'        <FinInstnId>')
                xml_lines.append(f'          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>UNKNOWN</Id>')
                xml_lines.append(f'            </Othr>')
                xml_lines.append(f'          </Id>')
                xml_lines.append(f'        </FinInstnId>')
                xml_lines.append(f'      </DbtrAgt>')
                xml_lines.append(f'      <CdtrAgt>')
                xml_lines.append(f'        <FinInstnId>')
                xml_lines.append(f'          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>{creditor["creditor_id"]}</Id>')
                xml_lines.append(f'            </Othr>')
                xml_lines.append(f'          </Id>')
                xml_lines.append(f'        </FinInstnId>')
                xml_lines.append(f'      </CdtrAgt>')
                xml_lines.append(f'      <Cdtr>')
                xml_lines.append(f'        <Nm>{creditor["name"]}</Nm>')
                xml_lines.append(f'      </Cdtr>')
                xml_lines.append(f'      <CdtrAcct>')
                xml_lines.append(f'        <Id>')
                xml_lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
                xml_lines.append(f'        </Id>')
                xml_lines.append(f'      </CdtrAcct>')
                xml_lines.append(f'      <DbtrAcct>')
                xml_lines.append(f'        <Id>')
                xml_lines.append(f'          <IBAN>{c["iban"]}</IBAN>')
                xml_lines.append(f'        </Id>')
                xml_lines.append(f'      </DbtrAcct>')
                xml_lines.append(f'      <RmtInf>')
                xml_lines.append(f'        <Ustrd>DD {c["member_id"]} {year}</Ustrd>')
                xml_lines.append(f'      </RmtInf>')
                xml_lines.append(f'    </DrctDbtTxInf>')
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
                xml_lines.append(f'    <DrctDbtTxInf>')
                xml_lines.append(f'      <PmtId>')
                xml_lines.append(f'        <EndToEndId>{c["member_id"]}-{year}</EndToEndId>')
                xml_lines.append(f'      </PmtId>')
                xml_lines.append(f'      <InstdAmt Ccy="CHF">{fmt(c["amount"])}</InstdAmt>')
                xml_lines.append(f'      <MndtId>')
                xml_lines.append(f'        <Nm>{c["mandate_id"]}</Nm>')
                xml_lines.append(f'      </MndtId>')
                xml_lines.append(f'      <DtOfSgntr>{c["signed"]}</DtOfSgntr>')
                xml_lines.append(f'      <Dbtr>')
                xml_lines.append(f'        <Nm>{c["first_name"]} {c["last_name"]}</Nm>')
                xml_lines.append(f'      </Dbtr>')
                xml_lines.append(f'      <DbtrAgt>')
                xml_lines.append(f'        <FinInstnId>')
                xml_lines.append(f'          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>UNKNOWN</Id>')
                xml_lines.append(f'            </Othr>')
                xml_lines.append(f'          </Id>')
                xml_lines.append(f'        </FinInstnId>')
                xml_lines.append(f'      </DbtrAgt>')
                xml_lines.append(f'      <CdtrAgt>')
                xml_lines.append(f'        <FinInstnId>')
                xml_lines.append(f'          <Id>')
                xml_lines.append(f'            <Othr>')
                xml_lines.append(f'              <Id>{creditor["creditor_id"]}</Id>')
                xml_lines.append(f'            </Othr>')
                xml_lines.append(f'          </Id>')
                xml_lines.append(f'        </FinInstnId>')
                xml_lines.append(f'      </CdtrAgt>')
                xml_lines.append(f'      <Cdtr>')
                xml_lines.append(f'        <Nm>{creditor["name"]}</Nm>')
                xml_lines.append(f'      </Cdtr>')
                xml_lines.append(f'      <CdtrAcct>')
                xml_lines.append(f'        <Id>')
                xml_lines.append(f'          <IBAN>{creditor["iban"]}</IBAN>')
                xml_lines.append(f'        </Id>')
                xml_lines.append(f'      </CdtrAcct>')
                xml_lines.append(f'      <DbtrAcct>')
                xml_lines.append(f'        <Id>')
                xml_lines.append(f'          <IBAN>{c["iban"]}</IBAN>')
                xml_lines.append(f'        </Id>')
                xml_lines.append(f'      </DbtrAcct>')
                xml_lines.append(f'      <RmtInf>')
                xml_lines.append(f'        <Ustrd>DD {c["member_id"]} {year}</Ustrd>')
                xml_lines.append(f'      </RmtInf>')
                xml_lines.append(f'    </DrctDbtTxInf>')
            xml_lines.append('  </PmtInf>')

        xml_lines.append('</Document>')
        write_text_file(os.path.join(output_dir, 'pain008.xml'), '\n'.join(xml_lines) + '\n')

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
        cls = get_fee_class_for_date(m, today, fees_config)
        members_by_class[cls] = members_by_class.get(cls, 0) + 1

    joined_in_year = sum(1 for m in members_current if parse_date(m.get('joined', '')) and parse_date(m['joined']).year == year)
    left_in_year = sum(1 for m in members_current if parse_date(m.get('left', '')) and parse_date(m['left']).year == year)
    fees_billed = sum(float(f['fee']) for f in fees_rows)
    fees_collected = sum(item['amount_original'] - item['amount_open'] for k, item in open_items.items()
                         if item['kind'] == 'fee' and item['year'] == year)
    open_total = sum(v['amount_open'] for v in open_items.values() if v['amount_open'] > 0)
    open_previous_years = sum(v['amount_open'] for k, v in open_items.items()
                             if v['amount_open'] > 0 and v['year'] < year)
    event_income = sum(float(e['amount']) for e in sorted_entries if e['credit'] == '3200')
    unassigned_receipts = sum(float(e['amount']) for e in sorted_entries if e['credit'] == '2100')

    write_json_file(os.path.join(output_dir, 'report.json'), {
        'year': year,
        'members_total': len(members_on_today),
        'members_by_class': members_by_class,
        'joined_in_year': joined_in_year,
        'left_in_year': left_in_year,
        'fees_billed': round2(fees_billed),
        'fees_collected': round2(fees_collected),
        'open_total': round2(open_total),
        'open_previous_years': round2(open_previous_years),
        'event_income': round2(event_income),
        'unassigned_receipts': round2(unassigned_receipts),
    })

    write_csv_file(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
                   ['request_id', 'date', 'member_id', 'type', 'result'])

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
