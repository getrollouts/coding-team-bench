#!/usr/bin/env python3
"""Club Administration System - Complete rewrite"""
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
    return "{:.2f}".format(round2(v))

def normalize_text(text):
    """R-11: Normalize text for comparisons."""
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
    """Extract member IDs from reference text (R-40)."""
    if not text:
        return []
    matches = []
    for m in re.finditer(r'(?<![a-zA-Z0-9])M([\s\-]?)([0-9]+)(?![a-zA-Z0-9])', text):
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

def get_fee_class_on_day(member, day, status_changes):
    """R-20, R-24: Determine fee class for a member on a given day."""
    # Find the effective status on the given day
    st = member.get('_initial_status', '')
    if status_changes:
        for sc in status_changes:
            if sc['member_id'] == member['member_id'] and sc['field'] == 'status':
                sc_date = parse_date(sc['date'])
                if sc_date is not None and sc_date <= day:
                    st = sc['new_value']
    
    bd = parse_date(member.get('birth_date', ''))
    
    # Check honorary first
    if st == 'honorary':
        return 'honorary'
    
    # Check passive (R-24)
    if st == 'passive':
        return 'passive'
    
    # Calculate age
    age = 999
    if bd:
        by = date(day.year, bd.month, bd.day)
        age = day.year - bd.year if day >= by else day.year - bd.year - 1
    
    # Youth: younger than 18 on that day
    if age < 18:
        return 'youth'
    
    # Student if status is student
    if st == 'student':
        return 'student'
    
    # Pensioner if status is pensioner or age >= 65
    if st == 'pensioner' or age >= 65:
        return 'pensioner'
    
    return 'adult'

def is_member_active_on_day(member, day):
    """Check if member is active (a member) on the given day."""
    jo = parse_date(member.get('joined', ''))
    le = parse_date(member.get('left', ''))
    if jo is None:
        return False
    if jo > day:
        return False
    if le is not None and le < day:
        return False
    return True

def first_active_day(jo, le, half_start, half_end):
    """Return the first day the member is active in the half, or None."""
    if jo > half_end:
        return None
    if le is not None and le < half_start:
        return None
    f = max(jo, half_start)
    return f if f <= half_end else None


class ClubAdmin:
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.config = load_config(input_dir)
        self.year = self.config['year']
        self.today = parse_date(self.config['today'])
        
        # Load all inputs
        self.members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
        self.member_changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
        self.open_items_prev = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
        self.credits_prev = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
        self.discounts_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
        self.expenses_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
        self.opening_balances_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
        self.reminders_prev_raw = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
        self.reminder_blocks_raw = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
        self.mandates_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
        self.collections_prev_raw = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
        self.events_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
        self.registrations_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
        self.privacy_requests_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))
        self.bank_files_raw = self._load_bank_files()
        self.camt_files_raw = self._load_camt_files()
        
        # Data structures that will be populated
        self.members = {}  # mid -> member dict
        self.status_changes = []  # list of status change dicts
        self.audit_lines = []
        self.rejected_changes = []
        self.fees = []
        self.open_items = []
        self.allocations = []
        self.unmatched = []
        self.credits_used = {}  # mid -> total credit used
        self.credits_remaining = {}  # mid -> remaining credit after all processing
        self.reminders = []
        self.reminder_fee_items = []
        self.collections = []
        self.dd_txs = []
        self.event_participants = []
        self.events_summary = []
        self.event_items = []
        self.journal = []
        self.trial_balance = []
        self.closing = {}
        self.report = {}
        self.privacy_log = []
        self.privacy_files = []
        self.duplicates = []
        self.deleted_members = set()
        self.returned_booking_ids = set()
        self.acct_totals = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
        self.entries_counter = [0]  # mutable counter
    
    def _load_bank_files(self):
        bank_files = []
        for f in sorted(os.listdir(self.input_dir)):
            if f.startswith('bank_') and f.endswith('.csv'):
                bank_files.append(os.path.join(self.input_dir, f))
        return bank_files
    
    def _load_camt_files(self):
        camt_files = []
        for f in sorted(os.listdir(self.input_dir)):
            if f.startswith('camt_') and f.endswith('.xml'):
                camt_files.append(os.path.join(self.input_dir, f))
        return camt_files
    
    def run(self):
        """Execute the full processing pipeline."""
        self._apply_member_changes()
        self._compute_fees()
        self._create_open_items()
        self._apply_previous_credits()
        self._process_bank_lines()
        # Second R-47: Use credits again after bank lines (date today)
        print(f"DEBUG: Before second R-47, credits_remaining={self.credits_remaining}")
        self._apply_credits_again()
        
        self._process_reminders()
        self._process_direct_debit()
        self._process_events()
        self._generate_letters()
        self._bookkeeping()
        self._generate_report()
        self._process_privacy()
        self._write_outputs()
    
    def _apply_member_changes(self):
        """R-10: Apply member changes."""
        members = {m['member_id']: dict(m) for m in self.members_raw}
        
        # Store initial status for each member
        for mid, m in members.items():
            m['_initial_status'] = m.get('status', '')
        
        # Sort changes by date, then change_id
        sc = sorted(self.member_changes_raw, 
                    key=lambda c: (c.get('date', ''), self._sort_key(c.get('change_id', ''))))
        
        valid_fields = ['first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                       'email', 'iban', 'family_id', 'status', 'joined', 'left']
        
        for ch in sc:
            cid = ch.get('change_id', '')
            cd = parse_date(ch.get('date', ''))
            mid = ch.get('member_id', '')
            fld = ch.get('field', '')
            nv = ch.get('new_value', '').strip() if ch.get('new_value') else ''
            
            # Future date changes are rejected
            if cd is not None and cd > self.today:
                self.rejected_changes.append({
                    'change_id': cid, 'member_id': mid, 'field': fld,
                    'reason': 'future_date'
                })
                continue
            
            if mid not in members:
                self.rejected_changes.append({
                    'change_id': cid, 'member_id': mid, 'field': fld,
                    'reason': 'unknown_member'
                })
                continue
            
            if fld not in valid_fields or fld == 'member_id':
                self.rejected_changes.append({
                    'change_id': cid, 'member_id': mid, 'field': fld,
                    'reason': 'unknown_field'
                })
                continue
            
            ov = members[mid].get(fld, '')
            
            # Track status changes
            if fld == 'status':
                self.status_changes.append({
                    'member_id': mid,
                    'field': 'status',
                    'date': ch.get('date', ''),
                    'new_value': nv
                })
            
            members[mid][fld] = nv
            self.audit_lines.append({
                'date': ch.get('date', ''),
                'change_id': cid,
                'member_id': mid,
                'field': fld,
                'old_value': ov,
                'new_value': nv
            })
        
        self.members = members
    
    def _sort_key(self, s):
        """Sort key: numeric ids as numbers, others as strings."""
        if s.isdigit():
            return (0, int(s))
        return (1, s)
    
    def _compute_fees(self):
        """R-20 to R-23: Compute fees."""
        fc = self.config['fees']
        fcap = self.config['family_cap']
        
        # Build discount map
        dm = {}
        for d in self.discounts_raw:
            dm[(d['member_id'], d['year'])] = int(d['percent'])
        
        # Build family groups
        fm = defaultdict(list)
        for mid, m in self.members.items():
            fid = m.get('family_id', '').strip()
            if fid:
                fm[fid].append(mid)
        
        fee_rows = []
        for mid in sorted(self.members.keys()):
            m = self.members[mid]
            jo = parse_date(m.get('joined', ''))
            le = parse_date(m.get('left', ''))
            
            if jo is None:
                continue
            
            h1s, h1e = date(self.year, 1, 1), date(self.year, 6, 30)
            h2s, h2e = date(self.year, 7, 1), date(self.year, 12, 31)
            
            fh1 = first_active_day(jo, le, h1s, h1e)
            fh2 = first_active_day(jo, le, h2s, h2e)
            
            # Skip members with no active half
            if fh1 is None and fh2 is None:
                continue
            
            f1, f2 = 0.0, 0.0
            c1, c2 = '', ''
            
            if fh1 is not None:
                c1 = get_fee_class_on_day(m, fh1, self.status_changes)
                f1 = float(fc.get(c1, 120)) / 2.0
            
            if fh2 is not None:
                c2 = get_fee_class_on_day(m, fh2, self.status_changes)
                f2 = float(fc.get(c2, 120)) / 2.0
            
            af = f1 + f2
            dp = dm.get((mid, str(self.year)), 0)
            disc = round2(af * dp / 100.0) if dp > 0 else 0.0
            
            fee_rows.append({
                'member_id': mid,
                'year': self.year,
                'class_h1': c1,
                'class_h2': c2,
                'fee_h1': f1,
                'fee_h2': f2,
                'discount': disc,
                'family_reduction': 0.0,
                'fee': 0.0,
                'joined': jo,
                'left': le,
                'birth_date': parse_date(m.get('birth_date', '')),
                'status': m.get('status', ''),
                'family_id': m.get('family_id', '').strip()
            })
        
        # Apply family cap
        self._apply_fam_cap(fee_rows, fm, fcap)
        
        for r in fee_rows:
            r['fee'] = round2(r['fee_h1'] + r['fee_h2'] - r['discount'] - r['family_reduction'])
        
        self.fees = fee_rows
        
        # Find duplicates
        self._find_duplicates()
    
    def _apply_fam_cap(self, fee_rows, fm, fcap):
        """R-23: Family cap."""
        for fid, mids in fm.items():
            fr = [r for r in fee_rows if r['member_id'] in mids]
            if not fr:
                continue
            
            # Sum of fees after discount but before family reduction
            total = sum(r['fee_h1'] + r['fee_h2'] - r['discount'] for r in fr)
            if total <= fcap:
                continue
            
            # Sort by birth date (youngest first = latest birth date), then higher member_id first
            fr.sort(key=lambda r: (r['birth_date'] or date(9999, 1, 1), r['member_id']), reverse=True)
            
            rem = round2(total - fcap)
            for r in fr:
                if rem <= 0:
                    break
                # Honorary members count with 0, so skip
                if r.get('status') == 'honorary':
                    continue
                max_red = r['fee_h1'] + r['fee_h2'] - r['discount']
                red = min(max_red, rem)
                r['family_reduction'] = round2(r['family_reduction'] + red)
                rem = round2(rem - red)
    
    def _find_duplicates(self):
        """R-12: Find duplicates."""
        mids = sorted(self.members.keys())
        em = defaultdict(list)
        for mid, m in self.members.items():
            e = m.get('email', '').strip()
            if e:
                em[e.lower()].append(mid)
        
        email_dups = set()
        for e, ml in em.items():
            if len(ml) > 1:
                for i in range(len(ml)):
                    for j in range(i + 1, len(ml)):
                        email_dups.add((ml[i], ml[j]))
        
        name_birth_dups = set()
        for i in range(len(mids)):
            for j in range(i + 1, len(mids)):
                mi, mj = mids[i], mids[j]
                bd_i = parse_date(self.members[mi].get('birth_date', ''))
                bd_j = parse_date(self.members[mj].get('birth_date', ''))
                if bd_i and bd_j and bd_i == bd_j:
                    ni = normalize_text(self.members[mi].get('first_name', '') + ' ' + self.members[mi].get('last_name', ''))
                    nj = normalize_text(self.members[mj].get('first_name', '') + ' ' + self.members[mj].get('last_name', ''))
                    if ni and nj and levenshtein(ni, nj) <= 2:
                        name_birth_dups.add((mi, mj))
        
        dups = []
        seen = set()
        for a, b in email_dups:
            if a > b:
                a, b = b, a
            key = (a, b)
            if key not in seen:
                seen.add(key)
                dups.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
        for a, b in name_birth_dups:
            if a > b:
                a, b = b, a
            key = (a, b)
            if key not in seen:
                seen.add(key)
                dups.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})
        
        dups.sort(key=lambda d: (d['member_id_a'], d['member_id_b']))
        self.duplicates = dups
    
    def _create_open_items(self):
        """R-30: Create open items from previous years and current fees."""
        self.open_items = []
        
        # Add previous open items
        for oi in self.open_items_prev:
            amt = float(oi['amount'])
            if amt > 0:
                yr = int(oi['year'])
                self.open_items.append({
                    'member_id': oi['member_id'],
                    'year': yr,
                    'kind': oi['kind'],
                    'date': date(yr, 1, 1),
                    'amount': amt,
                    'amount_open': amt,
                    'event_id': ''
                })
        
        # Add current year fee items
        for f in self.fees:
            if f['fee'] > 0:
                jo = f['joined']
                date_to_use = max(date(self.year, 1, 1), jo) if jo else date(self.year, 1, 1)
                self.open_items.append({
                    'member_id': f['member_id'],
                    'year': self.year,
                    'kind': 'fee',
                    'date': date_to_use,
                    'amount': f['fee'],
                    'amount_open': f['fee'],
                    'event_id': ''
                })
            elif f['fee'] == 0.0 and f['class_h1'] == 'honorary':
                # Honorary members with 0 fee still get an item
                self.open_items.append({
                    'member_id': f['member_id'],
                    'year': self.year,
                    'kind': 'fee',
                    'date': date(self.year, 1, 1),
                    'amount': 0.0,
                    'amount_open': 0.0,
                    'event_id': ''
                })
            elif f['fee'] == 0.0 and f['class_h1'] == 'passive':
                # Passive members with fee
                self.open_items.append({
                    'member_id': f['member_id'],
                    'year': self.year,
                    'kind': 'fee',
                    'date': date(self.year, 1, 1),
                    'amount': f['fee'],
                    'amount_open': f['fee'],
                    'event_id': ''
                })
    
    def _apply_previous_credits(self):
        """R-47: Apply previous credits."""
        credit_map = {}
        for c in self.credits_prev:
            mid = c['member_id']
            credit_map[mid] = credit_map.get(mid, 0.0) + float(c['amount'])
        
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        self.credits_remaining = {}
        
        for mid, total_credit in sorted(credit_map.items()):
            if total_credit <= 0:
                continue
            
            # If member has no open items, credit stays
            if mid not in oi_by_member:
                self.credits_remaining[mid] = total_credit
                continue
            
            # Sort items by R-30 order
            items = sorted(oi_by_member[mid], 
                          key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
            
            remaining = total_credit
            for item in items:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            
            # Remaining credit stays
            if remaining > 0:
                self.credits_remaining[mid] = round2(self.credits_remaining.get(mid, 0) + remaining)
    
    def _apply_credits_again(self):
        """R-47 second time: Use credits again after bank lines (date today)."""
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        for mid, total_credit in sorted(self.credits_remaining.items()):
            if total_credit <= 0:
                continue
            if mid not in oi_by_member:
                continue
            
            # Sort items by R-30 order
            items = sorted(oi_by_member[mid], 
                          key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
            
            remaining = total_credit
            for item in items:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            
            old_remaining = self.credits_remaining[mid]
            self.credits_remaining[mid] = round2(total_credit - remaining)
            if mid == 'M6457':
                print(f"DEBUG _apply_credits_again: M6457 credit {total_credit} -> {self.credits_remaining[mid]}, remaining={remaining}, items={len(items)}")
                for item in items:
                    print(f"  item: {item['year']} {item['kind']} open={item['amount_open']}")
    
    
    def _process_bank_lines(self):
        """R-40 to R-45: Process bank lines and matching."""
        all_bl = []
        
        # Load CSV bank files
        csv_bl = {}
        for fp in self.bank_files_raw:
            rows = read_csv_file(fp)
            for r in rows:
                bid = r.get('booking_id', '')
                if bid and bid not in csv_bl:
                    csv_bl[bid] = {
                        'booking_id': bid,
                        'date': r.get('date', ''),
                        'amount': float(r.get('amount', 0)),
                        'sender': r.get('sender', ''),
                        'sender_iban': r.get('sender_iban', ''),
                        'reference': r.get('reference', '')
                    }
        
        # Load CAMT files
        camt_bl = {}
        for fp in self.camt_files_raw:
            tree = ET.parse(fp)
            root = tree.getroot()
            ns = ''
            for event, elem in root.iter():
                tag = elem.tag
                if '}' in tag:
                    ns = tag.split('}')[0] + '}'
                    break
            
            for ntry in root.iter(ns + 'Ntry'):
                bid = ''
                acctsref = ntry.find(ns + 'AcctSvcrRef')
                if acctsref is not None and acctsref.text:
                    bid = acctsref.text.strip()
                if not bid:
                    ntryref = ntry.find(ns + 'NtryRef')
                    if ntryref is not None and ntryref.text:
                        bid = ntryref.text.strip()
                
                bookgdt = ntry.find(ns + 'BookgDt')
                if bookgdt is not None:
                    dt_el = bookgdt.find(ns + 'Dt')
                    if dt_el is not None and dt_el.text:
                        bdate = parse_date(dt_el.text)
                    else:
                        bdate = self.today
                else:
                    bdate = self.today
                
                amt_el = ntry.find(ns + 'Amt')
                if amt_el is not None:
                    amt = float(amt_el.text)
                    cdt_dbt = ntry.find(ns + 'CdtDbtInd')
                    if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                        amt = -amt
                else:
                    amt = 0.0
                
                sender = ''
                sender_iban = ''
                reference = ''
                rvsl = False
                
                txdtls = ntry.find(ns + 'NtryDtls')
                if txdtls is not None:
                    txdtls = txdtls.find(ns + 'TxDtls')
                    if txdtls is not None:
                        rvsl_ind = txdtls.find(ns + 'RvslInd')
                        if rvsl_ind is not None and rvsl_ind.text and rvsl_ind.text.lower() == 'true':
                            rvsl = True
                        
                        # Sender
                        dbtr = txdtls.find(ns + 'RltdPties/Dbtr')
                        if dbtr is None:
                            dbtr = txdtls.find(ns + 'RltdPties/Dbtr/Pty')
                        if dbtr is not None:
                            nm = dbtr.find(ns + 'Nm')
                            if nm is not None and nm.text:
                                sender = nm.text.strip()
                        
                        dbtr_acct = txdtls.find(ns + 'RltdPties/DbtrAcct')
                        if dbtr_acct is not None:
                            ib = dbtr_acct.find(ns + 'Id/IBAN')
                            if ib is not None and ib.text:
                                sender_iban = ib.text.strip()
                        
                        rmtinf = txdtls.find(ns + 'RmtInf')
                        if rmtinf is not None:
                            ustrd = rmtinf.findall(ns + 'Ustrd')
                            reference = ' '.join(u.text.strip() for u in ustrd if u.text)
                
                if bid and bid not in camt_bl:
                    camt_bl[bid] = {
                        'booking_id': bid,
                        'date': bdate,
                        'amount': amt,
                        'sender': sender,
                        'sender_iban': sender_iban,
                        'reference': reference,
                        '_camt': True,
                        '_rvsl': rvsl
                    }
        
        # Merge: CAMT wins over CSV
        all_bl = list(csv_bl.values())
        for bid, bl in camt_bl.items():
            if bid in csv_bl:
                all_bl.append(bl)
            else:
                all_bl.append(bl)
        
        # Sort by date, then booking_id
        all_bl.sort(key=lambda x: (x['date'], x['booking_id']))
        
        # Build members index for matching
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        # Build norm-last-name -> family_id -> mids index
        members_by_norm_last = defaultdict(lambda: defaultdict(list))
        for mid, m in self.members.items():
            fid = m.get('family_id', '').strip()
            if fid:
                ln = normalize_text(m.get('last_name', ''))
                members_by_norm_last[ln][fid].append(mid)
        
        for bl in all_bl:
            if bl['amount'] < 0:
                # Return - process returns (R-48)
                self._process_return(bl)
                continue
            
            self._match_bank_line(bl, oi_by_member, members_by_norm_last)
    
    def _process_return(self, bl):
        """R-48: Process a return."""
        ref = bl.get('reference', '')
        orig_bid = self._extract_original_booking_id(ref)
        if orig_bid:
            self.returned_booking_ids.add(orig_bid)
            # Reverse allocations for the original booking
            for alloc in self.allocations:
                if alloc.get('booking_id') == orig_bid:
                    alloc['amount'] = -alloc['amount']
                    # Restore open item
                    for item in self.open_items:
                        if (item['member_id'] == alloc['member_id'] and
                            item['year'] == int(alloc.get('item_year', 0)) and
                            item['kind'] == alloc.get('item_kind', '')):
                            if item['amount_open'] <= alloc['amount'] + 0.001:
                                item['amount_open'] = round2(item['amount_open'] + abs(alloc['amount']))
                                break
    
    def _extract_original_booking_id(self, reference):
        if not reference:
            return None
        m = re.search(r'B([0-9]+)', reference)
        if m:
            return 'B' + m.group(1)
        return None
    
    def _match_bank_line(self, bl, oi_by_member, members_by_norm_last):
        """Match a bank line to open items following R-40 to R-45."""
        ref = bl.get('reference', '')
        sender = bl.get('sender', '')
        sender_iban = bl.get('sender_iban', '')
        
        remaining = bl['amount']
        
        # R-40: Member number in reference
        member_ids_in_ref = extract_member_ids_from_text(ref)
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            if mid in oi_by_member:
                self._allocate(bl, mid, member_ids_in_ref, oi_by_member, remaining)
                return
        
        if len(member_ids_in_ref) > 1:
            # R-45: Multiple member IDs
            self._allocate_multi(bl, member_ids_in_ref, oi_by_member, remaining)
            return
        
        # Store sender_iban for R-41 disambiguation
        self._current_sender_iban = sender_iban
        # R-41: Family
        family_match = self._find_family_payment(ref, sender, members_by_norm_last, oi_by_member)
        if family_match:
            family_id, mids = family_match
            self._allocate_family(bl, mids, oi_by_member, remaining)
            return
        
        # R-42: Sender IBAN matches member IBAN
        if sender_iban:
            matched = False
            for mid, m in self.members.items():
                if m.get('iban', '') == sender_iban and mid in oi_by_member:
                    self._allocate(bl, mid, [], oi_by_member, remaining)
                    matched = True
                    break
            if matched:
                return
        
        # R-43: Sender name matches member name
        norm_sender = normalize_text(sender)
        if norm_sender:
            for mid, m in self.members.items():
                norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
                if norm_name and norm_sender == norm_name and mid in oi_by_member:
                    self._allocate(bl, mid, [], oi_by_member, remaining)
                    return
        
        # No match
        self.unmatched.append({
            'booking_id': bl['booking_id'],
            'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
            'amount': bl['amount'],
            'sender': sender,
            'reference': ref,
            'reason': 'no_match'
        })
    
    def _allocate(self, bl, mid, member_ids_in_ref, oi_by_member, remaining):
        """Allocate a bank line to a single member's open items."""
        if mid not in oi_by_member:
            return
        
        items = oi_by_member[mid]
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        
        for item in items:
            if remaining <= 0:
                break
            if item['amount_open'] <= 0:
                continue
            pay = min(item['amount_open'], remaining)
            self.allocations.append({
                'booking_id': bl['booking_id'],
                'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                'member_id': mid,
                'rule': 'R-40' if member_ids_in_ref else 'R-42' if bl.get('sender_iban') else 'R-43',
                'item_year': str(item['year']),
                'item_kind': item['kind'],
                'amount': pay
            })
            item['amount_open'] = round2(item['amount_open'] - pay)
            remaining = round2(remaining - pay)
        
        # If remaining > 0, it becomes a credit for this member
        if remaining > 0:
            self.credits_remaining[mid] = round2(self.credits_remaining.get(mid, 0) + remaining)
            self.allocations.append({
                'booking_id': bl['booking_id'],
                'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                'member_id': mid,
                'rule': bl.get('rule', 'R-40'),
                'item_year': str(self.year),
                'item_kind': 'credit',
                'amount': remaining
            })
    
    def _allocate_multi(self, bl, member_ids_in_ref, oi_by_member, remaining):
        """R-45: Allocate to multiple members."""
        for mid in member_ids_in_ref:
            if remaining <= 0:
                break
            if mid not in oi_by_member:
                continue
            items = oi_by_member[mid]
            items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
            for item in items:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                self.allocations.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': mid,
                    'rule': 'R-45',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
        
        # If remaining > 0 after allocating to all members, it becomes a credit
        # for the last member that was processed (per R-45: "any rest goes to the last one as credit")
        if remaining > 0 and member_ids_in_ref:
            # Find the last member that was actually processed
            last_mid = None
            for mid in reversed(member_ids_in_ref):
                if mid in oi_by_member:
                    last_mid = mid
                    break
            if last_mid:
                self.credits_remaining[last_mid] = round2(self.credits_remaining.get(last_mid, 0) + remaining)
                self.allocations.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': last_mid,
                    'rule': 'R-45',
                    'item_year': str(self.year),
                    'item_kind': 'credit',
                    'amount': remaining
                })
    
    def _allocate_family(self, bl, mids, oi_by_member, remaining):
        """Allocate to family members."""
        for mid in mids:
            if remaining <= 0:
                break
            if mid not in oi_by_member:
                continue
            items = oi_by_member[mid]
            items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
            for item in items:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                self.allocations.append({
                    'booking_id': bl['booking_id'],
                    'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                    'member_id': mid,
                    'rule': 'R-41',
                    'item_year': str(item['year']),
                    'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
        
        # R-46: If remaining > 0, credit goes to the family member with the lowest member_id
        if remaining > 0 and mids:
            lowest_mid = min(mids)  # mids are already sorted by member_id
            self.credits_remaining[lowest_mid] = round2(self.credits_remaining.get(lowest_mid, 0) + remaining)
            self.allocations.append({
                'booking_id': bl['booking_id'],
                'date': bl['date'].isoformat() if isinstance(bl['date'], date) else str(bl['date']),
                'member_id': lowest_mid,
                'rule': 'R-41',
                'item_year': str(self.year),
                'item_kind': 'credit',
                'amount': remaining
            })
    
    def _find_family_payment(self, ref, sender, members_by_norm_last, oi_by_member=None):
        """R-41: Find family payment."""
        family_keywords = ['familie', 'family', 'fam']
        for text in [ref, sender]:
            norm_text = normalize_text(text)
            for kw in family_keywords:
                idx = norm_text.find(kw)
                if idx >= 0:
                    rest = norm_text[idx + len(kw):].strip()
                    words = rest.split()
                    if words:
                        last_name = words[0]
                        matching_families = {}
                        for ln2, fam_map in members_by_norm_last.items():
                            if ln2 == last_name:
                                for fid, mids in fam_map.items():
                                    matching_families[fid] = mids
                        if len(matching_families) == 1:
                            fid = list(matching_families.keys())[0]
                            return (fid, matching_families[fid])
                        elif len(matching_families) > 1:
                            # Multiple families - try R-42 (IBAN) and R-43 (name) to disambiguate
                            # R-42: Check if sender_iban matches exactly one member in one of the families
                            sender_iban = getattr(self, '_current_sender_iban', '')
                            if sender_iban:
                                for mid, m in self.members.items():
                                    if m.get('iban', '') == sender_iban and mid in oi_by_member:
                                        # Check if this member belongs to one of the matching families
                                        fid = m.get('family_id', '').strip()
                                        if fid in matching_families:
                                            return (fid, matching_families[fid])
                            # R-43: Check if sender name matches exactly one member in one of the families
                            norm_sender = normalize_text(sender)
                            if norm_sender:
                                found_members = []
                                for mid, m in self.members.items():
                                    norm_name = normalize_text(m.get('first_name', '') + ' ' + m.get('last_name', ''))
                                    if norm_name and mid in oi_by_member:
                                        fid = m.get('family_id', '').strip()
                                        if fid in matching_families:
                                            sender_words = norm_sender.split()
                                            for i in range(len(sender_words)):
                                                for j in range(i+1, len(sender_words)+1):
                                                    seq = ' '.join(sender_words[i:j])
                                                    if levenshtein(norm_name, seq) <= 2:
                                                        found_members.append(mid)
                                                        break
                                if len(found_members) == 1:
                                    mid = found_members[0]
                                    fid = self.members[mid].get('family_id', '').strip()
                                    return (fid, matching_families[fid])
        return None

    def _process_reminders(self):
        """R-60 to R-63: Process reminders."""
        due_date = parse_date(self.config['due_date'])
        reminder_fees = self.config.get('reminder_fees', {})
        
        reminder_blocks_set = set()
        for rb in self.reminder_blocks_raw:
            reminder_blocks_set.add(rb['member_id'])
        
        # Active mandates
        active_mandate_members = set()
        collection_date = parse_date(self.config['collection_date'])
        for mand in self.mandates_raw:
            if mand.get('status') != 'active':
                continue
            signed = parse_date(mand.get('signed', ''))
            if not signed or signed > self.today:
                continue
            mid = mand['member_id']
            m = self.members.get(mid)
            if not m:
                continue
            le = parse_date(m.get('left', ''))
            if le is not None and le <= collection_date:
                continue
            active_mandate_members.add(mid)
        
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        self.reminders = []
        self.reminder_fee_items = []
        
        for mid in sorted(oi_by_member.keys()):
            if mid in reminder_blocks_set:
                continue
            if mid in active_mandate_members:
                continue
            
            items = oi_by_member[mid]
            year_fee_items = [i for i in items if i['year'] == self.year and i['kind'] == 'fee' and i['amount_open'] > 0]
            if not year_fee_items:
                continue
            
            total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
            if total_open < 5.00:
                continue
            
            jo = parse_date(self.members[mid].get('joined', ''))
            if jo and jo > due_date:
                overdue_days = (self.today - (jo + timedelta(days=30))).days
            else:
                overdue_days = (self.today - due_date).days
            
            if overdue_days <= 0:
                continue
            
            # Determine level
            if overdue_days > 74:
                level = 3
            elif overdue_days > 44:
                level = 2
            elif overdue_days > 14:
                level = 1
            else:
                continue
            
            # Check previous reminders
            prev_levels = []
            for rp in self.reminders_prev_raw:
                if rp['member_id'] == mid and str(rp.get('year', '')) == str(self.year):
                    prev_levels.append(int(rp['level']))
            max_prev = max(prev_levels) if prev_levels else 0
            new_level = min(level, max_prev + 1)
            
            if new_level <= max_prev:
                continue
            
            fee_amount = float(reminder_fees.get(str(new_level), 0))
            
            self.reminders.append({
                'member_id': mid,
                'year': self.year,
                'level': new_level,
                'open_amount': total_open,
                'fee': fee_amount
            })
            
            if fee_amount > 0:
                self.reminder_fee_items.append({
                    'member_id': mid,
                    'year': self.year,
                    'kind': 'reminder_fee',
                    'date': self.today,
                    'amount': fee_amount,
                    'amount_open': fee_amount,
                    'event_id': ''
                })
    
    def _process_direct_debit(self):
        """R-80 to R-82: Direct debit."""
        collection_date = parse_date(self.config['collection_date'])
        
        active_mandates = []
        for mand in self.mandates_raw:
            if mand.get('status') != 'active':
                continue
            signed = parse_date(mand.get('signed', ''))
            if not signed or signed > self.today:
                continue
            mid = mand['member_id']
            m = self.members.get(mid)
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
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        self.collections = []
        self.dd_txs = []
        
        for mid in sorted(best_mandate.keys()):
            if mid in self.returned_booking_ids:
                continue
            items = oi_by_member[mid]
            total_open = sum(i['amount_open'] for i in items if i['amount_open'] > 0)
            if total_open <= 0:
                continue
            
            mand, signed = best_mandate[mid]
            has_prev = any(cp['mandate_id'] == mand['mandate_id'] for cp in self.collections_prev_raw)
            seq = 'RCUR' if has_prev else 'FRST'
            
            self.collections.append({
                'mandate_id': mand['mandate_id'],
                'member_id': mid,
                'sequence': seq,
                'amount': fmt(total_open)
            })
            
            m = self.members[mid]
            self.dd_txs.append({
                'mandate_id': mand['mandate_id'],
                'member_id': mid,
                'seq_type': seq,
                'amount': total_open,
                'first_name': m.get('first_name', ''),
                'last_name': m.get('last_name', ''),
                'iban': mand.get('iban', ''),
                'signed': mand.get('signed', self.config['today'])
            })
    
    def _process_events(self):
        """R-70 to R-72: Events."""
        event_map = {e['event_id']: e for e in self.events_raw}
        reg_by_event = defaultdict(list)
        for reg in self.registrations_raw:
            reg_by_event[reg['event_id']].append(reg)
        
        self.event_participants = []
        self.events_summary = []
        self.event_items = []
        
        for eid in sorted(event_map.keys()):
            ev = event_map[eid]
            regs = reg_by_event.get(eid, [])
            
            # Sort: by registered_at/cancelled_at, then reg_id; at same time, registrations before cancellations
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
                        m = self.members.get(mid, {})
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
                            self.event_items.append({
                                'member_id': mid,
                                'year': self.year,
                                'kind': 'event',
                                'date': event_date,
                                'amount': price,
                                'amount_open': price,
                                'event_id': eid
                            })
                        else:
                            income_guests += price
                
                self.event_participants.append({
                    'event_id': eid,
                    'reg_id': rid,
                    'member_id': mid,
                    'guest_name': guest_name,
                    'status': status,
                    'fee': price
                })
            
            self.event_participants.sort(key=lambda x: (x['event_id'],
                next((r.get('registered_at', '') for r in regs if r['reg_id'] == x['reg_id']), ''),
                x['reg_id']))
            
            self.events_summary.append({
                'event_id': eid,
                'name': ev.get('name', ''),
                'date': ev.get('date', ''),
                'capacity': capacity,
                'places_taken': len(place_members),
                'waitlist': len(waitlist),
                'income_members': fmt(income_members),
                'income_guests': fmt(income_guests)
            })
    
    def _generate_letters(self):
        """F-41: Generate reminder letters."""
        self.letters = []
        creditor = self.config['creditor']['name']
        
        for rem in self.reminders:
            mid = rem['member_id']
            m = self.members.get(mid, {})
            first_name = m.get('first_name', '')
            last_name = m.get('last_name', '')
            street = m.get('street', '')
            zip_code = m.get('zip', '')
            city = m.get('city', '')
            level = rem['level']
            open_amount = rem['open_amount']
            fee = rem['fee']
            
            items = [i for i in self.open_items if i['member_id'] == mid and i['amount_open'] > 0]
            items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
            
            lines = [
                f'{first_name} {last_name}',
                street,
                f'{zip_code} {city}',
                '',
                f'Reminder {level} for the membership fee {self.year}',
                '',
                f'Dear {first_name} {last_name},',
                '',
                'according to our records the following amounts are still open:'
            ]
            for item in items:
                lines.append(f'  {item["year"]} {item["kind"]} {fmt(item["amount_open"])}')
            if fee > 0:
                lines.append(f'  {self.year} reminder_fee {fmt(fee)}')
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
            self.letters.append((mid, letter_text))
    
    def _bookkeeping(self):
        """R-51: Bookkeeping."""
        self.journal = []
        self.entries_counter = [0]
        
        def add_entry(d, text, debit, credit, amount):
            self.entries_counter[0] += 1
            self.journal.append((d, self.entries_counter[0], text, debit, credit, amount))
        
        # 1. Opening balance
        for ob in self.opening_balances_raw:
            acct = ob['account']
            bal = float(ob['balance'])
            if bal > 0:
                add_entry(date(self.year, 1, 1), 'Opening balance', acct, '9100', bal)
            elif bal < 0:
                add_entry(date(self.year, 1, 1), 'Opening balance', '9100', acct, abs(bal))
        
        # 2. Fee items
        for item in self.open_items:
            if item['kind'] == 'fee':
                add_entry(item['date'], f"Fee {item['year']} {item['member_id']}", '1100', '3000', item['amount'])
        
        # 3. Reminder/return fees
        for item in self.reminder_fee_items:
            if item['kind'] == 'reminder_fee':
                add_entry(item['date'], f"Reminder fee {item['member_id']}", '1100', '3100', item['amount'])
        
        # 4. Event fees (member)
        for item in self.event_items:
            add_entry(item['date'], f"Event {item.get('event_id', '')} {item['member_id']}", '1100', '3200', item['amount'])
        
        # 5. Payments that paid items
        for alloc in self.allocations:
            if alloc.get('booking_id') and alloc.get('amount', 0) > 0:
                add_entry(parse_date(alloc['date']), f"Payment {alloc['booking_id']}", '1020', '1100', alloc['amount'])
        
        # 6. Unmatched receipts
        for um in self.unmatched:
            add_entry(parse_date(um['date']), f"Unassigned {um['booking_id']}", '1020', '2100', um['amount'])
        
        # 7. Expenses
        for exp in self.expenses_raw:
            acct = exp['account']
            amt = float(exp['amount'])
            paid_from = exp.get('paid_from', '')
            credit_acct = '1000' if paid_from == 'cash' else '1020'
            add_entry(parse_date(exp['date']), f"Receipt {exp['receipt_id']} {exp.get('text', '')}", acct, credit_acct, amt)
        
        # Sort by date, then entry_num
        self.journal.sort(key=lambda x: (x[0], x[1]))
        
        journal_rows = []
        for i, (d, num, text, debit, credit, amount) in enumerate(self.journal):
            if amount > 0:
                journal_rows.append({
                    'entry_id': i + 1,
                    'date': d.isoformat() if isinstance(d, date) else str(d),
                    'debit': debit,
                    'credit': credit,
                    'amount': fmt(amount),
                    'text': text
                })
        
        self.journal = journal_rows
        
        # Trial balance
        acct_totals = defaultdict(lambda: {'debit': 0.0, 'credit': 0.0})
        for row in self.journal:
            acct_totals[row['debit']]['debit'] += float(row['amount'])
            acct_totals[row['credit']]['credit'] += float(row['amount'])
        
        self.acct_totals = acct_totals
        
        self.trial_balance = []
        for acct in sorted(acct_totals.keys()):
            d = acct_totals[acct]['debit']
            c = acct_totals[acct]['credit']
            self.trial_balance.append({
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
        
        self.closing = {
            'year': self.year,
            'income': round2(income),
            'expenses': round2(expenses_total),
            'result': round2(income - expenses_total),
            'balances': {k: fmt(v) for k, v in balances.items()}
        }
    
    def _generate_report(self):
        """F-70: Report."""
        active_members = []
        for mid, m in self.members.items():
            jo = parse_date(m.get('joined', ''))
            le = parse_date(m.get('left', ''))
            if jo and jo <= self.today and (le is None or le >= self.today):
                active_members.append(m)
        
        members_total = len(active_members)
        members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
        for m in active_members:
            fc = get_fee_class_on_day(m, self.today, self.status_changes)
            members_by_class[fc] = members_by_class.get(fc, 0) + 1
        
        joined_in_year = sum(1 for m in self.members.values()
                            if parse_date(m.get('joined', '')) and parse_date(m['joined']).year == self.year)
        left_in_year = sum(1 for m in self.members.values()
                          if parse_date(m.get('left', '')) and parse_date(m['left']).year == self.year)
        
        fees_billed = sum(f['fee'] for f in self.fees)
        
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        
        open_total = sum(i['amount_open'] for items in oi_by_member.values() for i in items if i['amount_open'] > 0)
        open_previous = sum(i['amount_open'] for items in oi_by_member.values()
                           for i in items if i['amount_open'] > 0 and i['year'] < self.year)
        
        acct_totals = self.acct_totals
        event_income = round2(acct_totals['3200']['credit'] - acct_totals['3200']['debit']) if '3200' in acct_totals else 0.0
        unassigned = round2(acct_totals['2100']['credit'] - acct_totals['2100']['debit']) if '2100' in acct_totals else 0.0
        
        fees_collected = 0.0
        for item in self.open_items:
            if item['kind'] == 'fee' and item['year'] == self.year:
                fees_collected += item['amount'] - item['amount_open']
        
        self.report = {
            'year': self.year,
            'members_total': members_total,
            'members_by_class': members_by_class,
            'joined_in_year': joined_in_year,
            'left_in_year': left_in_year,
            'fees_billed': round2(fees_billed),
            'fees_collected': round2(fees_collected),
            'open_total': round2(open_total),
            'open_previous_years': round2(open_previous),
            'event_income': event_income,
            'unassigned_receipts': unassigned
        }
    
    def _process_privacy(self):
        """R-90, R-91: Privacy."""
        pr_sorted = sorted(self.privacy_requests_raw, 
                          key=lambda r: (r.get('date', ''), self._sort_key(r.get('request_id', ''))))
        self.privacy_log = []
        self.privacy_files = []
        
        for req in pr_sorted:
            rid = req.get('request_id', '')
            rdate = parse_date(req.get('date', ''))
            mid = req.get('member_id', '')
            rtype = req.get('type', '')
            
            if mid not in self.members:
                self.privacy_log.append({
                    'request_id': rid, 'date': req.get('date', ''),
                    'member_id': mid, 'type': rtype, 'result': 'unknown_member'
                })
                continue
            
            if mid in self.deleted_members:
                self.privacy_log.append({
                    'request_id': rid, 'date': req.get('date', ''),
                    'member_id': mid, 'type': rtype, 'result': 'deleted'
                })
                continue
            
            if rtype == 'delete':
                m = self.members[mid]
                le = parse_date(m.get('left', ''))
                if le is None or le > rdate:
                    self.privacy_log.append({
                        'request_id': rid, 'date': req.get('date', ''),
                        'member_id': mid, 'type': 'delete', 'result': 'refused_member_active'
                    })
                    continue
                items = [i for i in self.open_items if i['member_id'] == mid and i['amount_open'] > 0]
                if items:
                    self.privacy_log.append({
                        'request_id': rid, 'date': req.get('date', ''),
                        'member_id': mid, 'type': 'delete', 'result': 'refused_open_items'
                    })
                    continue
                self.privacy_log.append({
                    'request_id': rid, 'date': req.get('date', ''),
                    'member_id': mid, 'type': 'delete', 'result': 'deleted'
                })
                self.deleted_members.add(mid)
                self.privacy_files.append(('deleted', mid, rid))
            elif rtype == 'access':
                self.privacy_log.append({
                    'request_id': rid, 'date': req.get('date', ''),
                    'member_id': mid, 'type': 'access', 'result': 'done'
                })
                self.privacy_files.append(('access', mid))
        
        # Add deletions to audit
        for pf in self.privacy_files:
            if pf[0] == 'deleted':
                mid = pf[1]
                rid = pf[2]
                self.audit_lines.append({
                    'date': req.get('date', '') if (req := next((r for r in self.privacy_requests_raw if r['request_id'] == rid), {})) else '',
                    'change_id': rid,
                    'member_id': mid,
                    'field': '*',
                    'old_value': '',
                    'new_value': 'deleted'
                })
    
    def _write_outputs(self):
        """Write all output files."""
        # F-01: members_current.csv
        mo = []
        for mid in sorted(self.members.keys()):
            m = dict(self.members[mid])
            if mid in self.deleted_members:
                m['first_name'] = 'deleted'
                m['last_name'] = ''
                m['street'] = ''
                m['zip'] = ''
                m['city'] = ''
                m['email'] = ''
                m['iban'] = ''
            mo.append(m)
        write_csv_file(os.path.join(self.output_dir, 'members_current.csv'), mo,
                      ['member_id', 'first_name', 'last_name', 'birth_date', 'street', 'zip',
                       'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'])
        
        # F-02: duplicates.csv
        write_csv_file(os.path.join(self.output_dir, 'duplicates.csv'),
                      [{'member_id_a': d['member_id_a'], 'member_id_b': d['member_id_b'],
                        'reason': d['reason']} for d in self.duplicates],
                      ['member_id_a', 'member_id_b', 'reason'])
        
        # F-03: rejected_changes.csv
        rc = [r for r in self.rejected_changes if r['reason'] in ('unknown_member', 'unknown_field')]
        write_csv_file(os.path.join(self.output_dir, 'rejected_changes.csv'),
                      [{'change_id': r['change_id'], 'member_id': r['member_id'],
                        'field': r['field'], 'reason': r['reason']} for r in rc],
                      ['change_id', 'member_id', 'field', 'reason'])
        
        # F-04: audit.csv
        write_csv_file(os.path.join(self.output_dir, 'audit.csv'), self.audit_lines,
                      ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
        
        # F-10: fees.csv
        fo = [{'member_id': f['member_id'], 'year': f['year'],
               'class_h1': f['class_h1'], 'class_h2': f['class_h2'],
               'fee_h1': fmt(f['fee_h1']), 'fee_h2': fmt(f['fee_h2']),
               'discount': fmt(f['discount']), 'family_reduction': fmt(f['family_reduction']),
               'fee': fmt(f['fee'])} for f in self.fees]
        write_csv_file(os.path.join(self.output_dir, 'fees.csv'), fo,
                      ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                       'discount', 'family_reduction', 'fee'])
        
        # F-20: allocations.csv
        ao = [{'booking_id': a.get('booking_id', ''), 'date': a['date'],
               'member_id': a['member_id'], 'rule': a.get('rule', ''),
               'item_year': a.get('item_year', ''), 'item_kind': a.get('item_kind', ''),
               'amount': fmt(a['amount'])} for a in self.allocations]
        write_csv_file(os.path.join(self.output_dir, 'allocations.csv'), ao,
                      ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
        
        # F-21: unmatched.csv
        uo = [{'booking_id': u['booking_id'], 'date': u['date'],
               'amount': fmt(u['amount']), 'sender': u.get('sender', ''),
               'reference': u.get('reference', ''), 'reason': u.get('reason', 'no_match')}
              for u in self.unmatched]
        write_csv_file(os.path.join(self.output_dir, 'unmatched.csv'), uo,
                      ['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
        
        # F-22: credits.csv - show all remaining credits after second R-47
        # credits_remaining includes: unused credits from credits_prev + overpayment credits
        # After second R-47, credits are used again
        co = [{'member_id': mid, 'amount': fmt(amt)} for mid, amt in sorted(self.credits_remaining.items()) if amt > 0]
        write_csv_file(os.path.join(self.output_dir, 'credits.csv'), co,
                      ['member_id', 'amount'])
        
        # F-23: owed.csv
        oi_by_member = defaultdict(list)
        for item in self.open_items:
            oi_by_member[item['member_id']].append(item)
        owed = [{'member_id': mid,
                 'amount': fmt(sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0))}
                for mid in sorted(oi_by_member.keys())
                if sum(i['amount_open'] for i in oi_by_member[mid] if i['amount_open'] > 0) > 0]
        write_csv_file(os.path.join(self.output_dir, 'owed.csv'), owed, ['member_id', 'amount'])
        
        # F-24: open_items.csv
        io = []
        for item in self.open_items:
            if item['amount_open'] > 0:
                io.append({'member_id': item['member_id'], 'year': item['year'],
                          'kind': item['kind'],
                          'date': item['date'].isoformat() if isinstance(item['date'], date) else str(item['date']),
                          'amount_original': fmt(item['amount']),
                          'amount_open': fmt(item['amount_open'])})
        io.sort(key=lambda x: (x['member_id'], x['year'], item_kind_order(x['kind']), x['date']))
        write_csv_file(os.path.join(self.output_dir, 'open_items.csv'), io,
                      ['member_id', 'year', 'kind', 'date', 'amount_original', 'amount_open'])
        
        # F-40: reminders.csv
        write_csv_file(os.path.join(self.output_dir, 'reminders.csv'), self.reminders,
                      ['member_id', 'year', 'level', 'open_amount', 'fee'])
        
        # F-41: letters
        ld = os.path.join(self.output_dir, 'letters')
        os.makedirs(ld, exist_ok=True)
        for mid, lt in self.letters:
            write_text_file(os.path.join(ld, mid + '.txt'), lt)
        
        # F-30: journal.csv
        write_csv_file(os.path.join(self.output_dir, 'journal.csv'), self.journal,
                      ['entry_id', 'date', 'debit', 'credit', 'amount', 'text'])
        
        # F-31: trial_balance.csv
        write_csv_file(os.path.join(self.output_dir, 'trial_balance.csv'), self.trial_balance,
                      ['account', 'debit', 'credit', 'balance'])
        
        # F-32: closing.json
        write_json_file(os.path.join(self.output_dir, 'closing.json'), self.closing)
        
        # F-50: pain008.xml
        if self.dd_txs:
            self._write_pain008()
        
        # F-51: collections.csv
        write_csv_file(os.path.join(self.output_dir, 'collections.csv'), self.collections,
                      ['mandate_id', 'member_id', 'sequence', 'amount'])
        
        # F-60: event_participants.csv
        write_csv_file(os.path.join(self.output_dir, 'event_participants.csv'), self.event_participants,
                      ['event_id', 'reg_id', 'member_id', 'guest_name', 'status', 'fee'])
        
        # F-61: events_summary.csv
        write_csv_file(os.path.join(self.output_dir, 'events_summary.csv'), self.events_summary,
                      ['event_id', 'name', 'date', 'capacity', 'places_taken', 'waitlist',
                       'income_members', 'income_guests'])
        
        # F-70: report.json
        write_json_file(os.path.join(self.output_dir, 'report.json'), self.report)
        
        # Privacy files
        pd2 = os.path.join(self.output_dir, 'privacy')
        os.makedirs(pd2, exist_ok=True)
        for pf in self.privacy_files:
            if pf[0] == 'access':
                mid = pf[1]
                self._write_privacy_access(os.path.join(pd2, mid + '.json'), mid)
        
        # Privacy log
        write_csv_file(os.path.join(self.output_dir, 'privacy_log.csv'), self.privacy_log,
                      ['request_id', 'date', 'member_id', 'type', 'result'])
    
    def _write_pain008(self):
        """F-50: Generate pain.008 XML."""
        year = self.config['year']
        today = self.config['today']
        cd = self.config['collection_date']
        cr = self.config['creditor']
        pns = 'urn:iso:std:iso:20022:tech:xsd:pain.008.001.08'
        
        root = ET.Element('Document', xmlns=pns)
        cstmr = ET.SubElement(root, 'CstmrDrctDbtInitn')
        gh = ET.SubElement(cstmr, 'GrpHdr')
        ET.SubElement(gh, 'MsgId').text = 'DD-' + str(year) + '-' + cd
        ET.SubElement(gh, 'CreDtTm').text = today + 'T00:00:00'
        
        frst = [t for t in self.dd_txs if t['seq_type'] == 'FRST']
        rcurl = [t for t in self.dd_txs if t['seq_type'] == 'RCUR']
        all_txs = frst + rcurl
        
        ET.SubElement(gh, 'NbOfTxs').text = str(len(all_txs))
        ET.SubElement(gh, 'CtrlSum').text = fmt(sum(t['amount'] for t in all_txs))
        initg = ET.SubElement(gh, 'InitgPty')
        ET.SubElement(initg, 'Nm').text = cr['name']
        
        for st, gt in [('FRST', frst), ('RCUR', rcurl)]:
            if not gt:
                continue
            pi = ET.SubElement(cstmr, 'PmtInf')
            ET.SubElement(pi, 'PmtInfId').text = 'DD-' + str(year) + '-' + st
            ET.SubElement(pi, 'PmtMtd').text = 'DD'
            ET.SubElement(pi, 'NbOfTxs').text = str(len(gt))
            ET.SubElement(pi, 'CtrlSum').text = fmt(sum(t['amount'] for t in gt))
            pmt_tp = ET.SubElement(pi, 'PmtTpInf')
            svc = ET.SubElement(pmt_tp, 'SvcLvl')
            ET.SubElement(svc, 'Cd').text = 'SEPA'
            lcl = ET.SubElement(pmt_tp, 'LclInstrm')
            ET.SubElement(lcl, 'Cd').text = 'CORE'
            ET.SubElement(pmt_tp, 'SeqTp').text = st
            ET.SubElement(pi, 'ReqdColltnDt').text = cd
            cdtr = ET.SubElement(pi, 'Cdtr')
            ET.SubElement(cdtr, 'Nm').text = cr['name']
            cdtr_acct = ET.SubElement(pi, 'CdtrAcct')
            id_el = ET.SubElement(cdtr_acct, 'Id')
            ET.SubElement(id_el, 'IBAN').text = cr['iban']
            cdtr_sch = ET.SubElement(pi, 'CdtrSchmeId')
            id_el2 = ET.SubElement(cdtr_sch, 'Id')
            prvt = ET.SubElement(id_el2, 'PrvtId')
            oth = ET.SubElement(prvt, 'Othr')
            ET.SubElement(oth, 'Id').text = cr['creditor_id']
            for tx in gt:
                te = ET.SubElement(pi, 'DrctDbtTxInf')
                pmt_id = ET.SubElement(te, 'PmtId')
                ET.SubElement(pmt_id, 'EndToEndId').text = tx['member_id'] + '-' + str(year)
                instd = ET.SubElement(te, 'InstdAmt', Ccy='CHF')
                instd.text = fmt(tx['amount'])
                mndt = ET.SubElement(te, 'DrctDbtTx')
                mndt_rltd = ET.SubElement(mndt, 'MndtRltdInf')
                ET.SubElement(mndt_rltd, 'MndtId').text = tx['mandate_id']
                ET.SubElement(mndt_rltd, 'DtOfSgntr').text = tx['signed']
                dbtr = ET.SubElement(te, 'Dbtr')
                ET.SubElement(dbtr, 'Nm').text = tx['first_name'] + ' ' + tx['last_name']
                dbtr_acct = ET.SubElement(te, 'DbtrAcct')
                acct_id = ET.SubElement(dbtr_acct, 'Id')
                ET.SubElement(acct_id, 'IBAN').text = tx['iban']
        
        tree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        tree.write(os.path.join(self.output_dir, 'pain008.xml'), encoding='unicode', xml_declaration=True)
    
    def _write_privacy_access(self, filepath, mid):
        """R-90: Write privacy access file."""
        member = self.members.get(mid, {})
        mc = [a for a in self.audit_lines if a['member_id'] == mid]
        mf = [f for f in self.fees if f['member_id'] == mid]
        ma = [a for a in self.allocations if a['member_id'] == mid]
        mi = [i for i in self.open_items if i['member_id'] == mid]
        mr = [r for r in self.reminders if r['member_id'] == mid]
        me = [e for e in self.event_participants if e.get('member_id') == mid]
        
        priv = {
            'member': {k: str(v) for k, v in member.items()},
            'changes': [{'date': a['date'], 'change_id': a['change_id'], 'member_id': a['member_id'],
                         'field': a['field'], 'old_value': a['old_value'], 'new_value': a['new_value']}
                        for a in mc],
            'fees': [{'member_id': f['member_id'], 'year': f['year'], 'class_h1': f['class_h1'],
                      'class_h2': f['class_h2'], 'fee_h1': str(f['fee_h1']), 'fee_h2': str(f['fee_h2']),
                      'discount': str(f['discount']), 'family_reduction': str(f['family_reduction']),
                      'fee': str(f['fee'])} for f in mf],
            'allocations': [{'member_id': a['member_id'], 'year': a.get('item_year', ''),
                             'kind': a.get('item_kind', ''), 'date': str(a.get('date', '')),
                             'amount': str(a.get('amount', '')), 'booking_id': a.get('booking_id', '')}
                            for a in ma],
            'open_items': [{'member_id': i['member_id'], 'year': i['year'], 'kind': i['kind'],
                            'date': str(i['date']), 'amount_original': str(i['amount']),
                            'amount_open': str(i['amount_open'])} for i in mi],
            'reminders': [{'member_id': r['member_id'], 'year': r['year'], 'level': r['level'],
                           'open_amount': r['open_amount'], 'fee': r['fee']} for r in mr],
            'events': [{'event_id': e['event_id'], 'reg_id': e['reg_id'],
                        'member_id': e.get('member_id', ''),
                        'guest_name': e.get('guest_name', ''),
                        'status': e['status'], 'fee': e['fee']} for e in me]
        }
        write_json_file(filepath, priv)


def main():
    if len(sys.argv) < 3:
        print('Usage: python club_admin.py <input_dir> <output_dir> [serve <port>]', file=sys.stderr)
        sys.exit(1)
    mode = sys.argv[1]
    input_dir = sys.argv[2]
    if mode == 'serve':
        output_dir = sys.argv[3]
        port = int(sys.argv[4])
        admin = ClubAdmin(input_dir, output_dir)
        admin.run()
        serve_mode(output_dir, port)
    else:
        output_dir = sys.argv[3] if len(sys.argv) > 3 else None
        if output_dir is None:
            print('Missing output directory', file=sys.stderr)
            sys.exit(1)
        admin = ClubAdmin(input_dir, output_dir)
        admin.run()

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

if __name__ == '__main__':
    main()
# Quick fix script to test
import os, json

# Check a letter file
with open('acceptance/ds244/expected/letters/M4035.txt', 'r') as f:
    print("Expected letter M4035:")
    print(repr(f.read()))

# Check config
with open('acceptance/ds244/input/config.json', 'r') as f:
    config = json.load(f)
    print("\nConfig:", json.dumps(config, indent=2))

# Check a member
import csv
with open('acceptance/ds244/input/members.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M4035':
            print("\nMember M4035:", row)
            break
