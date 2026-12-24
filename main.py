"""Club administration system - full version"""
import sys, os, csv, json, re
from collections import defaultdict
from datetime import datetime, timedelta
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
    return datetime.strptime(s.strip(), '%Y-%m-%d').date()

def parse_datetime(s):
    if not s or s.strip() == '':
        return None
    return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')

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
                txdtls = find(txdtls, f'{{{ns}}}TxDtls')
                if txdtls is not None:
                    rlted_prties = find(txdtls, f'{{{ns}}}RltdPties')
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
                    rmt_inf = find(txdtls, f'{{{ns}}}RmtInf')
                    if rmt_inf is not None:
                        ustrd_list = []
                        for ustrd in rmt_inf.findall(f'{{{ns}}}Ustrd'):
                            if ustrd.text:
                                ustrd_list.append(ustrd.text)
                        reference = ' '.join(ustrd_list) if ustrd_list else ''
            lines.append({
                'booking_id': booking_id,
                'date': parse_date(booking_date) if booking_date else datetime.min.date(),
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'is_return': is_return,
            })
    except Exception as e:
        print(f"Error parsing CAMT file {path}: {e}", file=sys.stderr)
    return lines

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

    # Load inputs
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
    # STEP 1: Apply member changes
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

    # ============================================================
    # STEP 2: Duplicates
    # ============================================================
    duplicates = []
    email_map = defaultdict(list)
    for m in members_current:
        email = m.get('email', '').strip()
        if email:
            email_map[email.lower()].append(m['member_id'])
    for email, mids in email_map.items():
        if len(mids) > 1:
            mids_sorted = sorted(mids)
            for i in range(len(mids_sorted)):
                for j in range(i+1, len(mids_sorted)):
                    duplicates.append((mids_sorted[i], mids_sorted[j], 'email'))
    for i in range(len(members_current)):
        for j in range(i+1, len(members_current)):
            m1, m2 = members_current[i], members_current[j]
            if m1['birth_date'] and m1['birth_date'] == m2['birth_date']:
                n1 = normalize_text(m1['first_name'] + ' ' + m1['last_name'])
                n2 = normalize_text(m2['first_name'] + ' ' + m2['last_name'])
                if n1 and n2 and levenshtein(n1, n2) <= 2:
                    id1, id2 = sorted([m1['member_id'], m2['member_id']])
                    if not any(d[0] == id1 and d[1] == id2 for d in duplicates):
                        duplicates.append((id1, id2, 'name_birth'))
    duplicates = sorted(set(duplicates), key=lambda d: (d[0], d[1]))

    # ============================================================
    # STEP 3: Fee class
    # ============================================================
    def get_fee_class_for_date(member, date):
        status = member.get('status', 'regular')
        birth_date = parse_date(member.get('birth_date', ''))
        if status == 'honorary':
            return 'honorary'
        if birth_date:
            if date >= birth_date:
                age = date.year - birth_date.year
                if (date.month, date.day) < (birth_date.month, birth_date.day):
                    age -= 1
            else:
                age = -1
            if age < 18:
                return 'youth'
        if status == 'student':
            return 'student'
        if status == 'pensioner':
            return 'pensioner'
        if birth_date:
            age = date.year - birth_date.year
            if (date.month, date.day) < (birth_date.month, birth_date.day):
                age -= 1
            if age >= 65:
                return 'pensioner'
        return 'adult'

    # ============================================================
    # STEP 4: Credits from previous years
    # ============================================================
    credits_prev = {}
    for c in credits_prev_raw:
        credits_prev[c['member_id']] = credits_prev.get(c['member_id'], Decimal('0')) + Decimal(c['amount'])

    # ============================================================
    # STEP 5: Fee computation
    # ============================================================
    discounts = {}
    for d in discounts_raw:
        discounts[(d['member_id'], int(d['year']))] = float(d['percent'])

    member_fees = {}
    for m in members_current:
        mid = m['member_id']
        joined = parse_date(m.get('joined', ''))
        left = parse_date(m.get('left', ''))

        h1_start = datetime(year, 1, 1).date()
        h1_end = datetime(year, 6, 30).date()
        h2_start = datetime(year, 7, 1).date()
        h2_end = datetime(year, 12, 31).date()

        # Determine if member is a member in H1 and H2
        h1_first = None
        h2_first = None
        if joined:
            if joined <= h1_end:
                h1_first = max(joined, h1_start)
            if joined <= h2_end:
                h2_first = max(joined, h2_start)
        if left:
            if left < h1_start:
                h1_first = None
            elif h1_first is None:
                h1_first = h1_start
            if left < h2_start:
                h2_first = None
            elif h2_first is None:
                h2_first = h2_start

        class_h1 = get_fee_class_for_date(m, h1_first) if h1_first else None
        class_h2 = get_fee_class_for_date(m, h2_first) if h2_first else None

        fee_h1 = round2(fees_config.get(class_h1, 120) / 2) if class_h1 and class_h1 != 'honorary' else 0.0
        fee_h2 = round2(fees_config.get(class_h2, 120) / 2) if class_h2 and class_h2 != 'honorary' else 0.0
        annual_fee = round2(fee_h1 + fee_h2)

        discount = 0.0
        if (mid, year) in discounts:
            discount = round2(annual_fee * discounts[(mid, year)] / 100)

        member_fees[mid] = {
            'class_h1': class_h1 or '', 'class_h2': class_h2 or '',
            'fee_h1': fee_h1, 'fee_h2': fee_h2,
            'annual_fee': annual_fee, 'discount': discount,
            'fee_after_discount': round2(annual_fee - discount),
            'family_reduction': 0.0, 'fee': 0.0,
            'owes': (class_h1 is not None) or (class_h2 is not None),
        }

    # Family cap (R-23)
    family_groups = defaultdict(list)
    for m in members_current:
        fid = m.get('family_id', '')
        if fid:
            family_groups[fid].append(m['member_id'])

    for fid, mids in family_groups.items():
        total = sum(member_fees[mid]['fee_after_discount'] for mid in mids)
        if total > family_cap:
            # Sort by youngest (latest birth date), then higher member_id
            members_in_family = []
            for mid in mids:
                members_in_family.append((mid, member_fees[mid]))
            members_in_family.sort(
                key=lambda x: (members_current[[m['member_id'] for m in members_current].index(mid)].get('birth_date', ''), x[0]),
                reverse=True
            )
            remaining = round2(total - family_cap)
            for mid, mf in members_in_family:
                if remaining <= 0:
                    break
                can_reduce = mf['fee_after_discount']
                reduce = min(can_reduce, remaining)
                mf['family_reduction'] = round2(mf['family_reduction'] + reduce)
                remaining = round2(remaining - reduce)

    # Build fees rows
    fees_rows = []
    for m in members_current:
        mid = m['member_id']
        mf = member_fees[mid]
        if not mf['owes']:
            continue
        fee = round2(mf['annual_fee'] - mf['discount'] - mf['family_reduction'])
        mf['fee'] = fee
        fees_rows.append({
            'member_id': mid, 'year': year,
            'class_h1': mf['class_h1'], 'class_h2': mf['class_h2'],
            'fee_h1': fmt(mf['fee_h1']), 'fee_h2': fmt(mf['fee_h2']),
            'discount': fmt(mf['discount']), 'family_reduction': fmt(mf['family_reduction']),
            'fee': fmt(fee),
        })

    # ============================================================
    # STEP 6: Open items
    # ============================================================
    open_items = {}
    item_counter = [0]

    def add_item(member_id, item_year, kind, date_str, amount):
        item_counter[0] += 1
        key = (member_id, item_year, kind, date_str, item_counter[0])
        open_items[key] = {
            'member_id': member_id, 'year': item_year, 'kind': kind,
            'date': date_str, 'amount_original': amount, 'amount_open': amount,
            'item_id': item_counter[0],
        }
        return key

    # Previous year items
    for oi in open_items_prev_raw:
        oy = int(oi['year'])
        add_item(oi['member_id'], oy, oi['kind'], f"{oy}-01-01", float(oi['amount']))

    # Current year fee items
    for m in members_current:
        mid = m['member_id']
        mf = member_fees[mid]
        if not mf['owes']:
            continue
        fee = mf['fee']
        if fee > 0 or (mf['class_h1'] == 'honorary' and mf['class_h2'] == 'honorary'):
            joined = parse_date(m.get('joined', ''))
            item_date = joined.isoformat() if joined and joined > datetime(year, 1, 1).date() else f"{year}-01-01"
            add_item(mid, year, 'fee', item_date, fee)

    # ============================================================
    # STEP 7: Bank lines
    # ============================================================
    bank_lines = []
    seen_bids = set()
    for line in bank_lines_raw:
        bid = line['booking_id']
        if bid not in seen_bids:
            seen_bids.add(bid)
            bank_lines.append({
                'booking_id': bid,
                'date': parse_date(line['date']),
                'amount': float(line['amount']),
                'sender': line.get('sender', ''),
                'sender_iban': line.get('sender_iban', ''),
                'reference': line.get('reference', ''),
            })
    for line in camt_lines_raw:
        bank_lines.append(line)

    all_bank = {}
    for line in bank_lines:
        all_bank[line['booking_id']] = line
    sorted_bank = sorted(all_bank.values(), key=lambda x: (x['date'], x['booking_id']))

    # ============================================================

    # STEP 9: Credits usage (R-47)


    # ============================================================
    def get_member_items_ordered(member_id):
        items = [(k, v) for k, v in open_items.items() if v['member_id'] == member_id]
        items.sort(key=lambda x: (x[1]['year'],
            ['fee','event','return_fee','reminder_fee'].index(x[1]['kind']) if x[1]['kind'] in ['fee','event','return_fee','reminder_fee'] else 999,
            x[1]['date']))
        return items


    # Allocations: each allocation tracks which items it pays
    allocations_out = []
    unmatched_out = []

    # STEP 9: Credits usage (R-47) - before bank payments
    # ============================================================
    for mid, credit_amt in list(credits_prev.items()):
        if credit_amt <= 0:
            continue
        remaining_credit = credit_amt
        for key, item in get_member_items_ordered(mid):
            if remaining_credit <= 0:
                break
            if item['amount_open'] > 0:
                use = min(remaining_credit, Decimal(str(item['amount_open'])))
                item['amount_open'] = round2(item['amount_open'] - float(use))
                remaining_credit -= use
                allocations_out.append({
                    'booking_id': '',
                    'date': today_str,
                    'member_id': mid,
                    'rule': 'R-47',
                    'item_year': item['year'],
                    'item_kind': item['kind'],
                    'amount': fmt(float(use)),
                })
        if remaining_credit > 0:
            credits_prev[mid] = remaining_credit
        else:
            del credits_prev[mid]

    # STEP 8: Matching
    # ============================================================
    member_by_id = {m['member_id']: m for m in members_current}
    family_by_name = defaultdict(list)
    for m in members_current:
        norm_last = normalize_text(m['last_name'])
        fid = m.get('family_id', '')
        if norm_last and fid:
            family_by_name[norm_last].append((fid, m['member_id']))

    # Allocations: each allocation tracks which items it pays
    # allocations_out: list of allocation detail rows
    allocations_out = []
    # unmatched_out: list of unmatched rows
    unmatched_out = []
    returned_bookings = set()  # booking_ids that are returns
    returned_originals = {}  # return_booking_id -> original_booking_id

    def find_member_ids_in_reference(reference):
        """Find all member IDs in reference per R-40."""
        found = set()
        # Match M followed by optional space/dash then digits
        for m in re.finditer(r'M[\s-]*([0-9]+)', reference, re.IGNORECASE):
            try:
                candidate = f"M{int(m.group(1)):04d}"
                if candidate in member_by_id:
                    found.add(candidate)
            except ValueError:
                pass
        return found

    def try_family_match(reference, sender, sender_iban):
        """Try R-41 family matching. Returns member_id or None."""
        norm_ref = normalize_text(reference)
        norm_sender = normalize_text(sender)
        for norm_text_val in [norm_ref, norm_sender]:
            # Look for familie/family/fam followed by last name
            family_match = re.search(r'(famil|fam)\s*(lie)?\b', norm_text_val, re.IGNORECASE)
            if family_match:
                idx = family_match.end()
                words = norm_text_val[idx:].split()
                if words:
                    candidate_name = words[0]
                    candidates = family_by_name.get(candidate_name, [])
                    if len(candidates) == 1:
                        return candidates[0][1]
                    elif len(candidates) > 1:
                        if sender_iban:
                            for fid_c, mid_c in candidates:
                                if member_by_id[mid_c].get('iban', '') == sender_iban:
                                    return mid_c
                        # R-45: multiple families with same name
                        return None
        return None

    for bl in sorted_bank:
        bid = bl['booking_id']
        amount = bl['amount']
        reference = bl.get('reference', '')
        sender = bl.get('sender', '')
        is_return = bl.get('is_return', False)

        if is_return:
            returned_bookings.add(bid)
            # Find original booking_id in reference
            orig_match = re.search(r'(B[0-9]+)', reference)
            if orig_match:
                returned_originals[bid] = orig_match.group(1)
            continue

        if amount > 0:
            matched_member = None
            rule = ''

            # R-40: Member number in reference
            found_ids = find_member_ids_in_reference(reference)
            if len(found_ids) == 1:
                matched_member = list(found_ids)[0]
                rule = 'R-40'
            elif len(found_ids) > 1:
                rule = 'R-45'

            # R-41: Family
            if matched_member is None and rule != 'R-45':
                matched_member = try_family_match(reference, sender, bl.get('sender_iban', ''))
                if matched_member:
                    rule = 'R-41'

            # R-42: IBAN match
            if matched_member is None and rule != 'R-45':
                sender_iban = bl.get('sender_iban', '')
                if sender_iban:
                    for m in members_current:
                        if m.get('iban', '') == sender_iban:
                            matched_member = m['member_id']
                            rule = 'R-42'
                            break

            # R-43: Name matching
            if matched_member is None and rule != 'R-45':
                norm_ref = normalize_text(reference)
                norm_sender = normalize_text(sender)
                for norm_text_val in [norm_ref, norm_sender]:
                    # Try to match normalized last name or first+last
                    candidates = []
                    for m in members_current:
                        norm_last = normalize_text(m['last_name'])
                        norm_full = normalize_text(m['first_name'] + ' ' + m['last_name'])
                        # Check if the normalized reference contains the normalized name
                        # The reference should contain the name as a word
                        if norm_last and norm_last in norm_text_val.split():
                            candidates.append(m['member_id'])
                        elif norm_full and norm_full in norm_text_val.split():
                            candidates.append(m['member_id'])
                    if len(candidates) == 1:
                        matched_member = candidates[0]
                        rule = 'R-43'
                        break

            # R-44: Sender name contains member name
            if matched_member is None and rule != 'R-45':
                norm_ref = normalize_text(reference)
                norm_sender = normalize_text(sender)
                for norm_text_val in [norm_ref, norm_sender]:
                    for m in members_current:
                        norm_last = normalize_text(m['last_name'])
                        norm_full = normalize_text(m['first_name'] + ' ' + m['last_name'])
                        if norm_last and norm_last in norm_text_val:
                            candidates = [m['member_id']]
                            if len(candidates) == 1:
                                matched_member = candidates[0]
                                rule = 'R-44'
                                break
                    if matched_member:
                        break

            if matched_member:
                # Pay open items
                remaining = amount
                member_items = get_member_items_ordered(mid)
                for key, item in member_items:
                    if remaining <= 0:
                        break
                    if item['amount_open'] > 0:
                        pay = min(remaining, item['amount_open'])
                        item['amount_open'] = round2(item['amount_open'] - pay)
                        remaining = round2(remaining - pay)
                        allocations_out.append({
                            'booking_id': bid,
                            'date': bl['date'].isoformat() if bl['date'] else today_str,
                            'member_id': matched_member,
                            'rule': rule,
                            'item_year': item['year'],
                            'item_kind': item['kind'],
                            'amount': fmt(pay),
                        })

                if remaining > 0:
                    credits_prev[matched_member] = credits_prev.get(matched_member, Decimal('0')) + Decimal(str(remaining))
            else:
                unmatched_out.append({
                    'booking_id': bid,
                    'date': bl['date'].isoformat() if bl['date'] else today_str,
                    'amount': fmt(amount),
                    'sender': sender,
                    'reference': reference,
                    'reason': 'no_match',
                })
        elif amount < 0:
            # Negative amount = bank return
            # Find the original booking
            orig_bid = returned_originals.get(bid, bid)
            # Reverse the allocation
            for alloc in allocations_out:
                if alloc['booking_id'] == orig_bid:
                    alloc['amount'] = fmt(round2(float(alloc['amount']) * -1))
                    alloc['rule'] = 'R-48'
                    break

    

    # ============================================================
    # STEP 10: Reminders
    # ============================================================
    prev_reminders = {}
    for r in reminders_prev_raw:
        key = (r['member_id'], int(r['year']))
        prev_reminders[key] = max(prev_reminders.get(key, 0), int(r['level']))
    reminder_blocks = set(rb['member_id'] for rb in reminder_blocks_raw)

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
        fee_items = [v for k, v in open_items.items()
                     if v['member_id'] == mid and v['year'] == year and v['kind'] == 'fee' and v['amount_open'] > 0]
        if not fee_items:
            continue
        total_open = sum(v['amount_open'] for v in fee_items)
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
            'member_id': mid, 'year': year, 'level': new_level,
            'open_amount': total_open, 'fee': reminder_fee,
        })

    # ============================================================
    # STEP 11: Events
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
        regs.sort(key=lambda r: (r.get('registered_at', ''), r.get('cancelled_at', ''), r['reg_id']))

        places = []
        waitlist = []
        reg_status = {}
        reg_map = {}

        for reg in regs:
            reg_id = reg['reg_id']
            reg_map[reg_id] = reg
            cancelled_at = reg.get('cancelled_at', '')
            if cancelled_at:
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
                else:
                    pass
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
                if member_id:
                    m = member_by_id.get(member_id, {})
                    status_m = m.get('status', 'regular')
                    birth_date = parse_date(m.get('birth_date', ''))
                    if status_m == 'honorary':
                        price = fee_member
                    elif birth_date and event_date and (event_date - birth_date).days // 365 < 12:
                        price = 0
                    else:
                        price = fee_member
                    price = round2(price)
                    reg_status[reg_id] = (status, price)
                    income_members += price
                    if event_date and event_date <= today and price > 0:
                        add_item(member_id, year, 'event', event['date'], price)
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
            })

        events_summary.append({
            'event_id': event_id, 'name': event['name'], 'date': event['date'],
            'capacity': capacity, 'places_taken': len(places), 'waitlist': len(waitlist),
            'income_members': fmt(income_members), 'income_guests': fmt(income_guests),
        })

    # ============================================================
    # STEP 12: Bookkeeping
    # ============================================================
    journal_entries = []
    entry_id = [0]

    def add_journal(date, debit, credit, amount, text):
        if amount <= 0:
            return
        entry_id[0] += 1
        journal_entries.append({'entry_id': entry_id[0], 'date': date, 'debit': debit,
                                'credit': credit, 'amount': fmt(amount), 'text': text})

    # Opening balance
    for ob in opening_balances_raw:
        account = ob['account']
        balance = float(ob['balance'])
        if balance > 0:
            add_journal(f"{year}-01-01", account, '9100', balance, 'Opening balance')
        elif balance < 0:
            add_journal(f"{year}-01-01", '9100', account, abs(balance), 'Opening balance')

    # Year fee
    for m in members_current:
        mid = m['member_id']
        fee = member_fees[mid]['fee']
        if fee > 0:
            for key, item in open_items.items():
                if item['member_id'] == mid and item['kind'] == 'fee' and item['year'] == year:
                    add_journal(item['date'], '1100', '3000', fee, f'Fee {year} {mid}')
                    break

    # Reminder/return fees
    for key, item in open_items.items():
        if item['kind'] in ('reminder_fee', 'return_fee'):
            text = f"Reminder fee {item['member_id']}" if item['kind'] == 'reminder_fee' else f"Return fee {item['member_id']}"
            add_journal(item['date'], '1100', '3100', item['amount_original'], text)

    # Event fees (members)
    for key, item in open_items.items():
        if item['kind'] == 'event' and item['member_id']:
            add_journal(item['date'], '1100', '3200', item['amount_original'], f"Event {item['member_id']}")

    # Payments
    for alloc in allocations_out:
        bid = alloc['booking_id']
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

    # Credits used
    for mid, credit_amt in credits_prev.items():
        if credit_amt > 0:
            add_journal(today_str, '2000', '1100', float(credit_amt), f'Credit used {mid}')

    # Expenses
    for exp in expenses_raw:
        account = exp['account']
        amount = float(exp['amount'])
        paid_from = exp.get('paid_from', 'bank')
        receipt_id = exp['receipt_id']
        text = exp.get('text', '')
        date = exp['date']
        credit_acc = '1000' if paid_from == 'cash' else '1020'
        add_journal(date, account, credit_acc, amount, f'Receipt {receipt_id} {text}')

    # Guest event fees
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
    for date in sorted(date_groups.keys()):
        entries = sorted(date_groups[date], key=lambda e: e['text'])
        sorted_entries.extend(entries)
    for i, entry in enumerate(sorted_entries, 1):
        entry['entry_id'] = i

    # ============================================================
    # STEP 13: Privacy requests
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
            member_items_priv = get_member_items_ordered(mid)
            member_reminders = [r for r in reminders_list if r['member_id'] == mid]
            member_events = [ep for ep in event_participants if ep['member_id'] == mid]
            privacy_data = {
                'member': {k: str(v) for k, v in member_data.items()},
                'changes': [{k: str(v) for k, v in c.items()} for c in changes],
                'fees': [{k: str(v) for k, v in f.items()} for f in fees_data],
                'allocations': [],
                'open_items': [{kk: str(vv) if not isinstance(vv, dict) else str(vv.get('amount_open', '')) for kk, vv in item[1].items()} for item in member_items_priv],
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

    # ============================================================
    # STEP 14: Direct debit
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
        total_open = sum(v['amount_open'] for k, v in open_items.items() if v['member_id'] == mid and v['amount_open'] > 0)
        if total_open <= 0:
            continue
        if mid in returned_bookings:
            continue
        collections_prev_mandates = [c for c in collections_prev_raw if c['mandate_id'] == md['mandate_id']]
        seq_type = 'RCUR' if collections_prev_mandates else 'FRST'
        collections_list.append({
            'mandate_id': md['mandate_id'], 'member_id': mid, 'sequence': seq_type,
            'amount': total_open, 'iban': md['iban'], 'signed': md['signed'],
            'first_name': member_by_id[mid]['first_name'],
            'last_name': member_by_id[mid]['last_name'],
        })
    collections_list.sort(key=lambda x: x['member_id'])

    # ============================================================
    # STEP 15: Write all output files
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

    # allocations.csv
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), allocations_out,
                   ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    # unmatched.csv
    write_csv_file(os.path.join(output_dir, 'unmatched.csv'), unmatched_out,
                   ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    # credits.csv
    credits_list = []
    for mid, amt in credits_prev.items():
        if amt > 0:
            credits_list.append({'member_id': mid, 'amount': fmt(float(amt))})
    credits_list.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'credits.csv'), credits_list,
                   ['member_id', 'amount'])

    # owed.csv
    owed_list = []
    for m in members_current:
        mid = m['member_id']
        total_owed = sum(v['amount_open'] for k, v in open_items.items() if v['member_id'] == mid and v['amount_open'] > 0)
        if total_owed > 0:
            owed_list.append({'member_id': mid, 'amount': fmt(total_owed)})
    owed_list.sort(key=lambda x: x['member_id'])
    write_csv_file(os.path.join(output_dir, 'owed.csv'), owed_list,
                   ['member_id', 'amount'])

    # open_items.csv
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

    # journal.csv
    write_csv_file(os.path.join(output_dir, 'journal.csv'),
                   [{'entry_id': e['entry_id'], 'date': e['date'], 'debit': e['debit'],
                     'credit': e['credit'], 'amount': e['amount'], 'text': e['text']} for e in sorted_entries],
                   ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])

    # trial_balance.csv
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

    # closing.json
    income = sum(float(e['amount']) for e in sorted_entries if e['credit'].startswith('3'))
    expenses = sum(float(e['amount']) for e in sorted_entries if e['debit'].startswith('4'))
    result = round2(income - expenses)
    balances = {}
    for acc in ['1000', '1020', '1100', '2000', '2100']:
        d = account_debit.get(acc, 0)
        c = account_credit.get(acc, 0)
        balances[acc] = round2(d - c)
    write_json_file(os.path.join(output_dir, 'closing.json'), {
        'year': year, 'income': round2(income), 'expenses': round2(expenses),
        'result': result, 'balances': balances,
    })

    # reminders.csv
    write_csv_file(os.path.join(output_dir, 'reminders.csv'), reminders_list,
                   ['member_id', 'year', 'level', 'open_amount', 'fee'])

    # letters/
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for r in reminders_list:
        mid = r['member_id']
        m = member_by_id[mid]
        level = r['level']
        fee = r['fee']
        open_items_for_member = get_member_items_ordered(mid)
        letter_text = f"""{m['first_name']} {m['last_name']}
{m['street']}
{m['zip']} {m['city']}

Reminder {level} for the membership fee {year}

Dear {m['first_name']} {m['last_name']},

according to our records the following amounts are still open:
"""
        for key, item in open_items_for_member:
            if item['amount_open'] > 0:
                letter_text += f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}\n"
        if fee > 0:
            letter_text += f"  {year} reminder_fee {fmt(fee)}\n"
        letter_text += f"\nTotal: {fmt(r['open_amount'] + fee)}\n\n"
        if level == 1:
            letter_text += "Please pay within 30 days.\n"
        elif level == 2:
            letter_text += "Please pay within 14 days.\n"
        elif level == 3:
            letter_text += "This is our final notice. Please pay within 10 days.\n"
        letter_text += "\nSC Example, treasurer\n"
        write_text_file(os.path.join(letters_dir, f'{mid}.txt'), letter_text)

    # pain008.xml
    if collections_list:
        frst = [c for c in collections_list if c['sequence'] == 'FRST']
        rcur = [c for c in collections_list if c['sequence'] == 'RCUR']
        frst.sort(key=lambda x: x['member_id'])
        rcur.sort(key=lambda x: x['member_id'])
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
        xml_lines.append('  <PmtInf>')
        xml_lines.append(f'    <PmtInfId>DD-{year}</PmtInfId>')
        xml_lines.append('    <PmtMtd>TRF</PmtMtd>')
        xml_lines.append('    <BtchBookg>false</BtchBookg>')
        xml_lines.append(f'    <NbOfTxs>{len(all_txs)}</NbOfTxs>')
        xml_lines.append(f'    <CtrlSum>{fmt(ctrl_sum)}</CtrlSum>')
        xml_lines.append('    <PmtInfAttr>')
        xml_lines.append(f'      <ReqdColltnDt>{collection_date}</ReqdColltnDt>')
        xml_lines.append('    </PmtInfAttr>')
        for c in all_txs:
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

    # collections.csv
    write_csv_file(os.path.join(output_dir, 'collections.csv'),
                   [{'mandate_id': c['mandate_id'], 'member_id': c['member_id'],
                     'sequence': c['sequence'], 'amount': fmt(c['amount'])} for c in collections_list],
                   ['mandate_id', 'member_id', 'sequence', 'amount'])

    # event_participants.csv
    event_participants.sort(key=lambda x: (x['event_id'], x.get('registered_at', ''), x['reg_id']))
    write_csv_file(os.path.join(output_dir, 'event_participants.csv'), event_participants,
                   ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])

    # events_summary.csv
    events_summary.sort(key=lambda x: x['event_id'])
    write_csv_file(os.path.join(output_dir, 'events_summary.csv'), events_summary,
                   ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                    'income_members', 'income_guests'])

    # report.json
    members_on_today = [m for m in members_current if not parse_date(m.get('left', '')) or parse_date(m.get('left', '')) > today]
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0}
    for m in members_on_today:
        cls = get_fee_class_for_date(m, today)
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

    # privacy_log.csv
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
