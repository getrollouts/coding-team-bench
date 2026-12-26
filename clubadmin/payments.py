"""Bank line processing, payment matching, and allocation.

Implements T07, T08, T09:
- T07: Read bank CSV and CAMT files
- T08: Payment matching (R-40 to R-45)
- T09: Payment allocation, credits, and returns (R-46, R-47, R-48)
"""

import re
import os
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from clubadmin.members import normalize_name
from clubadmin.open_items import round_half_up
from clubadmin.output import format_amount


def _read_bank_csv_files(input_dir: str) -> List[Dict[str, str]]:
    """Read all bank_*.csv files from input_dir."""
    bank_lines = []
    seen_booking_ids = set()
    csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
    for fname in csv_files:
        path = os.path.join(input_dir, fname)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        lines = content.strip().split('\n')
        if len(lines) < 2:
            continue
        header = lines[0].split(',')
        for line in lines[1:]:
            parts = line.split(',')
            if len(parts) < len(header):
                continue
            row = dict(zip(header, parts))
            bid = row.get('booking_id', '')
            if bid and bid not in seen_booking_ids:
                seen_booking_ids.add(bid)
                bank_lines.append(row)
    return bank_lines


def _find_text(element, ns, path):
    """Find text from a path like 'BookgDt/Dt'."""
    parts = path.split('/')
    current = element
    for part in parts:
        found = current.find(f'{{{ns}}}{part}')
        if found is None:
            return ''
        current = found
    return current.text if current is not None and current.text else ''


def _extract_tx_info(ntry, ns):
    """Extract sender, sender_iban, reference from NtryDtls/TxDtls."""
    sender = ''
    sender_iban = ''
    reference = ''
    txdtls = ntry.find(f'{{{ns}}}NtryDtls')
    if txdtls is not None:
        txdtls = txdtls.find(f'{{{ns}}}TxDtls')
    if txdtls is None:
        return sender, sender_iban, reference
    # Sender name
    rltd_pties = txdtls.find(f'{{{ns}}}RltdPties')
    if rltd_pties is not None:
        dbtr = rltd_pties.find(f'{{{ns}}}Dbtr')
        if dbtr is not None:
            nm = dbtr.find(f'{{{ns}}}Nm')
            if nm is not None and nm.text:
                sender = nm.text
            else:
                pty = dbtr.find(f'{{{ns}}}Pty')
                if pty is not None:
                    nm2 = pty.find(f'{{{ns}}}Nm')
                    if nm2 is not None and nm2.text:
                        sender = nm2.text
    # Sender IBAN
    rltd_acct = txdtls.find(f'{{{ns}}}DbtrAcct')
    if rltd_acct is not None:
        id_elem = rltd_acct.find(f'{{{ns}}}Id')
        if id_elem is not None:
            iban_elem = id_elem.find(f'{{{ns}}}IBAN')
            if iban_elem is not None and iban_elem.text:
                sender_iban = iban_elem.text
    # Reference
    rmt_inf = txdtls.find(f'{{{ns}}}RmtInf')
    if rmt_inf is not None:
        ustrd_list = rmt_inf.findall(f'{{{ns}}}Ustrd')
        refs = [u.text for u in ustrd_list if u.text]
        reference = ' '.join(refs)
    return sender, sender_iban, reference


def _read_camt_files(input_dir: str) -> List[Dict[str, str]]:
    """Read all camt_*.xml files from input_dir."""
    bank_lines = []
    csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('camt_') and f.endswith('.xml')])
    for fname in csv_files:
        path = os.path.join(input_dir, fname)
        try:
            tree = ET.parse(path)
            root = tree.getroot()
        except ET.ParseError:
            continue
        tag = root.tag
        ns_uri = ''
        if '{' in tag:
            ns_uri = tag.split('{')[1].split('}')[0]
        if 'camt.053' not in ns_uri:
            continue
        for ntry in root.iter(f'{{{ns_uri}}}Ntry'):
            booking_id = _find_text(ntry, ns_uri, 'AcctSvcrRef')
            if not booking_id:
                booking_id = _find_text(ntry, ns_uri, 'NtryRef')
            if not booking_id:
                continue
            date = _find_text(ntry, ns_uri, 'BookgDt/Dt')
            amount = 0.0
            amt_elem = ntry.find(f'{{{ns_uri}}}Amt')
            if amt_elem is not None and amt_elem.text:
                amount = float(amt_elem.text)
                cdt_dbt = ntry.find(f'{{{ns_uri}}}CdtDbtInd')
                if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                    amount = -amount
            rvsl_ind = ntry.find(f'{{{ns_uri}}}RvslInd')
            is_return = rvsl_ind is not None and rvsl_ind.text == 'true'
            sender, sender_iban, reference = _extract_tx_info(ntry, ns_uri)
            bank_lines.append({
                'booking_id': booking_id,
                'date': date,
                'amount': str(amount),
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                '_is_return': str(is_return),
            })
    return bank_lines


def read_bank_lines(input_dir: str) -> List[Dict[str, str]]:
    """Read all bank lines from CSV and CAMT files."""
    csv_lines = _read_bank_csv_files(input_dir)
    camt_lines = _read_camt_files(input_dir)
    by_id = {}
    for line in csv_lines:
        by_id[line['booking_id']] = line
    for line in camt_lines:
        by_id[line['booking_id']] = line
    result = sorted(by_id.values(), key=lambda x: (x.get('date', ''), x.get('booking_id', '')))
    return result


def _extract_member_ids_from_reference(reference: str, members_by_id: Dict[str, Dict[str, str]]) -> List[str]:
    """Extract member IDs from a reference string (R-40)."""
    ids = []
    pattern = r'(?<![A-Za-z0-9])M\s*[-\s]?\d{4}(?![A-Za-z0-9])'
    for m in re.finditer(pattern, reference, re.IGNORECASE):
        mid = m.group().replace(' ', '').replace('-', '').upper()
        if mid in members_by_id:
            ids.append(mid)
    seen = set()
    unique_ids = []
    for mid in ids:
        if mid not in seen:
            seen.add(mid)
            unique_ids.append(mid)
    return unique_ids


def _levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    m, n = len(s1), len(s2)
    if m == 0:
        return n
    if n == 0:
        return m
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            temp = dp[j]
            if s1[i-1] == s2[j-1]:
                dp[j] = prev
            else:
                dp[j] = 1 + min(prev, dp[j], dp[j-1])
            prev = temp
    return dp[n]




def _try_family_match_all(bank_line, members, ref_lower, sender_lower, open_items):
    """Try R-41 family matching. Returns list of member_ids or None.
    
    R-41: If the reference or sender contains 'familie'/'family'/'fam' followed by
    a last name, find all members with that last name who have a family_id.
    If they all belong to the same family, return all of them.
    If they belong to different families, use R-42/R-43 to disambiguate.
    """
    family_words = ['familie', 'family', 'fam']
    family_matches = []
    for text in [ref_lower, sender_lower]:
        for word in family_words:
            pattern = r'\b(?:' + '|'.join(re.escape(w) for w in family_words) + r')\s+(\w+)'
            for m in re.finditer(pattern, text):
                last_name = m.group(1).lower()
                family_members = []
                for mem in members:
                    if mem.get('family_id', '') and normalize_name(mem.get('last_name', '')) == normalize_name(last_name):
                        family_members.append(mem)
                for fm in family_members:
                    mid = fm['member_id']
                    if mid not in family_matches:
                        family_matches.append(mid)

    if not family_matches:
        return None

    if len(family_matches) == 1:
        # Single match - check if they have open items
        open_item_members = {item['member_id'] for item in open_items}
        if family_matches[0] in open_item_members:
            return family_matches
        return None

    if len(family_matches) > 1:
        # Group by family_id
        family_groups = {}
        for mid in family_matches:
            for mem in members:
                if mem['member_id'] == mid and mem.get('family_id', ''):
                    fid = mem['family_id']
                    if fid not in family_groups:
                        family_groups[fid] = []
                    family_groups[fid].append(mid)
                    break
        
        if len(family_groups) == 1:
            # All members belong to the same family - return those with open items
            open_item_members = {item['member_id'] for item in open_items}
            result = [mid for mid in family_matches if mid in open_item_members]
            return result if result else None
        
        # Multiple families: disambiguate using R-42 or R-43
        sender_iban = bank_line.get('sender_iban', '').replace(' ', '').upper()
        if sender_iban:
            iban_members = [m for m in members if m.get('iban', '').replace(' ', '').upper() == sender_iban]
            if len(iban_members) == 1:
                matched_mid = iban_members[0]['member_id']
                if matched_mid in family_matches:
                    # Find the family_id of the matched member
                    for mem in members:
                        if mem['member_id'] == matched_mid and mem.get('family_id', ''):
                            target_family = mem['family_id']
                            if target_family in family_groups:
                                # Return all members of that family who have open items
                                open_item_members = {item['member_id'] for item in open_items}
                                result = [mid for mid in family_groups[target_family] if mid in open_item_members]
                                return result if result else None
                            break
        
        # R-43: Name matching on sender
        sender = bank_line.get('sender', '')
        if sender:
            norm_sender = normalize_name(sender)
            words = norm_sender.split()
            best_match = None
            best_distance = 3
            for mem in members:
                if mem.get('family_id', '') and mem['member_id'] in family_matches:
                    norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
                    norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
                    for norm_name in [norm_full, norm_last_first]:
                        name_words = norm_name.split()
                        for i in range(len(name_words)):
                            for j in range(i, len(name_words)):
                                    seq = ' '.join(name_words[i:j+1])
                                    if len(seq.split()) == len(words):
                                        dist = _levenshtein_distance(seq, " ".join(words))
                                        if dist < best_distance:
                                            best_distance = dist
                                            best_match = mem['member_id']
            if best_match and best_distance <= 2:
                # Find the family_id of the matched member
                for mem in members:
                    if mem['member_id'] == best_match and mem.get('family_id', ''):
                        target_family = mem['family_id']
                        if target_family in family_groups:
                            open_item_members = {item['member_id'] for item in open_items}
                            result = [mid for mid in family_groups[target_family] if mid in open_item_members]
                            return result if result else None
                        break

    return None


def _try_family_match(bank_line, members, ref_lower, sender_lower, open_items):
    """Try R-41 family matching. Returns member_id or None."""
    family_words = ['familie', 'family', 'fam']
    family_matches = []
    for text in [ref_lower, sender_lower]:
        for word in family_words:
            pattern = r'\b(?:' + '|'.join(re.escape(w) for w in family_words) + r')\s+(\w+)'
            for m in re.finditer(pattern, text):
                last_name = m.group(1).lower()
                family_members = []
                for mem in members:
                    if mem.get('family_id', '') and normalize_name(mem.get('last_name', '')) == normalize_name(last_name):
                        family_members.append(mem)
                for fm in family_members:
                    mid = fm['member_id']
                    if mid not in family_matches:
                        family_matches.append(mid)
    
    if len(family_matches) == 1:
        return family_matches[0]
    
    if len(family_matches) > 1:
        sender_iban = bank_line.get('sender_iban', '').replace(' ', '').upper()
        # R-42: IBAN match
        if sender_iban:
            iban_members = [m for m in members if m.get('iban', '').replace(' ', '').upper() == sender_iban]
            if len(iban_members) == 1:
                mid = iban_members[0]['member_id']
                if mid in family_matches:
                    return mid
        
        # R-43: Name matching on sender
        sender = bank_line.get('sender', '')
        if sender:
            norm_sender = normalize_name(sender)
            words = norm_sender.split()
            best_match = None
            best_distance = 3
            for mem in members:
                if mem.get('family_id', '') and mem['member_id'] in family_matches:
                    norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
                    norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
                    for norm_name in [norm_full, norm_last_first]:
                        name_words = norm_name.split()
                        for i in range(len(name_words)):
                            for j in range(i, len(name_words)):
                                seq = ' '.join(name_words[i:j+1])
                                if len(seq.split()) == len(words):
                                    dist = _levenshtein_distance(seq, " ".join(words))
                                    if dist < best_distance:
                                        best_distance = dist
                                        best_match = mem['member_id']
            if best_match and best_distance <= 2:
                return best_match
    
    return None


def _try_iban_match(bank_line, members):
    """Try R-42 IBAN matching. Returns member_id or None."""
    sender_iban = bank_line.get('sender_iban', '').replace(' ', '').upper()
    if sender_iban:
        iban_members = [m for m in members if m.get('iban', '').replace(' ', '').upper() == sender_iban]
        if len(iban_members) == 1:
            return iban_members[0]['member_id']
    return None


def _try_name_match(bank_line, members):
    """Try R-43 name matching. Returns member_id or None."""
    sender = bank_line.get('sender', '')
    reference = bank_line.get('reference', '')
    if not sender and not reference:
        return None
    
    best_match = None
    best_distance = 3
    for text in [sender, reference]:
        norm_text = normalize_name(text)
        words = norm_text.split()
        if not words:
            continue
        for mem in members:
            norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
            norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
            for norm_name in [norm_full, norm_last_first]:
                name_words = norm_name.split()
                for i in range(len(name_words)):
                    for j in range(i, len(name_words)):
                        seq = ' '.join(name_words[i:j+1])
                        if len(seq.split()) == len(words):
                            dist = _levenshtein_distance(seq, " ".join(words))
                            if dist < best_distance:
                                best_distance = dist
                                best_match = mem['member_id']
    if best_match and best_distance <= 2:
        return best_match
    return None


def match_payment(bank_line: Dict[str, str], members: List[Dict[str, str]],
                  open_items: List[Dict[str, str]],
                  config: Dict[str, Any]) -> List[Dict[str, str]]:
    """Match a bank line to members using R-40 to R-45."""
    reference = bank_line.get('reference', '')
    sender = bank_line.get('sender', '')
    amount = float(bank_line.get('amount', 0))
    booking_id = bank_line.get('booking_id', '')
    date = bank_line.get('date', '')
    
    members_by_id = {m['member_id']: m for m in members}
    
    # R-40: Member number in reference
    member_ids = _extract_member_ids_from_reference(reference, members_by_id)
    if len(member_ids) == 1:
        return [{
            'booking_id': booking_id,
            'date': date,
            'member_id': member_ids[0],
            'rule': 'R-40',
            'amount': amount,
            'reference': reference,
            'sender': sender,
            'sender_iban': bank_line.get('sender_iban', ''),
        }]
    
    # R-45: Several member ids
    if len(member_ids) > 1:
        return [{
            'booking_id': booking_id,
            'date': date,
            'member_id': ','.join(member_ids),
            'rule': 'R-45',
            'amount': amount,
            'reference': reference,
            'sender': sender,
            'sender_iban': bank_line.get('sender_iban', ''),
        }]
    
    ref_lower = reference.lower()
    sender_lower = sender.lower()
    
    # R-41: Family matching
    family_mids = _try_family_match_all(bank_line, members, ref_lower, sender_lower, open_items)
    if family_mids:
        return [{
            'booking_id': booking_id,
            'date': date,
            'member_id': ','.join(family_mids),
            'rule': 'R-41',
            'amount': amount,
            'reference': reference,
            'sender': sender,
            'sender_iban': bank_line.get('sender_iban', ''),
        }]
    
    # R-42: IBAN match
    iban_mid = _try_iban_match(bank_line, members)
    if iban_mid:
        return [{
            'booking_id': booking_id,
            'date': date,
            'member_id': iban_mid,
            'rule': 'R-42',
            'amount': amount,
            'reference': reference,
            'sender': sender,
            'sender_iban': bank_line.get('sender_iban', ''),
        }]
    
    # R-43: Name matching
    name_mid = _try_name_match(bank_line, members)
    if name_mid:
        return [{
            'booking_id': booking_id,
            'date': date,
            'member_id': name_mid,
            'rule': 'R-43',
            'amount': amount,
            'reference': reference,
            'sender': sender,
            'sender_iban': bank_line.get('sender_iban', ''),
        }]
    
    # R-44: Unmatched
    return [{
        'booking_id': booking_id,
        'date': date,
        'amount': amount,
        'sender': sender,
        'reference': reference,
        'reason': 'no_match',
    }]


def _apply_credits_to_items(open_items: List[Dict[str, Any]],
                             credits_by_member: Dict[str, float]) -> List[Dict[str, Any]]:
    """Apply credits to open items (R-47).
    
    Credits are applied in R-30 order, spreading across items.
    Returns list of credit usage allocations.
    """
    credit_allocations = []
    for item in open_items:
        member_id = item['member_id']
        if member_id in credits_by_member and credits_by_member[member_id] > 0:
            credit_amount = credits_by_member[member_id]
            if item['amount_open'] > 0:
                actual = min(credit_amount, item['amount_open'])
                credit_allocations.append({
                    'booking_id': '',
                    'date': item.get('_credit_date', f"{item['year']}-01-01"),
                    'member_id': member_id,
                    'rule': 'R-47',
                    'item_year': item['year'],
                    'item_kind': item['kind'],
                    'amount': round_half_up(actual),
                })
                item['amount_open'] = round_half_up(item['amount_open'] - actual)
                if item['amount_open'] <= 0:
                    item['amount_open'] = 0.0
                credits_by_member[member_id] = round_half_up(credit_amount - actual)
    return open_items, credit_allocations


def _allocate_payment_to_items(open_items: List[Dict[str, Any]],
                                member_id: str, amount: float,
                                booking_id: str, date: str, rule: str,
                                year: int) -> List[Dict[str, Any]]:
    """Allocate a payment to open items for a member in R-30 order.
    
    Returns (updated_open_items, allocations, remaining_amount).
    """
    allocations = []
    remaining = amount
    for item in open_items:
        if item['member_id'] == member_id and item['amount_open'] > 0 and remaining > 0:
            actual = min(remaining, item['amount_open'])
            allocations.append({
                'booking_id': booking_id,
                'date': date,
                'member_id': member_id,
                'rule': rule,
                'item_year': item['year'],
                'item_kind': item['kind'],
                'amount': round_half_up(actual),
            })
            item['amount_open'] = round_half_up(item['amount_open'] - actual)
            if item['amount_open'] <= 0:
                item['amount_open'] = 0.0
            remaining = round_half_up(remaining - actual)
    return open_items, allocations, remaining


def allocate_payments(bank_lines: List[Dict[str, str]], open_items: List[Dict[str, str]],
                      credits_prev: List[Dict[str, str]], config: Dict[str, Any],
                      members: List[Dict[str, str]] = None) -> tuple:
    """Allocate payments to open items and handle credits/returns."""
    year = config['year']
    today = config['today']
    if members is None:
        members = []
    
    # Sort bank lines by date, then booking_id
    bank_lines = sorted(bank_lines, key=lambda x: (x.get('date', ''), x.get('booking_id', '')))
    
    all_allocations = []
    all_unmatched = []
    returned_booking_ids = set()
    returned_members = set()
    
    # Build credits lookup
    credits_by_member = defaultdict(float)
    for credit in credits_prev:
        mid = credit['member_id']
        amount = round_half_up(float(credit['amount']))
        credits_by_member[mid] += amount
    
    # R-47: Apply credits before bank lines (date 01-01 of year)
    for item in open_items:
        if '_credit_date' not in item:
            item['_credit_date'] = f"{item['year']}-01-01"
    _, credit_allocs = _apply_credits_to_items(open_items, dict(credits_by_member))
    all_allocations.extend(credit_allocs)
    
    # Process bank lines
    for bank_line in bank_lines:
        is_return = bank_line.get('_is_return', 'False') == 'True'
        reference = bank_line.get('reference', '')
        booking_id = bank_line.get('booking_id', '')
        
        if is_return:
            # R-48: Handle returns
            rvsl_match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
            if rvsl_match:
                original_bid = rvsl_match.group(1)
                original_allocs = [a for a in all_allocations
                                   if a.get('booking_id') == original_bid
                                   and a['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45')]
                if original_allocs:
                    for alloc in original_allocs:
                        mid = alloc['member_id']
                        item_year = alloc['item_year']
                        item_kind = alloc['item_kind']
                        alloc_amount = float(alloc['amount'])
                        for item in open_items:
                            if (item['member_id'] == mid and
                                item['year'] == item_year and
                                item['kind'] == item_kind):
                                item['amount_open'] = round_half_up(item['amount_open'] + alloc_amount)
                                break
                        all_allocations.remove(alloc)
                        returned_booking_ids.add(original_bid)
                        returned_members.add(mid)
                        all_allocations.append({
                            'booking_id': original_bid,
                            'date': bank_line['date'],
                            'member_id': mid,
                            'rule': 'R-48',
                            'item_year': item_year,
                            'item_kind': item_kind,
                            'amount': str(round_half_up(-alloc_amount)),
                        })
                    # Add return_fee item
                    return_fee = config.get('return_fee', 5)
                    if return_fee > 0:
                        member_ids_returned = set(a['member_id'] for a in original_allocs)
                        if member_ids_returned:
                            lowest_mid = min(member_ids_returned)
                            open_items.append({
                                'member_id': lowest_mid,
                                'year': int(bank_line['date'][:4]),
                                'kind': 'return_fee',
                                'date': bank_line['date'],
                                'amount_original': round_half_up(return_fee),
                                'amount_open': round_half_up(return_fee),
                            })
                else:
                    all_unmatched.append({
                        'booking_id': booking_id,
                        'date': bank_line.get('date', ''),
                        'amount': float(bank_line.get('amount', 0)),
                        'sender': bank_line.get('sender', ''),
                        'reference': reference,
                        'reason': 'unknown_return',
                    })
            else:
                all_unmatched.append({
                    'booking_id': booking_id,
                    'date': bank_line.get('date', ''),
                    'amount': float(bank_line.get('amount', 0)),
                    'sender': bank_line.get('sender', ''),
                    'reference': reference,
                    'reason': 'unknown_return',
                })
            continue
        
        if booking_id in returned_booking_ids:
            continue
        
        matches = match_payment(bank_line, members, open_items, config)
        
        if matches and matches[0].get('reason') == 'no_match':
            all_unmatched.append({
                'booking_id': matches[0]['booking_id'],
                'date': matches[0]['date'],
                'amount': matches[0]['amount'],
                'sender': matches[0].get('sender', ''),
                'reference': matches[0].get('reference', ''),
                'reason': 'no_match',
            })
            continue
        
        for match in matches:
            rule = match['rule']
            amount = match['amount']
            mid = match.get('member_id', '')
            bid = match['booking_id']
            date = match['date']
            
            if rule == 'R-45':
                member_ids = mid.split(',')
                remaining = amount
                for i, member_id in enumerate(member_ids):
                    if i == len(member_ids) - 1:
                        alloc_amount = round_half_up(remaining)
                    else:
                        open_amt = sum(it['amount_open'] for it in open_items
                                       if it['member_id'] == member_id and it['amount_open'] > 0)
                        alloc_amount = min(round_half_up(amount / len(member_ids)), open_amt)
                        remaining = round_half_up(remaining - alloc_amount)
                    if alloc_amount > 0:
                        if member_id not in returned_members:
                            open_items, allocs, rem = _allocate_payment_to_items(
                                open_items, member_id, alloc_amount, bid, date, rule, year)
                            all_allocations.extend(allocs)
                            remaining = rem
                        else:
                            remaining = round_half_up(remaining - alloc_amount)
                if remaining > 0:
                    all_allocations.append({
                        'booking_id': bid,
                        'date': date,
                        'member_id': member_ids[-1] if member_ids else '',
                        'rule': rule,
                        'item_year': year,
                        'item_kind': 'credit',
                        'amount': round_half_up(remaining),
                    })
            elif rule in ('R-40', 'R-42', 'R-43'):
                if amount > 0 and mid in returned_members:
                    continue
                open_items, allocs, remaining = _allocate_payment_to_items(
                    open_items, mid, amount, bid, date, rule, year)
                all_allocations.extend(allocs)
                if remaining > 0:
                    all_allocations.append({
                        'booking_id': bid,
                        'date': date,
                        'member_id': mid,
                        'rule': rule,
                        'item_year': year,
                        'item_kind': 'credit',
                        'amount': round_half_up(remaining),
                    })
            elif rule == 'R-41':
                family_mids = mid.split(',')
                if len(family_mids) > 1:
                    # Family payment: allocate to each member's open items
                    # Only consume amount for members who have open items
                    remaining = amount
                    for member_id in family_mids:
                        if member_id in returned_members:
                            continue
                        # Check if member has any open items
                        has_open = any(it['amount_open'] > 0 for it in open_items if it['member_id'] == member_id)
                        if not has_open:
                            continue
                        open_items, allocs, rem = _allocate_payment_to_items(
                            open_items, member_id, remaining, bid, date, rule, year)
                        all_allocations.extend(allocs)
                        remaining = rem
                        if remaining <= 0:
                            break
                    if remaining > 0:
                        all_allocations.append({
                            'booking_id': bid,
                            'date': date,
                            'member_id': family_mids[-1] if family_mids else '',
                            'rule': rule,
                            'item_year': year,
                            'item_kind': 'credit',
                            'amount': round_half_up(remaining),
                        })
                else:
                    if amount > 0 and mid in returned_members:
                        continue
                    open_items, allocs, remaining = _allocate_payment_to_items(
                        open_items, mid, amount, bid, date, rule, year)
                    all_allocations.extend(allocs)
                    if remaining > 0:
                        all_allocations.append({
                            'booking_id': bid,
                            'date': date,
                            'member_id': mid,
                            'rule': rule,
                            'item_year': year,
                            'item_kind': 'credit',
                            'amount': round_half_up(remaining),
                        })
    
    # R-47: Apply credits again after all bank lines (date today)
    for item in open_items:
        if '_credit_date2' not in item:
            item['_credit_date2'] = today
    _, credit_allocs2 = _apply_credits_to_items(open_items, credits_by_member)
    all_allocations.extend(credit_allocs2)
    
    # Filter open items
    open_items = [item for item in open_items if item['amount_open'] > 0]
    
    # Compute final credits
    final_credits = defaultdict(float)
    for alloc in all_allocations:
        if alloc.get('item_kind') == 'credit':
            final_credits[alloc['member_id']] += float(alloc['amount'])
    
    return all_allocations, final_credits, all_unmatched, open_items


def compute_allocations(allocations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Aggregate allocations for output."""
    groups = defaultdict(float)
    for alloc in allocations:
        key = (alloc.get('booking_id', ''), alloc.get('date', ''), alloc.get('member_id', ''),
               alloc.get('rule', ''), alloc.get('item_year', ''), alloc.get('item_kind', ''))
        groups[key] += float(alloc.get('amount', 0))
    
    result = []
    for (bid, date, mid, rule, item_year, item_kind), amount in groups.items():
        amount = round_half_up(amount)
        if amount != 0:
            result.append({
                'booking_id': bid,
                'date': date,
                'member_id': mid,
                'rule': rule,
                'item_year': item_year,
                'item_kind': item_kind,
                'amount': format_amount(amount),
            })
    
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3, 'credit': 99}
    result.sort(key=lambda x: (x['date'], x['booking_id'], x['member_id'],
                                kind_order.get(x['item_kind'], 99), x['item_year'], x['item_kind']))
    return result


def compute_credits(credits: Dict[str, float]) -> List[Dict[str, Any]]:
    """Compute final credits for output."""
    result = []
    for mid, amount in credits.items():
        amount = round_half_up(amount)
        if amount > 0:
            result.append({
                'member_id': mid,
                'amount': format_amount(amount),
            })
    result.sort(key=lambda x: x['member_id'])
    return result
