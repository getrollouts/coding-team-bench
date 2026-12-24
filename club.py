#!/usr/bin/env python3
"""Club administration - medium version (sections 1-6, 8)"""
import sys, os, csv, json, re
from datetime import date, timedelta
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET
import unicodedata

def round2(val):
    return float(Decimal(str(val)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{val:.2f}"

def norm_name(name):
    if not name:
        return ''
    s = str(name).lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue')
    s = s.replace('\u00df', 'ss')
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
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j+1]+1, curr_row[j]+1, prev_row[j]+(c1!=c2)))
        prev_row = curr_row
    return prev_row[-1]

def parse_date(s):
    if not s:
        return None
    try:
        return date.fromisoformat(s)
    except:
        return None

def member_sort_key(mid):
    try:
        return int(mid[1:])
    except:
        return 999999

def safe_sort_key(mid):
    try:
        return int(mid[1:])
    except:
        return 999999

def load_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow(row)

def write_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        f.write('\n')

def write_text(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def parse_camt(path):
    results = []
    try:
        tree = ET.parse(path)
        root = tree.getroot()
        ns = ''
        for prefix, uri in root.nsitems():
            ns = f'{{{uri}}}'
            break
        for entry in root.iter(f'{ns}Ntry'):
            acct_svc_ref = entry.find(f'{ns}AcctSvcrRef')
            booking_id = acct_svc_ref.text if acct_svc_ref is not None else None
            if booking_id is None:
                ntry_ref = entry.find(f'{ns}NtryRef')
                booking_id = ntry_ref.text if ntry_ref is not None else None
            bookg_dt = entry.find(f'{ns}BookgDt/{ns}Dt')
            booking_date = parse_date(bookg_dt.text) if bookg_dt is not None else None
            amt_elem = entry.find(f'{ns}Amt')
            amount = float(amt_elem.text) if amt_elem is not None else 0
            cdt_dbt = entry.find(f'{ns}CdtDbtInd')
            if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                amount = -amount
            rvsl_ind = entry.find(f'{ns}RvslInd')
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
            tx_dtls = entry.find(f'{ns}NtryDtls/{ns}TxDtls')
            sender = ''
            sender_iban = ''
            reference = ''
            if tx_dtls is not None:
                dbtr = tx_dtls.find(f'{ns}RltdPties/{ns}Dbtr/{ns}Nm')
                if dbtr is None:
                    dbtr = tx_dtls.find(f'{ns}RltdPties/{ns}Dbtr/{ns}Pty/{ns}Nm')
                sender = dbtr.text if dbtr is not None else ''
                dbtr_acct = tx_dtls.find(f'{ns}RltdPties/{ns}DbtrAcct/{ns}Id/{ns}IBAN')
                sender_iban = dbtr_acct.text if dbtr_acct is not None else ''
                rmt_inf = tx_dtls.find(f'{ns}RmtInf')
                if rmt_inf is not None:
                    ustrd_elems = rmt_inf.findall(f'{ns}Ustrd')
                    if ustrd_elems:
                        reference = ' '.join(u.text or '' for u in ustrd_elems)
                    elif rmt_inf.text:
                        reference = rmt_inf.text or ''
            results.append({
                'booking_id': booking_id, 'date': booking_date,
                'amount': amount, 'sender': sender,
                'sender_iban': sender_iban, 'reference': reference,
                'is_return': is_return
            })
    except Exception as e:
        print(f"Error parsing CAMT {path}: {e}", file=sys.stderr)
    return results


def get_status_at_date(original_members, member_changes, member_id, target_date):
    """Get the status of a member at a specific date, considering changes."""
    status = original_members.get(member_id, {}).get('status', '') or 'regular'
    for ch in member_changes:
        if ch['member_id'] == member_id and ch['field'] == 'status':
            ch_date = parse_date(ch['date'])
            if ch_date is not None and ch_date <= target_date:
                status = ch['new_value']
    return status


def get_class_for_date(member, original_members, member_changes, d, year):
    """Get the fee class for a member on a specific date."""
    status = get_status_at_date(original_members, member_changes, member['member_id'], d)
    if status == 'honorary':
        return 'honorary'
    
    bd = parse_date(member.get('birth_date', ''))
    if bd:
        try:
            bday_this = date(d.year, bd.month, bd.day)
            if d >= bday_this:
                age = d.year - bd.year
            else:
                age = d.year - bd.year - 1
        except:
            age = 999
    else:
        age = 999
    
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def is_member_on_date(member, d):
    joined = parse_date(member.get('joined', ''))
    left = parse_date(member.get('left', ''))
    if joined is None:
        return False
    if d < joined:
        return False
    if left is not None and d > left:
        return False
    return True


def main():
    if len(sys.argv) < 3:
        print("Usage: club.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]

    with open(os.path.join(input_dir, 'config.json')) as f:
        config = json.load(f)
    year = config['year']
    today = parse_date(config['today'])
    fees_config = config['fees']
    family_cap = config['family_cap']
    due_date = parse_date(config['due_date'])
    collection_date = parse_date(config['collection_date'])
    return_fee = config['return_fee']
    reminder_fees_map = {int(k): v for k, v in config['reminder_fees'].items()}

    # Load original members (before changes)
    original_members = {}
    for row in load_csv(os.path.join(input_dir, 'members.csv')):
        original_members[row['member_id']] = dict(row)

    # Load all input files
    changes_rows = load_csv(os.path.join(input_dir, 'member_changes.csv'))
    open_items_prev_rows = load_csv(os.path.join(input_dir, 'open_items_prev.csv'))
    credits_prev_rows = load_csv(os.path.join(input_dir, 'credits_prev.csv'))
    discounts_rows = load_csv(os.path.join(input_dir, 'discounts.csv'))
    bank_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    camt_files = sorted([f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml')])
    reminder_blocks_rows = load_csv(os.path.join(input_dir, 'reminder_blocks.csv'))
    reminders_prev_rows = load_csv(os.path.join(input_dir, 'reminders_prev.csv'))
    privacy_rows = load_csv(os.path.join(input_dir, 'privacy_requests.csv'))
    mandates_rows = load_csv(os.path.join(input_dir, 'mandates.csv'))

    # ============================================================
    # Step 3: Apply member changes
    # ============================================================
    members = {k: dict(v) for k, v in original_members.items()}
    audit_entries = []
    rejected_changes = []
    changes_rows.sort(key=lambda r: (r['date'], r['change_id']))
    valid_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'}

    for ch in changes_rows:
        change_id = ch['change_id']
        ch_date = parse_date(ch['date'])
        member_id = ch['member_id']
        field = ch['field']
        new_value = ch['new_value']
        if ch_date and ch_date > today:
            continue
        if member_id not in members:
            rejected_changes.append({'change_id': change_id, 'member_id': member_id,
                                     'field': field, 'reason': 'unknown_member'})
            continue
        if field not in valid_fields:
            rejected_changes.append({'change_id': change_id, 'member_id': member_id,
                                     'field': field, 'reason': 'unknown_field'})
            continue
        old_value = members[member_id].get(field, '')
        members[member_id][field] = new_value
        audit_entries.append({'date': ch['date'], 'change_id': change_id,
                              'member_id': member_id, 'field': field,
                              'old_value': old_value, 'new_value': new_value})

    # ============================================================
    # Step 4: Compute fees
    # ============================================================
    fees_rows = []
    for member_id, member in sorted(members.items(), key=lambda x: member_sort_key(x[0])):
        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0
        h1_start = date(year, 1, 1)
        h1_end = date(year, 6, 30)
        h2_start = date(year, 7, 1)
        h2_end = date(year, 12, 31)

        if is_member_on_date(member, h1_start) or is_member_on_date(member, h1_end):
            first_day = None
            joined = parse_date(member.get('joined', ''))
            if joined and h1_start <= joined <= h1_end:
                first_day = joined
            elif is_member_on_date(member, h1_start):
                first_day = h1_start
            if first_day is not None:
                class_h1 = get_class_for_date(member, original_members, changes_rows, first_day, year)
                fee_h1 = fees_config.get(class_h1, 120) / 2.0

        if is_member_on_date(member, h2_start) or is_member_on_date(member, h2_end):
            first_day = None
            joined = parse_date(member.get('joined', ''))
            if joined and h2_start <= joined <= h2_end:
                first_day = joined
            elif is_member_on_date(member, h2_start):
                first_day = h2_start
            if first_day is not None:
                class_h2 = get_class_for_date(member, original_members, changes_rows, first_day, year)
                fee_h2 = fees_config.get(class_h2, 120) / 2.0

        total_fee = fee_h1 + fee_h2
        discount = 0.0
        for disc in discounts_rows:
            if disc['member_id'] == member_id and disc['year'] == str(year):
                discount = round2(total_fee * float(disc['percent']) / 100.0)
                break

        fees_rows.append({
            'member_id': member_id, 'year': str(year),
            'class_h1': class_h1, 'class_h2': class_h2,
            'fee_h1': fmt(fee_h1), 'fee_h2': fmt(fee_h2),
            'discount': fmt(discount),
            'family_reduction': 0.0,
            'fee_raw': round2(total_fee - discount),
        })

    # Family cap
    family_groups = defaultdict(list)
    for fr in fees_rows:
        fid = members.get(fr['member_id'], {}).get('family_id', '')
        if fid:
            family_groups[fid].append(fr['member_id'])

    for fid, mids in family_groups.items():
        family_total = sum(next((f['fee_raw'] for f in fees_rows if f['member_id'] == mid), 0) for mid in mids)
        if family_total > family_cap:
            sorted_mids = sorted(mids, key=lambda m: (members[m].get('birth_date', ''), m), reverse=True)
            remaining_reduction = round2(family_total - family_cap)
            for mid in sorted_mids:
                if remaining_reduction <= 0:
                    break
                fr = next((f for f in fees_rows if f['member_id'] == mid), None)
                if fr:
                    current_fee = fr['fee_raw']
                    actual_reduction = round2(min(current_fee, remaining_reduction))
                    fr['family_reduction'] = actual_reduction
                    fr['fee_raw'] = round2(current_fee - actual_reduction)
                    remaining_reduction = round2(remaining_reduction - actual_reduction)

    fees_output = []
    for fr in fees_rows:
        if fr['class_h1'] or fr['class_h2']:
            fees_output.append({
                'member_id': fr['member_id'], 'year': fr['year'],
                'class_h1': fr['class_h1'], 'class_h2': fr['class_h2'],
                'fee_h1': fr['fee_h1'], 'fee_h2': fr['fee_h2'],
                'discount': fr['discount'],
                'family_reduction': fmt(fr['family_reduction']),
                'fee': fmt(fr['fee_raw'])
            })

    write_csv(os.path.join(output_dir, 'fees.csv'), fees_output,
              ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
               'discount', 'family_reduction', 'fee'])

    # ============================================================
    # Step 5: Open items
    # ============================================================
    open_items = []
    for row in open_items_prev_rows:
        open_items.append({
            'member_id': row['member_id'], 'year': int(row['year']),
            'kind': row['kind'], 'date': date(int(row['year']), 1, 1),
            'amount_original': float(row['amount']), 'amount_open': float(row['amount']),
            'event_id': ''
        })

    for fr in fees_rows:
        fee_val = fr['fee_raw']
        if fee_val > 0:
            mid = fr['member_id']
            member = members.get(mid, {})
            joined = parse_date(member.get('joined', ''))
            item_date = date(year, 1, 1)
            if joined and joined > date(year, 1, 1):
                item_date = joined
            open_items.append({
                'member_id': mid, 'year': year, 'kind': 'fee',
                'date': item_date, 'amount_original': fee_val,
                'amount_open': fee_val, 'event_id': ''
            })

    def item_sort_key(item):
        kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
        return (item['member_id'], item['year'], kind_order.get(item['kind'], 99),
                item['date'], item['event_id'])
    open_items.sort(key=item_sort_key)


    # ============================================================
    # Step 6: Process payments
    # ============================================================
    # Build family lookup
    family_members = defaultdict(list)
    for mid, mem in members.items():
        fid = mem.get('family_id', '')
        if fid:
            family_members[fid].append(mid)

    # R-47: Use credits before bank lines
    credits = {}
    for cr in credits_prev_rows:
        if cr.get('member_id', '').strip():
            credits[cr['member_id']] = float(cr['amount'])

    allocations = []
    unmatched_list = []
    payment_members = {}  # booking_id -> list of member_ids

    mid_pattern = re.compile(r'(?<![A-Za-z0-9])M[\s\-]?\d{4}(?![A-Za-z0-9])', re.IGNORECASE)

    def find_member_id_in_ref(reference):
        """R-40: Find exactly one member ID in reference."""
        matches = mid_pattern.findall(reference)
        if not matches:
            return None
        cleaned = set()
        for m in matches:
            c = re.sub(r'[\s\-]', '', m).upper()
            if c.startswith('M') and len(c) == 5:
                cleaned.add(c)
        if len(cleaned) == 1:
            return cleaned.pop()
        return None

    def find_multiple_member_ids_in_ref(reference):
        """Find all unique member IDs in reference for R-45, in order of appearance."""
        matches = mid_pattern.findall(reference)
        cleaned_ids = []
        seen = set()
        for m in matches:
            c = re.sub(r'[\s\-]', '', m).upper()
            if c.startswith('M') and len(c) == 5 and c not in seen:
                seen.add(c)
                cleaned_ids.append(c)
        return cleaned_ids

    def find_by_sender_iban(sender_iban_val):
        """R-42: Match by sender_iban."""
        if not sender_iban_val:
            return None
        matches = []
        for mid, mem in members.items():
            if mem.get('iban', '') == sender_iban_val:
                matches.append(mid)
        if len(matches) == 1:
            return matches[0]
        return None

    def find_by_reference_name(reference_val, members_dict):
        """R-43: Match by reference using Levenshtein on consecutive words."""
        if not reference_val:
            return None
        norm_ref = norm_name(reference_val)
        words = norm_ref.split()
        if not words:
            return None
        matches = []
        for mid, mem in members_dict.items():
            for name_form in [
                norm_name(f"{mem.get('first_name', '')} {mem.get('last_name', '')}"),
                norm_name(f"{mem.get('last_name', '')} {mem.get('first_name', '')}")
            ]:
                if not name_form:
                    continue
                name_words = name_form.split()
                if len(name_words) > len(words):
                    continue
                # Check all sequences of consecutive words of the same length
                for i in range(len(words) - len(name_words) + 1):
                    seq = ' '.join(words[i:i+len(name_words)])
                    if levenshtein(seq, name_form) <= 2:
                        if mid not in matches:
                            matches.append(mid)
                        break
                if mid in matches:
                    break
        if len(matches) == 1:
            return matches[0]
        return None

    def find_by_name_combined(reference_val, sender_val, members_dict):
        """R-43: Match by name using Levenshtein on consecutive words in reference OR sender.
        Returns the member ID if exactly one member matches, None otherwise."""
        if not reference_val and not sender_val:
            return None
        matches = set()
        for mid, mem in members_dict.items():
            for name_form in [
                norm_name(f"{mem.get('first_name', '')} {mem.get('last_name', '')}"),
                norm_name(f"{mem.get('last_name', '')} {mem.get('first_name', '')}")
            ]:
                if not name_form:
                    continue
                name_words = name_form.split()
                if not name_words:
                    continue
                # Check reference
                if reference_val:
                    norm_ref = norm_name(reference_val)
                    ref_words = norm_ref.split()
                    if ref_words and len(name_words) <= len(ref_words):
                        for i in range(len(ref_words) - len(name_words) + 1):
                            seq = ' '.join(ref_words[i:i+len(name_words)])
                            if levenshtein(seq, name_form) <= 2:
                                matches.add(mid)
                                break
                # Check sender
                if sender_val:
                    norm_sender = norm_name(sender_val)
                    sender_words = norm_sender.split()
                    if sender_words and len(name_words) <= len(sender_words):
                        for i in range(len(sender_words) - len(name_words) + 1):
                            seq = ' '.join(sender_words[i:i+len(sender_words)])
                            if levenshtein(seq, name_form) <= 2:
                                matches.add(mid)
                                break
        if len(matches) == 1:
            return list(matches)[0]
        return None

    def find_family_match(reference, sender, sender_iban_val, ref_name_result=None):
        """R-41: Family matching."""
        norm_ref = norm_name(reference)
        norm_sender = norm_name(sender)
        
        for norm_text in [norm_ref, norm_sender]:
            for kw in ['familie', 'family', 'fam']:
                if kw not in norm_text:
                    continue
                idx = norm_text.index(kw)
                after_kw = norm_text[idx + len(kw):].strip()
                match = re.match(r'(\w+)', after_kw)
                if not match:
                    continue
                last_name_candidate = match.group(1)
                
                candidates = []
                for fid, mids in family_members.items():
                    if not mids:
                        continue
                    norm_last = norm_name(members[mids[0]].get('last_name', ''))
                    if norm_last == last_name_candidate:
                        candidates.append(fid)
                
                if len(candidates) == 1:
                    return list(family_members[candidates[0]])
                elif len(candidates) > 1:
                    # Try R-42 first (sender_iban)
                    matched_by_iban = find_by_sender_iban(sender_iban_val)
                    if matched_by_iban:
                        for fid in candidates:
                            if matched_by_iban in family_members[fid]:
                                return list(family_members[fid])
                    # Try R-43 on reference first, then sender
                    matched_by_ref = ref_name_result
                    if matched_by_ref:
                        for fid in candidates:
                            if matched_by_ref in family_members[fid]:
                                return list(family_members[fid])
                    matched_by_sender = find_by_sender_name(sender)
                    if matched_by_sender:
                        for fid in candidates:
                            if matched_by_sender in family_members[fid]:
                                return list(family_members[fid])
                    # If neither narrows to exactly one family, unmatched
                    return None
        return None

    def allocate_to_items(bid, date_str, member_id, amount, rule):
        """Allocate amount to member's open items. Returns remaining."""
        remaining = amount
        member_items = [it for it in open_items
                        if it['member_id'] == member_id and it['amount_open'] > 0]
        for item in member_items:
            if remaining <= 0:
                break
            alloc = round2(min(remaining, item['amount_open']))
            item['amount_open'] = round2(item['amount_open'] - alloc)
            allocations.append({
                'booking_id': bid, 'date': date_str,
                'member_id': member_id, 'rule': rule,
                'item_year': str(item['year']), 'item_kind': item['kind'],
                'amount': fmt(alloc)
            })
            remaining = round2(remaining - alloc)
        return remaining

    def find_by_sender_name(sender_val):
        """R-43: Match by sender name."""
        if not sender_val:
            return None
        norm_sender = norm_name(sender_val)
        if not norm_sender:
            return None
        matches = []
        for mid, mem in members.items():
            full_name = norm_name(f"{mem.get('first_name', '')} {mem.get('last_name', '')}")
            if full_name == norm_sender:
                matches.append(mid)
        if len(matches) == 1:
            return matches[0]
        matches2 = []
        for mid, mem in members.items():
            full_name = norm_name(f"{mem.get('last_name', '')} {mem.get('first_name', '')}")
            if full_name == norm_sender:
                matches2.append(mid)
        if len(matches2) == 1:
            return matches2[0]
        return None


    # Collect all bank lines
    all_bank_lines = []
    seen_bids = set()

    for bf in bank_files:
        for row in load_csv(os.path.join(input_dir, bf)):
            bid = row['booking_id']
            if bid not in seen_bids:
                seen_bids.add(bid)
                all_bank_lines.append({
                    'booking_id': bid, 'date': parse_date(row['date']),
                    'amount': float(row['amount']), 'sender': row.get('sender', ''),
                    'sender_iban': row.get('sender_iban', ''),
                    'reference': row.get('reference', ''), 'is_return': False,
                })

    camt_lines = []
    for cf in camt_files:
        camt_lines.extend(parse_camt(os.path.join(input_dir, cf)))
    for cl in camt_lines:
        if cl['booking_id'] not in seen_bids:
            seen_bids.add(cl['booking_id'])
            all_bank_lines.append({**cl, 'is_camt': True})

    all_bank_lines.sort(key=lambda x: (x['date'] or date.min, x['booking_id']))

    # R-47: Use credits before bank lines (date 01-01 of year)
    for mid in sorted(credits.keys(), key=lambda x: safe_sort_key(x)):
        if mid not in members or credits[mid] <= 0:
            continue
        member_items = [it for it in open_items if it['member_id'] == mid and it['amount_open'] > 0]
        remaining_credit = credits[mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            use = round2(min(remaining_credit, item['amount_open']))
            item['amount_open'] = round2(item['amount_open'] - use)
            allocations.append({
                'booking_id': '', 'date': date(year, 1, 1).isoformat(),
                'member_id': mid, 'rule': 'R-47',
                'item_year': str(item['year']), 'item_kind': item['kind'],
                'amount': fmt(use)
            })
            remaining_credit = round2(remaining_credit - use)
        credits[mid] = remaining_credit

    for line in all_bank_lines:
        bid = line['booking_id']
        amount = line['amount']
        reference = line['reference']
        sender = line['sender']
        sender_iban_val = line['sender_iban']
        is_return = line.get('is_return', False)

        if is_return:
            ret_match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
            if ret_match:
                returned_bid = ret_match.group(1)
                if returned_bid in payment_members:
                    returned_mids = payment_members[returned_bid]
                    if returned_mids:
                        lowest_mid = min(returned_mids, key=lambda m: member_sort_key(m))
                        open_items.append({
                            'member_id': lowest_mid, 'year': year, 'kind': 'return_fee',
                            'date': line['date'] or date.min,
                            'amount_original': return_fee, 'amount_open': return_fee,
                            'event_id': ''
                        })
                    payment_members[bid] = returned_mids
                    unmatched_list.append({
                        'booking_id': bid, 'date': (line['date'] or date.min).isoformat(),
                        'amount': fmt(amount), 'sender': sender,
                        'reference': reference, 'reason': 'no_match'
                    })
                else:
                    unmatched_list.append({
                        'booking_id': bid, 'date': (line['date'] or date.min).isoformat(),
                        'amount': fmt(amount), 'sender': sender,
                        'reference': reference, 'reason': 'unknown_return'
                    })
            else:
                if amount < 0:
                    unmatched_list.append({
                        'booking_id': bid, 'date': (line['date'] or date.min).isoformat(),
                        'amount': fmt(amount), 'sender': sender,
                        'reference': reference, 'reason': 'no_match'
                    })
            continue

        if amount <= 0:
            unmatched_list.append({
                'booking_id': bid, 'date': (line['date'] or date.min).isoformat(),
                'amount': fmt(amount), 'sender': sender,
                'reference': reference, 'reason': 'negative'
            })
            continue

        date_str = (line['date'] or date.min).isoformat()

        # R-40: Member number in reference
        matched_member = find_member_id_in_ref(reference)
        rule = None

        if matched_member is None:
            # R-45: Multiple member IDs in reference
            multiple_ids = find_multiple_member_ids_in_ref(reference)
            if len(multiple_ids) > 1:
                remaining = amount
                allocated_mids = []
                for mid in multiple_ids:
                    if mid not in members:
                        continue
                    member_items = [it for it in open_items
                                    if it['member_id'] == mid and it['amount_open'] > 0]
                    for item in member_items:
                        if remaining <= 0:
                            break
                        alloc = round2(min(remaining, item['amount_open']))
                        item['amount_open'] = round2(item['amount_open'] - alloc)
                        allocations.append({
                            'booking_id': bid, 'date': date_str,
                            'member_id': mid, 'rule': 'R-45',
                            'item_year': str(item['year']), 'item_kind': item['kind'],
                            'amount': fmt(alloc)
                        })
                        remaining = round2(remaining - alloc)
                        if mid not in allocated_mids:
                            allocated_mids.append(mid)
                # Rest goes to the LAST member ID in the reference order
                if remaining > 0 and multiple_ids:
                    last_mid = multiple_ids[-1]
                    if last_mid in members:
                        credits[last_mid] = round2(credits.get(last_mid, 0) + remaining)
                        allocations.append({
                            'booking_id': bid, 'date': date_str,
                            'member_id': last_mid, 'rule': 'R-45',
                            'item_year': str(year), 'item_kind': 'credit',
                            'amount': fmt(remaining)
                        })
                payment_members[bid] = allocated_mids
                continue

            # R-43: Try name matching on reference first (for family disambiguation)
            ref_name_result = find_by_reference_name(reference, members)

            # R-41: Family
            family_mids = find_family_match(reference, sender, sender_iban_val, ref_name_result)
            if family_mids:
                remaining = amount
                for mid in family_mids:
                    if remaining <= 0:
                        break
                    member_items = [it for it in open_items
                                    if it['member_id'] == mid and it['amount_open'] > 0]
                    for item in member_items:
                        if remaining <= 0:
                            break
                        alloc = round2(min(remaining, item['amount_open']))
                        item['amount_open'] = round2(item['amount_open'] - alloc)
                        allocations.append({
                            'booking_id': bid, 'date': date_str,
                            'member_id': mid, 'rule': 'R-41',
                            'item_year': str(item['year']), 'item_kind': item['kind'],
                            'amount': fmt(alloc)
                        })
                        remaining = round2(remaining - alloc)
                if remaining > 0 and family_mids:
                    first_mid = min(family_mids, key=lambda m: member_sort_key(m))
                    credits[first_mid] = round2(credits.get(first_mid, 0) + remaining)
                    allocations.append({
                        'booking_id': bid, 'date': date_str,
                        'member_id': first_mid, 'rule': 'R-41',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': fmt(remaining)
                    })
                payment_members[bid] = list(family_mids)
                continue

        # If we have a matched member from R-40, use it
        if matched_member:
            rule = 'R-40'
        else:
            # R-42: Sender IBAN (before R-43)
            matched_member = find_by_sender_iban(sender_iban_val)
            if matched_member:
                rule = 'R-42'
            else:
                # R-43: Name matching on reference and sender combined
                matched_member = find_by_name_combined(reference, sender, members)
                if matched_member:
                    rule = 'R-43'
                else:
                    # R-44: Unmatched
                    unmatched_list.append({
                        'booking_id': bid, 'date': date_str,
                        'amount': fmt(amount), 'sender': sender,
                        'reference': reference, 'reason': 'no_match'
                    })
                    continue

        if matched_member and rule:
            remaining = allocate_to_items(bid, date_str, matched_member, amount, rule)
            if remaining > 0:
                credits[matched_member] = round2(credits.get(matched_member, 0) + remaining)
                allocations.append({
                    'booking_id': bid, 'date': date_str,
                    'member_id': matched_member, 'rule': rule,
                    'item_year': str(year), 'item_kind': 'credit',
                    'amount': fmt(remaining)
                })
            payment_members[bid] = [matched_member]

    # R-47: Use credits again after all bank lines (date = today)
    for mid in sorted(credits.keys(), key=lambda x: safe_sort_key(x)):
        if mid not in members or credits[mid] <= 0:
            continue
        member_items = [it for it in open_items if it['member_id'] == mid and it['amount_open'] > 0]
        remaining_credit = credits[mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            use = round2(min(remaining_credit, item['amount_open']))
            item['amount_open'] = round2(item['amount_open'] - use)
            allocations.append({
                'booking_id': '', 'date': today.isoformat(),
                'member_id': mid, 'rule': 'R-47',
                'item_year': str(item['year']), 'item_kind': item['kind'],
                'amount': fmt(use)
            })
            remaining_credit = round2(remaining_credit - use)
        credits[mid] = remaining_credit


    # ============================================================
    # F-01: members_current.csv
    # ============================================================
    members_current = []
    for mid in sorted(members.keys(), key=member_sort_key):
        m = members[mid]
        members_current.append({
            'member_id': mid, 'first_name': m.get('first_name', ''),
            'last_name': m.get('last_name', ''), 'birth_date': m.get('birth_date', ''),
            'street': m.get('street', ''), 'zip': m.get('zip', ''),
            'city': m.get('city', ''), 'email': m.get('email', ''),
            'iban': m.get('iban', ''), 'family_id': m.get('family_id', ''),
            'status': m.get('status', ''), 'joined': m.get('joined', ''),
            'left': m.get('left', '')
        })
    write_csv(os.path.join(output_dir, 'members_current.csv'), members_current,
              ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
               'email', 'iban', 'family_id', 'status', 'joined', 'left'])

    # F-02: duplicates.csv
    duplicates = []
    member_list = sorted(members.items(), key=lambda x: member_sort_key(x[0]))
    for i in range(len(member_list)):
        for j in range(i+1, len(member_list)):
            mid_a, mem_a = member_list[i]
            mid_b, mem_b = member_list[j]
            reason = None
            email_a = (mem_a.get('email') or '').strip()
            email_b = (mem_b.get('email') or '').strip()
            if email_a and email_b and email_a.lower() == email_b.lower():
                reason = 'email'
            if not reason:
                bd_a = mem_a.get('birth_date', '')
                bd_b = mem_b.get('birth_date', '')
                if bd_a and bd_b and bd_a == bd_b:
                    name_a = norm_name(f"{mem_a.get('first_name', '')} {mem_a.get('last_name', '')}")
                    name_b = norm_name(f"{mem_b.get('first_name', '')} {mem_b.get('last_name', '')}")
                    if levenshtein(name_a, name_b) <= 2:
                        reason = 'name_birth'
            if reason:
                duplicates.append({'member_id_a': mid_a, 'member_id_b': mid_b, 'reason': reason})
    write_csv(os.path.join(output_dir, 'duplicates.csv'), duplicates,
              ['member_id_a', 'member_id_b', 'reason'])

    # F-03: rejected_changes.csv
    write_csv(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes,
              ['change_id', 'member_id', 'field', 'reason'])

    # F-04: audit.csv
    for pr in privacy_rows:
        if pr.get('type') == 'delete':
            audit_entries.append({
                'date': pr['date'], 'change_id': pr['request_id'],
                'member_id': pr['member_id'], 'field': '*',
                'old_value': '', 'new_value': 'deleted'
            })
    write_csv(os.path.join(output_dir, 'audit.csv'), audit_entries,
              ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])

    # F-20: allocations.csv

    # Sort allocations by date, booking_id, member_id, item_year, item_kind (R-30 order), rule
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 4}
    allocations.sort(key=lambda x: (x['date'], x['booking_id'], x['member_id'], x['item_year'], kind_order.get(x['item_kind'], 99), x['rule']))


    write_csv(os.path.join(output_dir, 'allocations.csv'), allocations,
              ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])

    # F-21: unmatched.csv
    write_csv(os.path.join(output_dir, 'unmatched.csv'), unmatched_list,
              ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])

    # Step 8: Reminders
    # ============================================================
    reminder_blocks_set = set()
    for rb in reminder_blocks_rows:
        reminder_blocks_set.add(rb['member_id'])

    prev_reminders = defaultdict(int)
    for rr in reminders_prev_rows:
        if int(rr['year']) == year:
            prev_reminders[rr['member_id']] = max(prev_reminders[rr['member_id']], int(rr['level']))

    active_mandate_members = set()
    for md in mandates_rows:
        if md.get('status') == 'active' and md.get('signed'):
            signed_date = parse_date(md['signed'])
            if signed_date and signed_date <= today:
                member_id = md['member_id']
                member = members.get(member_id, {})
                left = parse_date(member.get('left', ''))
                if left is None or left > collection_date:
                    active_mandate_members.add(member_id)

    reminders_list = []
    member_owed = defaultdict(float)
    for mid in sorted(members.keys(), key=member_sort_key):
        if mid in reminder_blocks_set:
            continue
        if mid in active_mandate_members:
            continue
        
        # Check if member has an open fee item for the billed year
        member_fee_items = [it for it in open_items
                           if it['member_id'] == mid and it['kind'] == 'fee' and it['year'] == year
                           and it['amount_open'] > 0]
        if not member_fee_items:
            continue
        
        # Check owed amount (before reminder fees)
        owed_amt = 0.0
        for item in open_items:
            if item['member_id'] == mid and item['amount_open'] > 0:
                owed_amt += item['amount_open']
        owed_amt = round2(owed_amt)
        
        if owed_amt < 5.00:
            continue

        member = members[mid]
        joined = parse_date(member.get('joined', ''))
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
        else:
            level = 1

        prev_level = prev_reminders.get(mid, 0)
        new_level = min(level, prev_level + 1)

        if new_level <= prev_level:
            continue

        fee = reminder_fees_map.get(new_level, 0)
        reminders_list.append({
            'member_id': mid, 'year': str(year),
            'level': str(new_level), 'open_amount': fmt(owed_amt), 'fee': fmt(fee)
        })

    letters_dir = os.path.join(output_dir, "letters")
    os.makedirs(letters_dir, exist_ok=True)
    for rem in reminders_list:
        mid = rem['member_id']
        member = members[mid]
        level = int(rem['level'])
        fee = float(rem['fee'])
        open_amount = float(rem['open_amount'])
        letter = f"{member.get('first_name', '')} {member.get('last_name', '')}\n"
        letter += f"{member.get('street', '')}\n"
        letter += f"{member.get('zip', '')} {member.get('city', '')}\n"
        letter += f"\n"
        letter += f"Reminder {level} for the membership fee {year}\n"
        letter += f"\n"
        letter += f"Dear {member.get('first_name', '')} {member.get('last_name', '')},\n"
        letter += f"\n"
        letter += f"according to our records the following amounts are still open:\n"
        member_items = [it for it in open_items if it['member_id'] == mid and it['amount_open'] > 0]
        for item in member_items:
            letter += f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}\n"
        if fee > 0:
            letter += f"  {year} reminder_fee {fmt(fee)}\n"
        letter += f"\n"
        letter += f"Total: {fmt(open_amount + fee)}\n"
        letter += f"\n"
        if level == 1:
            letter += "Please pay within 30 days.\n"
        elif level == 2:
            letter += "Please pay within 14 days.\n"
        elif level == 3:
            letter += "This is our final notice. Please pay within 10 days.\n"
        letter += f"\nSC Example, treasurer\n"
        write_text(os.path.join(letters_dir, f'{mid}.txt'), letter)

        if fee > 0:
            open_items.append({
                'member_id': mid, 'year': year, 'kind': 'reminder_fee',
                'date': today, 'amount_original': fee, 'amount_open': fee,
                'event_id': ''
            })
            member_owed[mid] = round2(member_owed.get(mid, 0) + fee)

    write_csv(os.path.join(output_dir, "reminders.csv"), reminders_list,
              ["member_id", "year", "level", "open_amount", "fee"])

    # Re-sort open_items after reminder_fee items were added
    kind_order2 = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    open_items.sort(key=lambda x: (x["member_id"], x["year"], kind_order2.get(x["kind"], 99), x["date"], x["event_id"]))

    # F-22: credits.csv
    credits_out = [{'member_id': mid, 'amount': fmt(amt)}
                   for mid, amt in sorted(credits.items(), key=lambda x: safe_sort_key(x[0]))
                   if mid and amt > 0]
    write_csv(os.path.join(output_dir, 'credits.csv'), credits_out,
              ['member_id', 'amount'])

    # F-23: owed.csv
    member_owed = defaultdict(float)
    for item in open_items:
        if item['amount_open'] > 0:
            member_owed[item['member_id']] = round2(member_owed[item['member_id']] + item['amount_open'])
    owed_out = [{'member_id': mid, 'amount': fmt(amt)}
                for mid, amt in sorted(member_owed.items(), key=lambda x: member_sort_key(x[0]))
                if amt > 0]
    write_csv(os.path.join(output_dir, 'owed.csv'), owed_out,
              ['member_id', 'amount'])

    # F-24: open_items.csv
    open_items_out = []
    for item in open_items:
        if item['amount_open'] > 0:
            open_items_out.append({
                'member_id': item['member_id'], 'year': str(item['year']),
                'kind': item['kind'], 'date': item['date'].isoformat() if hasattr(item['date'], 'isoformat') else str(item['date']),
                'amount_original': fmt(item['amount_original']),
                'amount_open': fmt(item['amount_open'])
            })
    write_csv(os.path.join(output_dir, 'open_items.csv'), open_items_out,
              ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])

if __name__ == '__main__':
    main()

