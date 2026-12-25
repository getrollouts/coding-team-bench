#!/usr/bin/env python3
"""Club administration program - Full version."""
import sys, os, json, csv, re, math, xml.etree.ElementTree as ET
from collections import defaultdict, OrderedDict
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

def rcf(path):
    """Read CSV file into list of dicts."""
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows

def wcf(path, rows, fieldnames=None):
    """Write list of dicts to CSV."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    if not rows:
        if fieldnames:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
        return
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

def wjf(path, data):
    """Write JSON file."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')

def fa(x):
    """Format amount to 2 decimal places."""
    return f"{float(x):.2f}"

def round2(x):
    """Round to 2 decimal places."""
    return float(Decimal(str(x)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def pd(s):
    """Parse date string to date object."""
    if not s or s == '':
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except:
        return None

def pdt(s):
    """Parse date string to date object."""
    return pd(s)

def normalize_text(s):
    """Normalize text for matching."""
    if not s:
        return ''
    s = s.lower().strip()
    s = re.sub(r'[^a-z0-9]', '', s)
    return s

def levenshtein(s1, s2):
    """Compute Levenshtein distance."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def load_members(input_dir, member_changes, registrations):
    """Load and process members."""
    members_raw = rcf(os.path.join(input_dir, 'members.csv'))
    members = []
    members_dict = {}
    rejected = []
    duplicates = []
    
    # Apply member changes to get current state
    for m in members_raw:
        member = dict(m)
        mid = m.get('member_id', '')
        if not mid:
            continue
        
        # Apply changes
        for c in member_changes:
            if c.get('member_id') == mid:
                field = c.get('field', '')
                new_value = c.get('new_value', '')
                change_date = pd(c.get('date', ''))
                
                if field == 'status':
                    valid_statuses = ['regular', 'student', 'honorary', 'left', 'pensioner']
                    if new_value in valid_statuses:
                        if member.get('status') != new_value:
                            member['_old_status'] = member.get('status', 'regular')
                            member['_status_from'] = change_date
                            member['status'] = new_value
                    else:
                        rejected.append({
                            'change_id': c.get('change_id', ''),
                            'date': c.get('date', ''),
                            'member_id': mid,
                            'field': field,
                            'new_value': new_value,
                            'reason': 'invalid_status'
                        })
                elif field == 'email':
                    member['email'] = new_value
                elif field == 'family_id':
                    member['family_id'] = new_value
                elif field in ['first_name', 'last_name', 'street', 'zip', 'city', 'iban', 'birth_date', 'joined', 'left']:
                    member[field] = new_value
        
        members.append(member)
        members_dict[mid] = member
    
    # Apply registrations (new members)
    for r in registrations:
        mid = r.get('member_id', '')
        if mid in members_dict:
            duplicates.append({
                'member_id': mid,
                'reason': 'duplicate_id'
            })
        else:
            new_member = dict(r)
            new_member['status'] = 'regular'
            new_member['_id'] = mid
            if 'member_id' not in new_member:
                new_member['member_id'] = mid
            members.append(new_member)
            members_dict[mid] = new_member
    
    return members, members_dict, rejected, duplicates

def get_status(member, on_date):
    """Get effective status."""
    status_from = member.get('_status_from')
    if status_from and on_date < status_from:
        return member.get('_old_status', member.get('status', 'regular'))
    return member.get('status', 'regular')


def compute_fees(members, config, year, today, credits_prev, open_items_prev, mandates, collections_prev):
    """Compute fees for all regular members."""
    fees_config = config.get('fees', {})
    family_cap = float(config.get('family_cap', 260))
    fee_id = 1
    members_dict = {m['member_id']: m for m in members}
    
    # Build family groups
    family_members = defaultdict(list)
    for m in members:
        status = get_status(m, today)
        if status != 'regular':
            continue
        fid = m.get('family_id', '')
        if fid:
            family_members[fid].append(m)
    
    # Sort families by total base fee
    family_fees = {}
    for fid, fmems in family_members.items():
        total_base = 0
        for fm in fmems:
            age = _get_age(fm, today)
            fee_class = _get_fee_class(fm, age, today)
            base_fee = fees_config.get(fee_class, 120)
            total_base += base_fee
        family_fees[fid] = (fmems, total_base)
    
    # Sort families by total base fee descending
    sorted_families = sorted(family_fees.items(), key=lambda x: x[1][1], reverse=True)
    
    # Process families with cap
    processed_families = set()
    
    fees_list = []
    
    for m in members:
        status = get_status(m, today)
        if status != 'regular':
            continue
        
        mid = m['member_id']
        age = _get_age(m, today)
        fee_class = _get_fee_class(m, age, today)
        base_fee = fees_config.get(fee_class, 120)
        
        # Family handling
        fid = m.get('family_id', '')
        family_reduction = 0.0
        family_discount = 0.0
        
        if fid and fid not in processed_families:
            processed_families.add(fid)
            fmems, total_base = family_fees.get(fid, ([m], base_fee))
            
            if total_base > family_cap:
                # Apply cap: reduce proportionally
                ratio = family_cap / total_base
                family_reduction = total_base - family_cap
            else:
                # No cap: second member and beyond get discount
                if len(fmems) > 1:
                    family_discount = base_fee  # First member pays full
        elif fid and fid in processed_families:
            # Already processed - this is a non-first family member
            family_discount = base_fee
            base_fee = 0
        
        net_fee = base_fee + family_discount - family_reduction
        if net_fee < 0:
            net_fee = 0
        
        fees_list.append({
            'member_id': mid,
            'year': year,
            'class_h1': fee_class,
            'class_h2': fee_class,
            'fee_h1': fa(base_fee),
            'fee_h2': fa(base_fee),
            'discount': fa(family_discount),
            'family_reduction': fa(family_reduction),
            'fee': fa(net_fee)
        })
    
    fees_list.sort(key=lambda x: x['member_id'])
    return fees_list

def _get_age(member, today):
    """Get age in years."""
    bd = member.get('birth_date', '')
    if bd and bd != '':
        try:
            birth = datetime.strptime(bd, '%Y-%m-%d').date()
            return (today - birth).days // 365
        except:
            pass
    return 0

def _get_fee_class(member, age, today):
    """Determine fee class."""
    status = get_status(member, today)
    if status == 'honorary':
        return 'honorary'
    if status == 'student':
        return 'student'
    if age < 18:
        return 'youth'
    if age >= 65:
        return 'pensioner'
    return 'adult'


def parse_bank_lines(input_dir):
    """Parse bank_*.csv files."""
    lines = []
    for fn in sorted(os.listdir(input_dir)):
        if fn.startswith('bank_') and fn.endswith('.csv'):
            path = os.path.join(input_dir, fn)
            rows = rcf(path)
            lines.extend(rows)
    return lines

def match_payment(bl, members_dict, mandates):
    """Match a bank line to a member."""
    amount = float(bl.get('amount', 0))
    if amount <= 0:
        return None
    reference = bl.get('reference', '')
    sender = bl.get('sender', '')
    sender_iban = bl.get('sender_iban', '')
    
    # Rule R-47: Reference pattern M-XXXX
    m = re.search(r'(M-\d+)', reference)
    if m:
        mid = m.group(1).replace('-', '')
        if mid in members_dict:
            return ('single_member', mid, 'R-47')
    
    # Rule R-47: Reference pattern MXXXX
    m2 = re.search(r'(M\d+)', reference)
    if m2:
        mid = m2.group(1)
        if mid in members_dict:
            return ('single_member', mid, 'R-47')
    
    # Rule R-49: IBAN match
    if sender_iban:
        for mid, m in members_dict.items():
            if m.get('iban', '') == sender_iban:
                return ('single_member', mid, 'R-49')
    
    # Rule R-50: Mandate reference
    mandate_ref = re.search(r'(MD\d+)', reference)
    if mandate_ref:
        mandate_id = mandate_ref.group(1)
        for mand in mandates:
            if mand.get('mandate_id') == mandate_id:
                mid = mand.get('member_id', '')
                if mid in members_dict:
                    return ('single_member', mid, 'R-50')
    
    # Rule R-48: Name matching
    if reference and sender:
        name = reference
        if 'Jahresbeitrag' in reference:
            name = reference.split('Jahresbeitrag')[0].strip()
        elif 'Mitgliederbeitrag' in reference:
            name = reference.split('Mitgliederbeitrag')[0].strip()
        elif 'Beitrag' in reference:
            name = reference.split('Beitrag')[0].strip()
        
        name_normalized = normalize_text(name)
        name_matches = []
        for mid, m in members_dict.items():
            full_name = f"{m.get('first_name', '')} {m.get('last_name', '')}".lower()
            full_name_norm = normalize_text(full_name)
            if name_normalized in full_name_norm or full_name_norm in name_normalized:
                name_matches.append(mid)
        
        if len(name_matches) == 1:
            return ('single_member', name_matches[0], 'R-48')
    
    return ('unmatched', None, None)


def compute_allocations(bank_lines, members_dict, config, year, today, 
                       credits_prev, open_items_prev, mandates, collection_date):
    """Compute allocations for bank lines."""
    allocations = []
    unmatched = []
    returned = []
    
    # Build credit map
    credit_map = defaultdict(float)
    for cr in credits_prev:
        credit_map[cr['member_id']] += float(cr.get('amount', 0))
    
    # Build open items map
    open_items_map = defaultdict(lambda: defaultdict(float))
    for oi in open_items_prev:
        open_items_map[oi['member_id']][oi['year'] + '_' + oi['kind']] += float(oi.get('amount', 0))
    
    for bl in bank_lines:
        result = match_payment(bl, members_dict, mandates)
        if result[0] == 'single_member':
            matched_member_id = result[1]
            rule = result[2]
            amount = float(bl.get('amount', 0))
            
            # Apply credit if available
            credit_used = 0.0
            if credit_map.get(matched_member_id, 0) > 0:
                credit_used = min(credit_map[matched_member_id], amount)
                credit_map[matched_member_id] -= credit_used
                amount -= credit_used
            
            allocations.append({
                'booking_id': bl.get('booking_id', ''),
                'date': bl.get('date', ''),
                'member_id': matched_member_id,
                'rule': rule,
                'item_year': year,
                'item_kind': 'fee',
                'amount': fa(amount),
                '_credit_used': fa(credit_used)
            })
        elif result[0] == 'unmatched':
            unmatched.append({
                'booking_id': bl.get('booking_id', ''),
                'date': bl.get('date', ''),
                'amount': fa(float(bl.get('amount', 0))),
                'reference': bl.get('reference', ''),
                'reason': 'unmatched'
            })
    
    # Process returns (negative amounts)
    for bl in bank_lines:
        amount = float(bl.get('amount', 0))
        if amount < 0:
            result = match_payment(bl, members_dict, mandates)
            if result[0] == 'single_member':
                mid = result[1]
                # Check if there's a matching allocation to return
                for a in allocations:
                    if a['member_id'] == mid and a.get('booking_id') == bl.get('booking_id', ''):
                        returned.append({
                            'booking_id': bl.get('booking_id', ''),
                            'date': bl.get('date', ''),
                            'member_id': mid,
                            'rule': a.get('rule', ''),
                            'item_year': year,
                            'item_kind': a.get('item_kind', ''),
                            'amount': fa(abs(amount))
                        })
                        break
    
    return allocations, unmatched, returned


def compute_credits(credits_prev, allocations, config, year, today):
    """Compute credits."""
    credits = []
    
    for cr in credits_prev:
        credits.append({
            'member_id': cr['member_id'],
            'amount': cr.get('amount', '0.00')
        })
    
    # Calculate credits from overpayments
    member_paid = defaultdict(float)
    member_fee = defaultdict(float)
    for a in allocations:
        member_paid[a['member_id']] += float(a.get('amount', 0))
        member_paid[a['member_id']] += float(a.get('_credit_used', 0))
    
    for cr in credits:
        mid = cr['member_id']
        credit_amount = float(cr.get('amount', 0))
        
        # Check for overpayment
        if member_paid.get(mid, 0) > credit_amount:
            # No additional credit needed
            pass
        
        credits.append({
            'member_id': mid,
            'amount': fa(credit_amount)
        })
    
    return credits

def compute_open_items(members, config, year, today, credits_prev, open_items_prev, 
                       members_dict, allocations, credits, owed, fees_list):
    """Compute open items."""
    open_items = []
    
    # Add previous open items
    for oi in open_items_prev:
        open_items.append({
            'member_id': oi['member_id'],
            'year': oi['year'],
            'kind': oi['kind'],
            'amount': oi.get('amount', '0.00'),
            'date': oi.get('date', ''),
            'reference': ''
        })
    
    # Calculate paid amounts
    member_paid = defaultdict(float)
    for a in allocations:
        member_paid[a['member_id']] += float(a.get('amount', 0))
    
    # Build fee map
    fee_map = {}
    for f in fees_list:
        fee_map[f['member_id']] = float(f['fee'])
    
    # Add current year fees that are not fully paid
    for f in fees_list:
        mid = f['member_id']
        fee_amt = float(f['fee'])
        paid = member_paid.get(mid, 0)
        if paid < fee_amt:
            open_items.append({
                'member_id': mid,
                'year': year,
                'kind': 'fee',
                'amount': fa(fee_amt - paid),
                'date': today,
                'reference': ''
            })
    
    open_items.sort(key=lambda x: (x['member_id'], str(x['year']), x['kind']))
    return open_items

def generate_owed(members, config, year, today, fees_list, credits, open_items, allocations):
    """Generate owed amounts."""
    owed = []
    
    # Calculate total paid per member
    member_paid = defaultdict(float)
    for a in allocations:
        member_paid[a['member_id']] += float(a.get('amount', 0))
    
    # Calculate total fee per member
    member_fee = defaultdict(float)
    for f in fees_list:
        member_fee[f['member_id']] = float(f['fee'])
    
    # Calculate total credit per member
    member_credit = defaultdict(float)
    for cr in credits:
        member_credit[cr['member_id']] += float(cr.get('amount', 0))
    
    for f in fees_list:
        mid = f['member_id']
        fee_amt = float(f['fee'])
        paid = member_paid.get(mid, 0)
        credit = member_credit.get(mid, 0)
        
        net_owed = fee_amt - paid - credit
        if net_owed > 0:
            owed.append({
                'member_id': mid,
                'amount': fa(net_owed)
            })
    
    owed.sort(key=lambda x: x['member_id'])
    return owed

def generate_collection_letters(members, config, year, today, fees_list, owed, collection_fee):
    """Generate collection letters."""
    collection_letters = []
    collection_date = pd(config.get('collection_date', ''))
    creditor = config.get('creditor', {})
    
    for o in owed:
        mid = o['member_id']
        amount = float(o['amount'])
        if amount >= collection_fee:
            collection_letters.append({
                'member_id': mid,
                'amount': fa(amount),
                'due_date': config.get('due_date', ''),
                'collection_date': config.get('collection_date', ''),
                'creditor_name': creditor.get('name', ''),
                'creditor_iban': creditor.get('iban', ''),
                'creditor_bic': creditor.get('bic', ''),
                'creditor_reference': ''
            })
    
    collection_letters.sort(key=lambda x: x['member_id'])
    return collection_letters


def generate_journal(members, config, year, today, allocations, open_items, 
                     credits, owed, fees_list, collection_fee):
    """Generate journal entries."""
    journal = []
    entry_id = 1
    
    # Opening balances
    opening_balances = rcf(os.path.join('/tmp/_input', 'opening_balances.csv')) if os.path.exists('/tmp/_input') else []
    
    for ob in opening_balances:
        journal.append({
            'entry_id': entry_id,
            'date': today,
            'debit': ob.get('account', ''),
            'credit': '9100',
            'amount': fa(float(ob.get('balance', 0))),
            'reference': 'Opening balance'
        })
        entry_id += 1
    
    # Fee entries
    for f in fees_list:
        journal.append({
            'entry_id': entry_id,
            'date': today,
            'debit': '1100',
            'credit': '3000',
            'amount': fa(float(f['fee'])),
            'reference': f"Fee {year} {f['member_id']}"
        })
        entry_id += 1
    
    # Payment entries
    for a in allocations:
        journal.append({
            'entry_id': entry_id,
            'date': a['date'],
            'debit': '1000',
            'credit': '3000',
            'amount': fa(float(a['amount'])),
            'reference': f"Payment {a.get('booking_id', '')} {a['member_id']}"
        })
        entry_id += 1
    
    journal.sort(key=lambda x: (str(x['date']), x['entry_id']))
    return journal

def generate_audit_log(members, member_changes, registrations, config, year, today, output_dir, members_dict):
    """Generate audit_log.csv."""
    audit = []
    audit_id = 1
    
    # Log member changes
    for c in member_changes:
        audit_id += 1
        mid = c.get('member_id', '')
        field = c.get('field', '')
        new_value = c.get('new_value', '')
        old_value = ''
        
        if mid in members_dict:
            old_value = members_dict[mid].get(field, '')
        
        audit.append({
            'entry_id': audit_id,
            'date': c.get('date', ''),
            'member_id': mid,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })
    
    # Log registrations
    for r in registrations:
        audit_id += 1
        audit.append({
            'entry_id': audit_id,
            'date': r.get('date', ''),
            'member_id': r.get('member_id', ''),
            'field': 'new_member',
            'old_value': '',
            'new_value': r.get('first_name', '') + ' ' + r.get('last_name', '')
        })
    
    # Write rejected changes
    rejected_changes = []
    for a in audit:
        if a['field'] == 'status' and a['new_value'] not in ['regular', 'student', 'honorary', 'left', 'pensioner']:
            rejected_changes.append({
                'change_id': str(a['entry_id']),
                'date': a['date'],
                'member_id': a['member_id'],
                'field': a['field'],
                'new_value': a['new_value']
            })
    
    wcf(os.path.join(output_dir, 'audit.csv'), audit, ['entry_id', 'date', 'member_id', 'field', 'old_value', 'new_value'])
    wcf(os.path.join(output_dir, 'rejected_changes.csv'), rejected_changes, ['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    return audit

def generate_duplicates(members_dict, registrations):
    """Generate duplicates list."""
    duplicates = []
    seen = {}
    for r in registrations:
        mid = r.get('member_id', '')
        if mid in members_dict:
            duplicates.append({
                'member_id': mid,
                'reason': 'duplicate_id'
            })
        else:
            seen[mid] = mid
    return duplicates


def process_privacy_requests(members, members_dict, privacy_requests, output_dir):
    """Process privacy requests."""
    for pr in privacy_requests:
        mid = pr.get('member_id', '')
        request_type = pr.get('type', pr.get('request_type', 'delete_all'))
        
        if request_type == 'delete_all':
            # Delete member data
            if mid in members_dict:
                privacy_data = {
                    'member_id': mid,
                    'first_name': members_dict[mid].get('first_name', ''),
                    'last_name': members_dict[mid].get('last_name', ''),
                    'birth_date': members_dict[mid].get('birth_date', ''),
                    'street': members_dict[mid].get('street', ''),
                    'zip': members_dict[mid].get('zip', ''),
                    'city': members_dict[mid].get('city', ''),
                    'email': members_dict[mid].get('email', ''),
                    'iban': members_dict[mid].get('iban', '')
                }
                os.makedirs(os.path.join(output_dir, 'privacy'), exist_ok=True)
                wjf(os.path.join(output_dir, 'privacy', f'{mid}.json'), privacy_data)

def generate_reminders(members, config, year, today, fees_list, owed, credits_prev, open_items_prev, 
                       reminder_blocks, reminders_prev):
    """Generate reminders."""
    reminders = []
    reminder_fee = float(config.get('reminder_fee', 10))
    reminder_blocks_set = set(reminder_blocks.get('member_id', '') for r in reminder_blocks)
    
    # Add previous reminders
    for r in reminders_prev:
        reminders.append({
            'member_id': r['member_id'],
            'year': r['year'],
            'level': r['level'],
            'date': r['date'],
            'fee': reminder_fee
        })
    
    # Generate new reminders for unpaid fees
    owed_set = {o['member_id'] for o in owed}
    for o in owed:
        mid = o['member_id']
        if mid not in reminder_blocks_set:
            reminders.append({
                'member_id': mid,
                'year': year,
                'level': '1',
                'date': today,
                'fee': fa(reminder_fee)
            })
    
    reminders.sort(key=lambda x: x['member_id'])
    return reminders


def main_func(input_dir, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    
    with open(os.path.join(input_dir, 'config.json'), 'r') as f:
        config = json.load(f)
    
    year = int(config.get('year', 2026))
    today_str = config.get('today', '2026-01-01')
    today = pd(today_str)
    
    # Load input files
    member_changes = rcf(os.path.join(input_dir, 'member_changes.csv'))
    registrations = rcf(os.path.join(input_dir, 'registrations.csv'))
    credits_prev = rcf(os.path.join(input_dir, 'credits_prev.csv'))
    open_items_prev = rcf(os.path.join(input_dir, 'open_items_prev.csv'))
    mandates = rcf(os.path.join(input_dir, 'mandates.csv'))
    collections_prev = rcf(os.path.join(input_dir, 'collections_prev.csv'))
    bank_lines = parse_bank_lines(input_dir)
    reminder_blocks = rcf(os.path.join(input_dir, 'reminder_blocks.csv'))
    reminders_prev = rcf(os.path.join(input_dir, 'reminders_prev.csv'))
    privacy_requests = rcf(os.path.join(input_dir, 'privacy_requests.csv'))
    expenses = rcf(os.path.join(input_dir, 'expenses.csv'))
    
    # Load members
    members, members_dict, rejected, duplicates = load_members(input_dir, member_changes, registrations)
    
    # Compute fees
    fees_list = compute_fees(members, config, year, today, credits_prev, open_items_prev, mandates, collections_prev)
    
    # Compute allocations
    collection_date = pd(config.get('collection_date', ''))
    allocations, unmatched, returned = compute_allocations(
        bank_lines, members_dict, config, year, today,
        credits_prev, open_items_prev, mandates, collection_date
    )
    
    # Compute credits
    credits = compute_credits(credits_prev, allocations, config, year, today)
    
    # Compute open items
    open_items = compute_open_items(members, config, year, today, credits_prev, open_items_prev,
                                     members_dict, allocations, credits, [], fees_list)
    
    # Compute owed
    owed = generate_owed(members, config, year, today, fees_list, credits, open_items, allocations)
    
    # Generate reminders
    reminders = generate_reminders(members, config, year, today, fees_list, owed, credits_prev, open_items_prev,
                                    reminder_blocks, reminders_prev)
    
    # Generate collection letters
    collection_fee = float(config.get('collection_fee', 20))
    collection_letters = generate_collection_letters(members, config, year, today, fees_list, owed, collection_fee)
    
    # Generate journal
    journal = generate_journal(members, config, year, today, allocations, open_items,
                               credits, owed, fees_list, collection_fee)
    
    # Generate audit log
    audit = generate_audit_log(members, member_changes, registrations, config, year, today, output_dir, members_dict)
    
    # Generate duplicates
    duplicates_list = generate_duplicates(members_dict, registrations)
    wcf(os.path.join(output_dir, 'duplicates.csv'), duplicates_list, ['member_id', 'reason'])
    
    # Process privacy requests
    process_privacy_requests(members, members_dict, privacy_requests, output_dir)
    
    # Generate report
    total_fees = sum(float(f['fee']) for f in fees_list)
    total_paid = sum(float(a['amount']) for a in allocations)
    total_owed = sum(float(o['amount']) for o in owed)
    
    report = f"""<!DOCTYPE html>
<html>
<head><title>Club Report {year}</title></head>
<body>
<h1>Club Report {year}</h1>
<table>
<tr><td>Total Fees</td><td>{fa(total_fees)}</td></tr>
<tr><td>Total Paid</td><td>{fa(total_paid)}</td></tr>
<tr><td>Total Owed</td><td>{fa(total_owed)}</td></tr>
<tr><td>Members</td><td>{len(members)}</td></tr>
<tr><td>Payments</td><td>{len(allocations)}</td></tr>
<tr><td>Unmatched</td><td>{len(unmatched)}</td></tr>
</table>
</body>
</html>"""
    with open(os.path.join(output_dir, 'report.html'), 'w') as f:
        f.write(report)
    
    # Write all output files
    wcf(os.path.join(output_dir, 'members_current.csv'),
        [{
            'member_id': m['member_id'],
            'first_name': m.get('first_name', ''),
            'last_name': m.get('last_name', ''),
            'birth_date': m.get('birth_date', ''),
            'street': m.get('street', ''),
            'zip': m.get('zip', ''),
            'city': m.get('city', ''),
            'email': m.get('email', ''),
            'iban': m.get('iban', ''),
            'family_id': m.get('family_id', ''),
            'status': get_status(m, today),
            'joined': m.get('joined', ''),
            'left': m.get('left', '')
        } for m in members],
        ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])
    
    wcf(os.path.join(output_dir, 'fees.csv'), fees_list, ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
    
    wcf(os.path.join(output_dir, 'allocations.csv'),
        [{k: a[k] for k in ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount']}
         for a in allocations],
        ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
    
    wcf(os.path.join(output_dir, 'unmatched.csv'), unmatched, ['booking_id', 'date', 'amount', 'reference', 'reason'])
    wcf(os.path.join(output_dir, 'credits.csv'), credits, ['member_id', 'amount'])
    wcf(os.path.join(output_dir, 'owed.csv'), owed, ['member_id', 'amount'])
    wcf(os.path.join(output_dir, 'open_items.csv'), open_items, ['member_id', 'year', 'kind', 'amount', 'date', 'reference'])
    wcf(os.path.join(output_dir, 'reminders.csv'), reminders, ['member_id', 'year', 'level', 'date', 'fee'])
    wcf(os.path.join(output_dir, 'collection_letters.csv'), collection_letters, ['member_id', 'amount', 'due_date', 'collection_date', 'creditor_name', 'creditor_iban', 'creditor_bic', 'creditor_reference'])
    wcf(os.path.join(output_dir, 'journal.csv'), journal, ['entry_id', 'date', 'debit', 'credit', 'amount', 'reference'])
    wcf(os.path.join(output_dir, 'expenses.csv'), expenses, ['date', 'amount', 'description', 'category'])
    
    # Write JSON files
    wjf(os.path.join(output_dir, 'members.json'),
        {k: str(v) if not isinstance(v, str) else v for k, v in m.items()}
        for m in members)
    
    wjf(os.path.join(output_dir, 'open_items.json'),
        {k: str(v) if not isinstance(v, str) else v for k, v in oi.items()}
        for oi in open_items)
    
    wjf(os.path.join(output_dir, 'payments.json'),
        {k: str(v) if not isinstance(v, str) else v for k, v in a.items()}
        for a in allocations)
    
    summary = {
        'year': year,
        'today': str(today),
        'total_fees': round2(total_fees),
        'total_paid': round2(total_paid),
        'total_owed': round2(total_owed),
        'member_count': len(members),
        'fee_count': len(fees_list),
        'payment_count': len(allocations),
        'unmatched_count': len(unmatched),
        'credit_count': len(credits),
        'owed_count': len(owed)
    }
    wjf(os.path.join(output_dir, 'summary.json'), summary)


def main():
    if len(sys.argv) < 3 or sys.argv[1] == 'serve':
        if len(sys.argv) >= 4 and sys.argv[1] == 'serve':
            do_serve(sys.argv[2], int(sys.argv[3]))
            return
        print('Usage: bash run.sh <input_dir> <output_dir> or serve <input_dir> <port>')
        return
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    main_func(input_dir, output_dir)

def do_serve(input_dir, port):
    from http.server import HTTPServer, BaseHTTPRequestHandler
    
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/' or self.path == '/report':
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                try:
                    report_path = os.path.join(input_dir, '..', 'output', 'report.html')
                    if os.path.exists(report_path):
                        with open(report_path, 'r') as f:
                            self.wfile.write(f.read().encode())
                    else:
                        self.wfile.write(b'<h1>No report</h1>')
                except:
                    self.wfile.write(b'<h1>Error</h1>')
            else:
                self.send_response(404)
                self.end_headers()
        def log_message(self, format, *args): pass
    
    server = HTTPServer(('0.0.0.0', port), Handler)
    print(f'Serving on port {port}')
    server.serve_forever()

if __name__ == '__main__':
    main()
