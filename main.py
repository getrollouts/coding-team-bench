"""Club administration - medium version (sections 1-6, 8)"""
import csv
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

def r2(val):
    if val is None:
        return Decimal('0.00')
    return Decimal(str(val)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def fmt(val):
    return str(r2(val))

def parse_date(s):
    if not s or s.strip() == '':
        return None
    try:
        return date.fromisoformat(s.strip())
    except:
        return None

def load_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)

def save_csv(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow(row)

def normalise(text):
    if not text:
        return ''
    s = str(text).lower()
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
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j+1]+1, curr[j]+1, prev[j]+(c1!=c2)))
        prev = curr
    return prev[-1]

def is_under_18(birth_date, on_date):
    if not birth_date:
        return False
    dob_18 = date(birth_date.year + 18, birth_date.month, birth_date.day)
    return on_date < dob_18

def is_65_or_older(birth_date, on_date):
    if not birth_date:
        return False
    dob_65 = date(birth_date.year + 65, birth_date.month, birth_date.day)
    return on_date >= dob_65

def main():
    if len(sys.argv) < 2 or sys.argv[1] == 'serve':
        print("Usage: python main.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    config = load_json(os.path.join(input_dir, 'config.json'))
    if not config:
        print("config.json missing", file=sys.stderr)
        sys.exit(2)

    year = config['year']
    today = parse_date(config['today'])
    fees_cfg = config['fees']
    family_cap = Decimal(str(config['family_cap']))
    due_date = parse_date(config['due_date'])
    collection_date = parse_date(config['collection_date'])
    creditor = config['creditor']
    return_fee_val = Decimal(str(config.get('return_fee', 5)))
    reminder_fees = {k: Decimal(v) for k, v in config.get('reminder_fees', {}).items()}

    members_rows = load_csv(os.path.join(input_dir, 'members.csv'))
    changes_rows = load_csv(os.path.join(input_dir, 'member_changes.csv'))
    open_items_prev_rows = load_csv(os.path.join(input_dir, 'open_items_prev.csv'))
    credits_prev_rows = load_csv(os.path.join(input_dir, 'credits_prev.csv'))
    discounts_rows = load_csv(os.path.join(input_dir, 'discounts.csv'))
    bank_csv_files = sorted(f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv'))
    camt_files = sorted(f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml'))
    reminder_blocks_rows = load_csv(os.path.join(input_dir, 'reminder_blocks.csv'))
    reminders_prev_rows = load_csv(os.path.join(input_dir, 'reminders_prev.csv'))
    mandates_rows = load_csv(os.path.join(input_dir, 'mandates.csv')) if os.path.exists(os.path.join(input_dir, 'mandates.csv')) else []
    collections_prev_rows = load_csv(os.path.join(input_dir, 'collections_prev.csv')) if os.path.exists(os.path.join(input_dir, 'collections_prev.csv')) else []
    privacy_rows = load_csv(os.path.join(input_dir, 'privacy_requests.csv')) if os.path.exists(os.path.join(input_dir, 'privacy_requests.csv')) else []
    events_rows = load_csv(os.path.join(input_dir, 'events.csv')) if os.path.exists(os.path.join(input_dir, 'events.csv')) else []
    registrations_rows = load_csv(os.path.join(input_dir, 'registrations.csv')) if os.path.exists(os.path.join(input_dir, 'registrations.csv')) else []
    expenses_rows = load_csv(os.path.join(input_dir, 'expenses.csv')) if os.path.exists(os.path.join(input_dir, 'expenses.csv')) else []
    opening_balances_rows = load_csv(os.path.join(input_dir, 'opening_balances.csv')) if os.path.exists(os.path.join(input_dir, 'opening_balances.csv')) else []

    # Build members dict
    members = {}
    for row in members_rows:
        mid = row['member_id']
        members[mid] = {
            'member_id': mid,
            'first_name': row.get('first_name', ''),
            'last_name': row.get('last_name', ''),
            'birth_date': row.get('birth_date', ''),
            'street': row.get('street', ''),
            'zip': row.get('zip', ''),
            'city': row.get('city', ''),
            'email': row.get('email', ''),
            'iban': row.get('iban', ''),
            'family_id': row.get('family_id', ''),
            'status': row.get('status', 'regular'),
            'joined': row.get('joined', ''),
            'left': row.get('left', ''),
            'status_changes': [],
        }

    audit_entries = []
    rejected_changes = []

    def change_sort_key(c):
        d = parse_date(c.get('date', '')) or date.min
        cid = c.get('change_id', '')
        return (d, int(cid) if cid.isdigit() else 0, cid)

    changes_sorted = sorted(changes_rows, key=change_sort_key)

    for change in changes_sorted:
        cid = change.get('change_id', '')
        cdate = parse_date(change.get('date', ''))
        mid = change.get('member_id', '')
        field = change.get('field', '')
        new_value = change.get('new_value', '')

        if cdate is None or cdate > today:
            continue

        if mid not in members:
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_member'})
            continue

        if field not in members[mid] or field == 'member_id':
            rejected_changes.append({'change_id': cid, 'member_id': mid, 'field': field, 'reason': 'unknown_field'})
            continue

        old_value = members[mid].get(field, '')

        if field == 'status':
            members[mid]['status_changes'].append((cdate, old_value, new_value))
        elif field == 'left':
            members[mid]['left'] = new_value
        else:
            members[mid][field] = new_value

        audit_entries.append({'date': str(cdate), 'change_id': cid, 'member_id': mid,
                              'field': field, 'old_value': old_value, 'new_value': new_value})

    def get_effective_status(member, on_date):
        status = member['status']
        if 'status_changes' in member:
            for cd, old_s, new_s in member['status_changes']:
                if cd <= on_date:
                    status = new_s
        return status

    def get_fee_class(member, on_date):
        status = get_effective_status(member, on_date)
        birth_date = parse_date(member['birth_date'])
        if status == 'honorary':
            return 'honorary'
        if is_under_18(birth_date, on_date):
            return 'youth'
        if status == 'student':
            return 'student'
        if status == 'pensioner' or is_65_or_older(birth_date, on_date):
            return 'pensioner'
        return 'adult'

    def member_owes_half(member, half_start, half_end):
        joined = parse_date(member['joined'])
        left = parse_date(member['left'])
        if joined is None:
            return False
        active_start = max(joined, half_start)
        if left is not None:
            active_end = min(left, half_end)
        else:
            active_end = half_end
        return active_start <= active_end

    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_rows = []
    family_groups = defaultdict(list)

    for mid in sorted(members.keys()):
        m = members[mid]
        owes_h1 = member_owes_half(m, h1_start, h1_end)
        owes_h2 = member_owes_half(m, h2_start, h2_end)
        if not owes_h1 and not owes_h2:
            continue

        if owes_h1:
            first_h1 = max(h1_start, parse_date(m['joined']) or h1_start)
            class_h1 = get_fee_class(m, first_h1)
            fee_h1_base = Decimal(str(fees_cfg.get(class_h1, 120))) / 2
        else:
            class_h1 = ''
            fee_h1_base = Decimal('0.00')

        if owes_h2:
            first_h2 = max(h2_start, parse_date(m['joined']) or h2_start)
            class_h2 = get_fee_class(m, first_h2)
            fee_h2_base = Decimal(str(fees_cfg.get(class_h2, 120))) / 2
        else:
            class_h2 = ''
            fee_h2_base = Decimal('0.00')

        discount = Decimal('0.00')
        for d in discounts_rows:
            if d.get('member_id') == mid and str(d.get('year', '')) == str(year):
                pct = Decimal(d.get('percent', '0')) / 100
                total_fee = fee_h1_base + fee_h2_base
                discount = r2(total_fee * pct)
                break

        if m['family_id'] and m['family_id'] != '':
            family_groups[m['family_id']].append({
                'member': m, 'class_h1': class_h1, 'class_h2': class_h2,
                'fee_h1': fee_h1_base, 'fee_h2': fee_h2_base,
                'discount': discount,
                'fee_before_family': fee_h1_base + fee_h2_base - discount,
            })
        else:
            fee_h1 = r2(fee_h1_base)
            fee_h2 = r2(fee_h2_base)
            fee = r2(fee_h1 + fee_h2 - discount)
            fee_rows.append({
                'member_id': mid, 'year': year,
                'class_h1': class_h1, 'class_h2': class_h2,
                'fee_h1': fmt(fee_h1), 'fee_h2': fmt(fee_h2),
                'discount': fmt(discount), 'family_reduction': '0.00',
                'fee': fmt(fee),
            })

    for fid, group in family_groups.items():
        def sort_key(item):
            m = item['member']
            bd = parse_date(m['birth_date']) or date.max
            mid = m['member_id']
            return (-bd.toordinal(), -int(mid[1:]))
        group.sort(key=sort_key)

        total = sum(item['fee_before_family'] for item in group)
        if total > family_cap:
            remaining_reduction = total - family_cap
            for item in group:
                if remaining_reduction <= 0:
                    break
                can_reduce = item['fee_before_family']
                reduce = min(can_reduce, remaining_reduction)
                item['family_reduction'] = reduce
                remaining_reduction -= reduce
            for item in group:
                fee_h1 = r2(item['fee_h1'])
                fee_h2 = r2(item['fee_h2'])
                discount = item['discount']
                fr = r2(item.get('family_reduction', Decimal('0.00')))
                fee = r2(fee_h1 + fee_h2 - discount - fr)
                fee_rows.append({
                    'member_id': item['member']['member_id'], 'year': year,
                    'class_h1': item['class_h1'], 'class_h2': item['class_h2'],
                    'fee_h1': fmt(fee_h1), 'fee_h2': fmt(fee_h2),
                    'discount': fmt(discount), 'family_reduction': fmt(fr),
                    'fee': fmt(fee),
                })
        else:
            for item in group:
                fee_h1 = r2(item['fee_h1'])
                fee_h2 = r2(item['fee_h2'])
                discount = item['discount']
                fee = r2(fee_h1 + fee_h2 - discount)
                fee_rows.append({
                    'member_id': item['member']['member_id'], 'year': year,
                    'class_h1': item['class_h1'], 'class_h2': item['class_h2'],
                    'fee_h1': fmt(fee_h1), 'fee_h2': fmt(fee_h2),
                    'discount': fmt(discount), 'family_reduction': '0.00',
                    'fee': fmt(fee),
                })

    fee_rows.sort(key=lambda r: r['member_id'])

    # Build open items
    open_items = []
    for row in open_items_prev_rows:
        item_year = int(row['year'])
        item_date = row.get('date', '')
        if not item_date:
            item_date = f'{item_year}-01-01'
        open_items.append({
            'member_id': row['member_id'],
            'year': item_year,
            'kind': row['kind'],
            'date': item_date,
            'amount_original': Decimal(row['amount']),
            'amount_open': Decimal(row['amount']),
            'event_id': row.get('event_id', ''),
        })

    for fr in fee_rows:
        fee_val = Decimal(fr['fee'])
        if fee_val > 0:
            mid = fr['member_id']
            joined = parse_date(members[mid]['joined'])
            item_date = max(date(year, 1, 1), joined) if joined else date(year, 1, 1)
            open_items.append({
                'member_id': mid, 'year': year, 'kind': 'fee',
                'date': str(item_date),
                'amount_original': fee_val, 'amount_open': fee_val,
                'event_id': '',
            })

    def item_sort_key(item):
        kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
        return (item['member_id'], item['year'], kind_order.get(item['kind'], 99), item['date'], item.get('event_id', ''))

    open_items.sort(key=item_sort_key)

    # R-47: Use credits before bank lines (date 01-01 of year)
    credits = {}
    for row in credits_prev_rows:
        mid = row['member_id']
        credits[mid] = credits.get(mid, Decimal('0.00')) + Decimal(row['amount'])

    # Apply credits before bank lines and record allocations
    allocations_pre = []  # R-47 allocations before bank lines
    for mid, credit_amt in list(credits.items()):
        if credit_amt <= 0:
            continue
        member_items = [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0]
        remaining_credit = credit_amt
        for item in member_items:
            if remaining_credit <= 0:
                break
            pay = min(remaining_credit, item['amount_open'])
            allocations_pre.append({'booking_id': '', 'date': str(date(year, 1, 1)),
                'member_id': mid, 'rule': 'R-47', 'item_year': item['year'],
                'item_kind': item['kind'], 'amount': fmt(pay)})
            item['amount_open'] = r2(item['amount_open'] - pay)
            remaining_credit = r2(remaining_credit - pay)
        # Update the credit with remaining amount
        if remaining_credit > 0:
            credits[mid] = remaining_credit
        else:
            del credits[mid]

    # Load bank lines
    bank_lines = []
    for fname in bank_csv_files:
        fpath = os.path.join(input_dir, fname)
        for row in load_csv(fpath):
            bank_lines.append({
                'booking_id': row['booking_id'],
                'date': row['date'],
                'amount': Decimal(row['amount']),
                'sender': row.get('sender', ''),
                'sender_iban': row.get('sender_iban', ''),
                'reference': row.get('reference', ''),
                'source': 'csv',
                'file': fname,
                'RvslInd': False,
            })

    for fname in camt_files:
        fpath = os.path.join(input_dir, fname)
        try:
            import xml.etree.ElementTree as ET
            tree = ET.parse(fpath)
            root = tree.getroot()
            ns_match = re.match(r'\{(.+?)\}', root.tag)
            ns = ns_match.group(1) if ns_match else ''
            for ntry in root.findall(f'.//{{{ns}}}Ntry'):
                acct_svc_ref = ntry.find(f'.//{{{ns}}}AcctSvcrRef')
                ntry_ref = ntry.find(f'.//{{{ns}}}NtryRef')
                booking_id = ''
                if acct_svc_ref is not None and acct_svc_ref.text:
                    booking_id = acct_svc_ref.text
                elif ntry_ref is not None and ntry_ref.text:
                    booking_id = ntry_ref.text
                bookg_dt = ntry.find(f'.//{{{ns}}}BookgDt/{{{ns}}}Dt')
                booking_date = bookg_dt.text if bookg_dt is not None and bookg_dt.text else ''
                amt_elem = ntry.find(f'.//{{{ns}}}Amt')
                amount = Decimal(amt_elem.text) if amt_elem is not None and amt_elem.text else Decimal('0')
                cdt_dbt = ntry.find(f'.//{{{ns}}}CdtDbtInd')
                if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                    amount = -amount
                rvsl_ind = ntry.find(f'.//{{{ns}}}RvslInd')
                is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
                txdtls = ntry.find(f'.//{{{ns}}}NtryDtls/{{{ns}}}TxDtls')
                sender = ''
                sender_iban = ''
                reference = ''
                if txdtls is not None:
                    rltd_pties = txdtls.find(f'.//{{{ns}}}RltdPties')
                    if rltd_pties is not None:
                        dbtr = rltd_pties.find(f'.//{{{ns}}}Dbtr')
                        if dbtr is not None:
                            nm = dbtr.find(f'.//{{{ns}}}Nm')
                            if nm is not None and nm.text:
                                sender = nm.text
                            else:
                                pty = dbtr.find(f'.//{{{ns}}}Pty')
                                if pty is not None:
                                    nm2 = pty.find(f'.//{{{ns}}}Nm')
                                    if nm2 is not None and nm2.text:
                                        sender = nm2.text
                        dbtr_acct = rltd_pties.find(f'.//{{{ns}}}DbtrAcct')
                        if dbtr_acct is not None:
                            iban_elem = dbtr_acct.find(f'.//{{{ns}}}Id/{{{ns}}}IBAN')
                            if iban_elem is not None and iban_elem.text:
                                sender_iban = iban_elem.text
                    rmt_inf = txdtls.find(f'.//{{{ns}}}RmtInf')
                    if rmt_inf is not None:
                        ustrd_list = rmt_inf.findall(f'.//{{{ns}}}Ustrd')
                        reference = ' '.join(u.text for u in ustrd_list if u.text)
                bank_lines.append({
                    'booking_id': booking_id, 'date': booking_date,
                    'amount': amount, 'sender': sender,
                    'sender_iban': sender_iban, 'reference': reference,
                    'source': 'camt', 'file': fname,
                    'RvslInd': is_return,
                })
        except Exception as e:
            print(f"Warning: Could not parse {fname}: {e}", file=sys.stderr)

    # Deduplicate bank lines (CAMT wins over CSV, then by file name)
    seen_ids = {}
    for line in bank_lines:
        bid = line['booking_id']
        if bid in seen_ids:
            existing = seen_ids[bid]
            if existing['source'] == 'csv' and line['source'] == 'camt':
                seen_ids[bid] = line
            elif existing['file'] > line['file']:
                seen_ids[bid] = line
        else:
            seen_ids[bid] = line
    bank_lines = list(seen_ids.values())
    bank_lines.sort(key=lambda l: (parse_date(l['date']) or date.min, l['booking_id']))

    # Process allocations
    allocations = []
    unmatched = []

    def extract_member_ids_from_reference(ref):
        pattern = r'(?<![a-zA-Z0-9])M[\s-]?\d{4}(?![a-zA-Z0-9])'
        matches = re.findall(pattern, ref, re.IGNORECASE)
        result = []
        for m in matches:
            cleaned = re.sub(r'[\s-]', '', m).upper()
            if cleaned in members:
                result.append(cleaned)
        return result

    def find_member_by_iban(sender_iban):
        """R-42: IBAN match - exactly one member"""
        if not sender_iban:
            return None
        clean_iban = sender_iban.replace(' ', '').upper()
        matches = []
        for m in members.values():
            if m['iban'] and m['iban'].replace(' ', '').upper() == clean_iban:
                matches.append(m)
        if len(matches) == 1:
            return matches[0]
        return None

    def find_member_by_name(sender, reference):
        """R-43: Name match - exactly one member with Levenshtein <= 2 on consecutive words"""
        norm_sender = normalise(sender)
        norm_ref = normalise(reference)
        
        matches = []
        for m in members.values():
            nn1 = normalise(m['first_name'] + ' ' + m['last_name'])
            nn2 = normalise(m['last_name'] + ' ' + m['first_name'])
            
            for norm_text in [norm_ref, norm_sender]:
                if not norm_text:
                    continue
                name_parts = nn1.split() if nn1 else []
                name_parts2 = nn2.split() if nn2 else []
                text_parts = norm_text.split()
                
                # Check for consecutive word sequence with Levenshtein <= 2
                for np in [name_parts, name_parts2]:
                    if len(np) == 0:
                        continue
                    if len(np) <= len(text_parts):
                        for i in range(len(text_parts) - len(np) + 1):
                            # Join the consecutive words and compare with Levenshtein
                            seq = ' '.join(text_parts[i:i+len(np)])
                            if levenshtein(' '.join(np), seq) <= 2:
                                if m not in matches:
                                    matches.append(m)
                                break
            
            if m in matches:
                continue
            # Also check direct levenshtein on full normalized names
            for norm_text in [norm_ref, norm_sender]:
                if not norm_text:
                    continue
                if levenshtein(nn1, norm_text) <= 2:
                    if m not in matches:
                        matches.append(m)
                    break
                if levenshtein(nn2, norm_text) <= 2:
                    if m not in matches:
                        matches.append(m)
                    break
        
        if len(matches) == 1:
            return matches[0]
        return None

    def apply_payment_single(mid, amount, bid, date_str, rule):
        """Apply a payment to a single member's open items"""
        member_items = [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0]
        remaining = amount
        for item in member_items:
            if remaining <= 0:
                break
            pay = min(remaining, item['amount_open'])
            allocations.append({'booking_id': bid, 'date': date_str, 'member_id': mid,
                'rule': rule, 'item_year': item['year'],
                'item_kind': item['kind'], 'amount': fmt(pay)})
            item['amount_open'] = r2(item['amount_open'] - pay)
            remaining = r2(remaining - pay)
        if remaining > 0:
            allocations.append({'booking_id': bid, 'date': date_str, 'member_id': mid,
                'rule': rule, 'item_year': str(year),
                'item_kind': 'credit', 'amount': fmt(remaining)})

    def apply_family_payment_all(mid_list, total_amount, bid, date_str, rule):
        """Apply a family payment: distribute total amount across members in member_id order"""
        remaining = total_amount
        for mid in sorted(mid_list):
            member_items = [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0]
            for item in member_items:
                if remaining <= 0:
                    break
                pay = min(remaining, item['amount_open'])
                allocations.append({'booking_id': bid, 'date': date_str, 'member_id': mid,
                    'rule': rule, 'item_year': item['year'],
                    'item_kind': item['kind'], 'amount': fmt(pay)})
                item['amount_open'] = r2(item['amount_open'] - pay)
                remaining = r2(remaining - pay)
        if remaining > 0:
            # Credit goes to the member with lowest member_id
            lowest_mid = sorted(mid_list)[0]
            allocations.append({'booking_id': bid, 'date': date_str, 'member_id': lowest_mid,
                'rule': rule, 'item_year': str(year),
                'item_kind': 'credit', 'amount': fmt(remaining)})

    for line in bank_lines:
        bid = line['booking_id']
        amount = line['amount']
        date_str = line['date']
        reference = line['reference']
        sender = line['sender']
        is_return = line['RvslInd']

        if is_return or amount <= 0:
            continue

        matched = False

        # R-40: Member number in reference
        member_ids_in_ref = extract_member_ids_from_reference(reference)
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            apply_payment_single(mid, amount, bid, date_str, 'R-40')
            matched = True
        elif len(member_ids_in_ref) > 1:
            # R-45: Multiple member IDs
            # Allocate to each member up to their open amount, rest to last as credit
            remaining_total = amount
            for i, mid in enumerate(member_ids_in_ref):
                if i < len(member_ids_in_ref) - 1:
                    # Not the last member - pay up to remaining_total and open_amount
                    member_items = [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0]
                    for item in member_items:
                        pay = min(remaining_total, item['amount_open'])
                        allocations.append({'booking_id': bid, 'date': date_str, 'member_id': mid,
                            'rule': 'R-45', 'item_year': item['year'],
                            'item_kind': item['kind'], 'amount': fmt(pay)})
                        item['amount_open'] = r2(item['amount_open'] - pay)
                        remaining_total = r2(remaining_total - pay)
                        if remaining_total <= 0:
                            break
                else:
                    # Last member gets remaining (as credit if no open items)
                    apply_payment_single(mid, remaining_total, bid, date_str, 'R-45')
            matched = True

        if matched:
            continue

        # R-41: Family payment
        norm_ref = normalise(reference)
        norm_sender = normalise(sender)
        family_words = ['familie', 'family', 'fam']
        family_matched = False
        for word in family_words:
            if re.search(r'\b' + word + r'\b', norm_ref) or re.search(r'\b' + word + r'\b', norm_sender):
                family_matches = defaultdict(list)
                for m in members.values():
                    if m['family_id'] and m['family_id'] != '':
                        nl = normalise(m['last_name'])
                        if nl:
                            ref_parts = norm_ref.split()
                            sender_parts = norm_sender.split()
                            if nl in ref_parts or nl in sender_parts:
                                family_matches[m['family_id']].append(m)
                
                if len(family_matches) == 1:
                    fid = list(family_matches.keys())[0]
                    family_m = family_matches[fid]
                    apply_family_payment_all([m['member_id'] for m in family_m], amount, bid, date_str, 'R-41')
                    family_matched = True
                    break
                elif len(family_matches) > 1:
                    # Multiple families - try R-42 or R-43
                    iban_match = find_member_by_iban(line['sender_iban'])
                    if iban_match:
                        for fid, family_m in family_matches.items():
                            if any(m['member_id'] == iban_match['member_id'] for m in family_m):
                                apply_family_payment_all([m['member_id'] for m in family_m], amount, bid, date_str, 'R-41')
                                family_matched = True
                                break
                    if not family_matched:
                        name_match = find_member_by_name(sender, reference)
                        if name_match:
                            for fid, family_m in family_matches.items():
                                if name_match['member_id'] in [m['member_id'] for m in family_m]:
                                    apply_family_payment_all([m['member_id'] for m in family_m], amount, bid, date_str, 'R-41')
                                    family_matched = True
                                    break
                    if family_matched:
                        break
                if family_matched:
                    break
        if family_matched:
            continue

        # R-42: IBAN match
        iban_match = find_member_by_iban(line['sender_iban'])
        if iban_match:
            apply_payment_single(iban_match['member_id'], amount, bid, date_str, 'R-42')
            matched = True

        if matched:
            continue

        # R-43: Name match
        name_match = find_member_by_name(sender, reference)
        if name_match:
            apply_payment_single(name_match['member_id'], amount, bid, date_str, 'R-43')
            matched = True

        if matched:
            continue

        # R-44: Unmatched
        unmatched.append({'booking_id': bid, 'date': date_str, 'amount': fmt(amount),
                          'sender': sender, 'reference': reference, 'reason': 'no_match'})

    # Handle returns (R-48)
    for line in bank_lines:
        bid = line['booking_id']
        is_return = line['RvslInd']
        amount = line['amount']
        
        if is_return or amount < 0:
            return_match = re.search(r'RETURN\s+(\S+)', line['reference'], re.IGNORECASE)
            if return_match:
                orig_bid = return_match.group(1)
                orig_allocs = [a for a in allocations if a['booking_id'] == orig_bid]
                if orig_allocs:
                    return_date = parse_date(line['date']) or today
                    allocs_to_remove = []
                    for alloc in orig_allocs:
                        mid = alloc['member_id']
                        item_year = int(alloc['item_year']) if alloc['item_year'] else year
                        item_kind = alloc['item_kind']
                        amt = Decimal(alloc['amount'])
                        for item in open_items:
                            if item['member_id'] == mid and item['year'] == item_year and item['kind'] == item_kind:
                                item['amount_open'] = r2(item['amount_open'] + amt)
                                break
                        allocs_to_remove.append(alloc)
                    for alloc in allocs_to_remove:
                        allocations.remove(alloc)
                    member_allocs = [a for a in orig_allocs if a['item_kind'] != 'credit']
                    if member_allocs:
                        members_in_return = set(a['member_id'] for a in member_allocs)
                        lowest_mid = min(members_in_return)
                        open_items.append({
                            'member_id': lowest_mid, 'year': year,
                            'kind': 'return_fee', 'date': str(return_date),
                            'amount_original': return_fee_val, 'amount_open': return_fee_val,
                            'event_id': '',
                        })
                else:
                    unmatched.append({'booking_id': bid, 'date': line['date'], 'amount': fmt(abs(amount)),
                                      'sender': line['sender'], 'reference': line['reference'], 'reason': 'unknown_return'})
            else:
                if amount < 0:
                    unmatched.append({'booking_id': bid, 'date': line['date'], 'amount': fmt(abs(amount)),
                                      'sender': line['sender'], 'reference': line['reference'], 'reason': 'unknown_return'})

    # R-47: Use credits after bank lines (date today)
    for mid, credit_amt in list(credits.items()):
        if credit_amt <= 0:
            continue
        member_items = [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0]
        remaining_credit = credit_amt
        for item in member_items:
            if remaining_credit <= 0:
                break
            pay = min(remaining_credit, item['amount_open'])
            item['amount_open'] = r2(item['amount_open'] - pay)
            remaining_credit = r2(remaining_credit - pay)

    # Collect credits from allocations
    for alloc in allocations:
        if alloc['item_kind'] == 'credit':
            mid = alloc['member_id']
            credits[mid] = credits.get(mid, Decimal('0.00')) + Decimal(alloc['amount'])

    # Calculate owed amounts
    owed = defaultdict(lambda: Decimal('0.00'))
    for item in open_items:
        if item['amount_open'] > 0:
            owed[item['member_id']] = owed[item['member_id']] + item['amount_open']

    # Reminders
    reminders = []
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    reminder_blocks = {row['member_id'] for row in reminder_blocks_rows}

    member_overdue = defaultdict(list)
    for item in open_items:
        if item['year'] == year and item['kind'] == 'fee' and item['amount_open'] > 0:
            member_overdue[item['member_id']].append(item)

    for mid, items in member_overdue.items():
        if mid in reminder_blocks:
            continue
        
        has_active_mandate = False
        for mand in mandates_rows:
            if mand.get('member_id') == mid and mand.get('status') == 'active':
                signed = parse_date(mand.get('signed', ''))
                if signed and signed <= today:
                    has_active_mandate = True
                    break
        if has_active_mandate:
            continue
        
        open_before = owed.get(mid, Decimal('0.00'))
        if open_before < Decimal('5.00'):
            continue
        
        joined = parse_date(members[mid]['joined'])
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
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
        
        prev_levels = [int(r['level']) for r in reminders_prev_rows
                       if r.get('member_id') == mid and str(r.get('year')) == str(year)]
        max_prev = max(prev_levels) if prev_levels else 0
        new_level = min(level, max_prev + 1)
        if new_level <= max_prev:
            continue
        
        fee_amt = reminder_fees.get(str(new_level), Decimal('0'))
        reminders.append({'member_id': mid, 'year': year,
            'level': new_level, 'open_amount': fmt(open_before), 'fee': fmt(fee_amt)})
        
        m = members[mid]
        letter_lines = [f"{m['first_name']} {m['last_name']}", m['street'],
            f"{m['zip']} {m['city']}", '',
            f"Reminder {new_level} for the membership fee {year}", '',
            f"Dear {m['first_name']} {m['last_name']},", '',
            'according to our records the following amounts are still open:']
        member_items_sorted = sorted(
            [item for item in open_items if item['member_id'] == mid and item['amount_open'] > 0],
            key=item_sort_key)
        for item in member_items_sorted:
            letter_lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee_amt > 0:
            letter_lines.append(f"  {year} reminder_fee {fmt(fee_amt)}")
        total_open = open_before + fee_amt
        letter_lines.append('')
        letter_lines.append(f"Total: {fmt(total_open)}")
        letter_lines.append('')
        if new_level == 1:
            letter_lines.append('Please pay within 30 days.')
        elif new_level == 2:
            letter_lines.append('Please pay within 14 days.')
        elif new_level == 3:
            letter_lines.append('This is our final notice. Please pay within 10 days.')
        letter_lines.append('')
        letter_lines.append('SC Example, treasurer')
        letter_lines.append('')
        letter_path = os.path.join(letters_dir, f'{mid}.txt')
        with open(letter_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(letter_lines))

    # Add reminder fees to open items
    for rem in reminders:
        mid = rem['member_id']
        fee_amt = Decimal(rem['fee'])
        if fee_amt > 0:
            open_items.append({'member_id': mid, 'year': year,
                'kind': 'reminder_fee', 'date': str(today),
                'amount_original': fee_amt, 'amount_open': fee_amt, 'event_id': ''})
            owed[mid] = owed.get(mid, Decimal('0.00')) + fee_amt

    reminders.sort(key=lambda r: r['member_id'])

    # Build members_current
    members_current = []
    for mid in sorted(members.keys()):
        m = members[mid]
        status = m['status']
        if 'status_changes' in m:
            for cd, old_s, new_s in m['status_changes']:
                if cd <= today:
                    status = new_s
        members_current.append({
            'member_id': mid, 'first_name': m['first_name'], 'last_name': m['last_name'],
            'birth_date': m['birth_date'], 'street': m['street'], 'zip': m['zip'],
            'city': m['city'], 'email': m['email'], 'iban': m['iban'],
            'family_id': m['family_id'], 'status': status,
            'joined': m['joined'], 'left': m['left'],
        })

    # Duplicates
    duplicates = []
    member_list = list(members.values())
    email_map = defaultdict(list)
    for m in member_list:
        if m['email']:
            email_map[m['email'].lower()].append(m['member_id'])
    for email, mids in email_map.items():
        if len(mids) > 1:
            mids_sorted = sorted(mids)
            for i in range(len(mids_sorted)):
                for j in range(i+1, len(mids_sorted)):
                    duplicates.append({'member_id_a': mids_sorted[i], 'member_id_b': mids_sorted[j], 'reason': 'email'})
    for i in range(len(member_list)):
        for j in range(i+1, len(member_list)):
            m1, m2 = member_list[i], member_list[j]
            if m1['birth_date'] and m2['birth_date'] and m1['birth_date'] == m2['birth_date']:
                n1 = normalise(m1['first_name'] + ' ' + m1['last_name'])
                n2 = normalise(m2['first_name'] + ' ' + m2['last_name'])
                if n1 and n2 and levenshtein(n1, n2) <= 2:
                    mid1, mid2 = m1['member_id'], m2['member_id']
                    if mid1 > mid2:
                        mid1, mid2 = mid2, mid1
                    existing = {(d['member_id_a'], d['member_id_b']) for d in duplicates}
                    if (mid1, mid2) not in existing:
                        duplicates.append({'member_id_a': mid1, 'member_id_b': mid2, 'reason': 'name_birth'})
    duplicates.sort(key=lambda d: (d['member_id_a'], d['member_id_b']))

    # Save outputs - combine pre-allocations (R-47) with main allocations
    all_allocations = allocations_pre + allocations
    all_allocations.sort(key=lambda a: (a['date'], a['booking_id'] if a['booking_id'] else '', a['member_id']))
    
    save_csv(os.path.join(output_dir, 'members_current.csv'), members_current,
             ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
              'email', 'iban', 'family_id', 'status', 'joined', 'left'])
    save_csv(os.path.join(output_dir, 'duplicates.csv'), duplicates,
             ['member_id_a', 'member_id_b', 'reason'])
    save_csv(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
             ['change_id', 'member_id', 'field', 'reason'])
    save_csv(os.path.join(output_dir, 'audit.csv'), audit_entries,
             ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    save_csv(os.path.join(output_dir, 'fees.csv'), fee_rows,
             ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
              'discount', 'family_reduction', 'fee'])
    
    save_csv(os.path.join(output_dir, 'allocations.csv'), all_allocations,
             ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    save_csv(os.path.join(output_dir, 'unmatched.csv'), unmatched,
             ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
    credits_list = [{'member_id': mid, 'amount': fmt(amt)}
                    for mid, amt in sorted(credits.items()) if amt > 0]
    save_csv(os.path.join(output_dir, 'credits.csv'), credits_list,
             ['member_id', 'amount'])
    owed_list = [{'member_id': mid, 'amount': fmt(amt)}
                 for mid, amt in sorted(owed.items()) if amt > 0]
    save_csv(os.path.join(output_dir, 'owed.csv'), owed_list,
             ['member_id', 'amount'])
    open_items_output = []
    for item in open_items:
        if item['amount_open'] > 0:
            open_items_output.append({'member_id': item['member_id'], 'year': item['year'],
                'kind': item['kind'], 'date': item['date'],
                'amount_original': fmt(item['amount_original']),
                'amount_open': fmt(item['amount_open'])})
    open_items_output.sort(key=item_sort_key)
    save_csv(os.path.join(output_dir, 'open_items.csv'), open_items_output,
             ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])
    save_csv(os.path.join(output_dir, 'reminders.csv'), reminders,
             ['member_id', 'year', 'level', 'open_amount', 'fee'])
    print("Processing complete.", file=sys.stderr)

if __name__ == '__main__':
    main()
