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


def _try_family_match_all(bank_line, members, ref_lower, sender_lower, open_items, raw_members=None):
    """Try R-41 family matching. Returns list of member_ids or None.

    R-41: If the reference or sender contains 'familie'/'family'/'fam' followed by
    a last name, find all members with that last name who have a family_id.
    If they all belong to the same family, return all of them.
    If they belong to different families, use R-42/R-43 to disambiguate.

    IMPORTANT: Do NOT filter by open items. The matching phase should return
    all matching family members regardless of whether they have open items.
    The allocation phase (R-46) handles the distribution.
    """
    family_words = ['familie', 'family', 'fam']
    family_matches = []
    for text in [ref_lower, sender_lower]:
        for word in family_words:
            pattern = r'\b(?:' + '|'.join(re.escape(w) for w in family_words) + r')\s+(\w+)'
            for m in re.finditer(pattern, text):
                last_name = m.group(1).lower()
                family_members = []
                # Use raw_members for last_name matching to get historical last_names
                mem_list = raw_members if raw_members else members
                for mem in mem_list:
                    if mem.get('family_id', '') and normalize_name(mem.get('last_name', '')) == normalize_name(last_name):
                        family_members.append(mem)
                for fm in family_members:
                    mid = fm['member_id']
                    if mid not in family_matches:
                        family_matches.append(mid)

    if not family_matches:
        return None

    if len(family_matches) == 1:
        # Single match - return it regardless of open items
        return family_matches

    if len(family_matches) > 1:
        # Group by family_id - prefer members, fall back to raw_members
        family_groups = {}
        for mid in family_matches:
            fid = None
            # First try to find in members (current data, may have changed family_id)
            for mem in members:
                if mem['member_id'] == mid and mem.get('family_id', ''):
                    fid = mem['family_id']
                    break
            # If not found in members, try raw_members (historical data)
            if fid is None and raw_members:
                for mem in raw_members:
                    if mem['member_id'] == mid and mem.get('family_id', ''):
                        fid = mem['family_id']
                        break
            if fid:
                if fid not in family_groups:
                    family_groups[fid] = []
                family_groups[fid].append(mid)
                continue

        if len(family_groups) == 1:
            # All members belong to the same family - return all of them
            # regardless of open items
            return family_matches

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
                                # Return ALL members of that family, regardless of open items
                                return family_groups[target_family]
                            break

        # R-43: Name matching on sender only - find exactly one member overall
        sender = bank_line.get('sender', '')
        if sender:
            norm_sender = normalize_name(sender)
            words = norm_sender.split()
            # First find ALL members matching with distance <= 2
            all_matches = []
            for mem in members:
                norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
                norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
                for norm_name in [norm_full, norm_last_first]:
                    name_words = norm_name.split()
                    for i in range(len(name_words)):
                        for j in range(i, len(name_words)):
                            seq = ' '.join(name_words[i:j+1])
                            if len(seq.split()) == len(words):
                                dist = _levenshtein_distance(seq, ' '.join(words))
                                if dist <= 2:
                                    if mem['member_id'] not in [m[0] for m in all_matches]:
                                        all_matches.append((mem['member_id'], dist))
                                    break
            # Check if exactly one member is found overall
            if len(all_matches) == 1:
                matched_mid = all_matches[0][0]
                # Check if that member belongs to one of the families
                for mem in members:
                    if mem['member_id'] == matched_mid and mem.get('family_id', ''):
                        target_family = mem['family_id']
                        if target_family in family_groups:
                            return family_groups[target_family]
                        break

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
    """Try R-43 name matching. Returns member_id or None.

    R-43: Exactly one member whose normalised "first_name last_name" or
    "last_name first_name" (as of today) has a Levenshtein distance of at
    most 2 to a sequence of the same number of consecutive words in the
    normalised reference or in the normalised sender.
    """
    sender = bank_line.get('sender', '')
    reference = bank_line.get('reference', '')
    if not sender and not reference:
        return None

    # Find all matches from sender and reference at each sequence length
    max_words = max(len(sender.split()) if sender else 0,
                    len(reference.split()) if reference else 0)
    
    for seq_len in range(max_words, 1, -1):
        sender_matches = _find_all_matches_at_seq(sender, seq_len, members)
        ref_matches = _find_all_matches_at_seq(reference, seq_len, members)
        
        # Determine which sources to consider
        sources = {}
        if sender_matches:
            sources['sender'] = sender_matches
        if ref_matches:
            sources['ref'] = ref_matches
        
        if len(sources) == 1:
            # Only one source has matches - accept if unique
            for matches in sources.values():
                if len(matches) == 1:
                    return list(matches.keys())[0]
        elif len(sources) == 2:
            # Both sources have matches
            # A match is valid only if it's the unique match from BOTH sources
            common = set(sender_matches.keys()) & set(ref_matches.keys())
            if len(common) == 1:
                mid = list(common)[0]
                # Check that no other member is matched by either source
                if len(sender_matches) == 1 and len(ref_matches) == 1:
                    return mid
    
    return None

def _find_all_matches_at_seq(text, seq_len, members):
    """Find all member matches at a given sequence length. Returns dict of member_id -> best_dist."""
    if not text:
        return {}
    norm_text = normalize_name(text)
    words = norm_text.split()
    if len(words) < seq_len:
        return {}
    
    matches = {}
    for mem in members:
        mid = mem['member_id']
        norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
        norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
        for norm_name in [norm_full, norm_last_first]:
            name_words = norm_name.split()
            for i in range(len(words)):
                ref_seq = ' '.join(words[i:i+seq_len])
                if len(ref_seq.split()) != seq_len:
                    continue
                for k in range(len(name_words) - seq_len + 1):
                    name_seq = ' '.join(name_words[k:k+seq_len])
                    dist = _levenshtein_distance(ref_seq, name_seq)
                    if dist <= 2:
                        if mid not in matches or matches[mid] > dist:
                            matches[mid] = dist
    return matches
def _find_all_matches_at_seq(text, seq_len, members):
    """Find all member matches at a given sequence length. Returns dict of member_id -> best_dist."""
    if not text:
        return {}
    norm_text = normalize_name(text)
    words = norm_text.split()
    if len(words) < seq_len:
        return {}
    
    matches = {}
    for mem in members:
        mid = mem['member_id']
        norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
        norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
        for norm_name in [norm_full, norm_last_first]:
            name_words = norm_name.split()
            for i in range(len(words)):
                ref_seq = ' '.join(words[i:i+seq_len])
                if len(ref_seq.split()) != seq_len:
                    continue
                for k in range(len(name_words) - seq_len + 1):
                    name_seq = ' '.join(name_words[k:k+seq_len])
                    dist = _levenshtein_distance(ref_seq, name_seq)
                    if dist <= 2:
                        if mid not in matches or matches[mid] > dist:
                            matches[mid] = dist
    return matches
def _find_all_matches_at_seq(text, seq_len, members):
    """Find all member matches at a given sequence length. Returns dict of member_id -> best_dist."""
    if not text:
        return {}
    norm_text = normalize_name(text)
    words = norm_text.split()
    if len(words) < seq_len:
        return {}
    
    matches = {}
    for mem in members:
        mid = mem['member_id']
        norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
        norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
        for norm_name in [norm_full, norm_last_first]:
            name_words = norm_name.split()
            for i in range(len(words)):
                ref_seq = ' '.join(words[i:i+seq_len])
                if len(ref_seq.split()) != seq_len:
                    continue
                for k in range(len(name_words) - seq_len + 1):
                    name_seq = ' '.join(name_words[k:k+seq_len])
                    dist = _levenshtein_distance(ref_seq, name_seq)
                    if dist <= 2:
                        if mid not in matches or matches[mid] > dist:
                            matches[mid] = dist
    return matches
def _find_unique_matches_at_seq(text, seq_len, members):
    """Find unique member matches at a given sequence length."""
    if not text:
        return None
    norm_text = normalize_name(text)
    words = norm_text.split()
    if len(words) < seq_len:
        return None
    
    unique_matches = {}
    for mem in members:
        mid = mem['member_id']
        norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
        norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
        for norm_name in [norm_full, norm_last_first]:
            name_words = norm_name.split()
            for i in range(len(words)):
                ref_seq = ' '.join(words[i:i+seq_len])
                if len(ref_seq.split()) != seq_len:
                    continue
                for k in range(len(name_words) - seq_len + 1):
                    name_seq = ' '.join(name_words[k:k+seq_len])
                    dist = _levenshtein_distance(ref_seq, name_seq)
                    if dist <= 2:
                        if mid not in unique_matches or unique_matches[mid] > dist:
                            unique_matches[mid] = dist
    
    if len(unique_matches) == 1:
        return list(unique_matches.keys())[0]
    return None
def _find_unique_matches_at_seq(text, seq_len, members):
    """Find unique member matches at a given sequence length."""
    if not text:
        return None
    norm_text = normalize_name(text)
    words = norm_text.split()
    if len(words) < seq_len:
        return None
    
    unique_matches = {}
    for mem in members:
        mid = mem['member_id']
        norm_full = normalize_name(mem.get('first_name', '') + ' ' + mem.get('last_name', ''))
        norm_last_first = normalize_name(mem.get('last_name', '') + ' ' + mem.get('first_name', ''))
        for norm_name in [norm_full, norm_last_first]:
            name_words = norm_name.split()
            for i in range(len(words)):
                ref_seq = ' '.join(words[i:i+seq_len])
                if len(ref_seq.split()) != seq_len:
                    continue
                for k in range(len(name_words) - seq_len + 1):
                    name_seq = ' '.join(name_words[k:k+seq_len])
                    dist = _levenshtein_distance(ref_seq, name_seq)
                    if dist <= 2:
                        if mid not in unique_matches or unique_matches[mid] > dist:
                            unique_matches[mid] = dist
    
    if len(unique_matches) == 1:
        return list(unique_matches.keys())[0]
    return None
def match_payment(bank_line: Dict[str, str], members: List[Dict[str, str]],
                  open_items: List[Dict[str, str]],
                  config: Dict[str, Any],
                  raw_members: List[Dict[str, str]] = None) -> List[Dict[str, str]]:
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
    family_mids = _try_family_match_all(bank_line, members, ref_lower, sender_lower, open_items, raw_members)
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
                      members: List[Dict[str, str]] = None, raw_members: List[Dict[str, str]] = None) -> tuple:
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
    _, credit_allocs = _apply_credits_to_items(open_items, credits_by_member)
    all_allocations.extend(credit_allocs)

    # Process bank lines
    for bank_line in bank_lines:
        is_return = bank_line.get('_is_return', 'False') == 'True'
        reference = bank_line.get('reference', '')
        booking_id = bank_line.get('booking_id', '')

        # R-48: Handle returns (from CAMT _is_return flag or RETURN pattern in reference)
        rvsl_match = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
        is_return_ref = rvsl_match is not None
        if is_return or is_return_ref:
            if rvsl_match:
                original_bid = rvsl_match.group(1)
                original_allocs = [a for a in all_allocations
                                   if a.get('booking_id') == original_bid
                                   and a['rule'] in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45')]
                if original_allocs:
                    for alloc in original_allocs:
                        # For R-41/R-45, member_id may be comma-separated
                        for mid in alloc['member_id'].split(','):
                            mid = mid.strip()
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
                        # Collect all individual member IDs from allocations
                        # For R-41/R-45, member_id may be comma-separated
                        all_member_ids = set()
                        for a in original_allocs:
                            for a_mid in a['member_id'].split(','):
                                all_member_ids.add(a_mid.strip())
                        if all_member_ids:
                            lowest_mid = min(all_member_ids)
                            open_items.append({
                                'member_id': lowest_mid,
                                'year': int(bank_line['date'][:4]),
                                'kind': 'return_fee',
                                'date': bank_line['date'],
                                'amount_original': round_half_up(return_fee),
                                'amount_open': round_half_up(return_fee),
                            })
                else:
                    # Return refers to an unmatched payment - no allocations exist.
                    # Per R-48: reverse the booking without fee. Since there are no
                    # allocations to reverse, we just skip it (no fee, no unmatched).
                    returned_booking_ids.add(original_bid)
            else:
                all_unmatched.append({
                    'booking_id': booking_id,
                    'date': bank_line.get('date', ''),
                    'amount': format_amount(float(bank_line.get('amount', 0))),
                    'sender': bank_line.get('sender', ''),
                    'reference': reference,
                    'reason': 'unknown_return',
                })
            continue

        if booking_id in returned_booking_ids:
            continue

        matches = match_payment(bank_line, members, open_items, config, raw_members)

        if matches and matches[0].get('reason') == 'no_match':
            all_unmatched.append({
                'booking_id': matches[0]['booking_id'],
                'date': matches[0]['date'],
                'amount': format_amount(float(matches[0].get('amount', 0))),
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
                # R-45: Multiple member IDs in reference
                # Allocate proportionally, last member gets remainder as credit
                member_ids = mid.split(',')
                remaining = amount
                # Calculate each member's open amount
                member_open = {}
                total_open = 0
                for mid_val in member_ids:
                    open_amt = 0
                    for it in open_items:
                        if it['member_id'] == mid_val:
                            open_amt += it['amount_open']
                    member_open[mid_val] = open_amt
                    total_open += open_amt

                # Process each member in order
                for i_member, member_id in enumerate(member_ids):
                    is_last = (i_member == len(member_ids) - 1)
                    open_amt = member_open.get(member_id, 0)

                    if is_last:
                        # Last member: get all remaining
                        alloc_amount = round_half_up(remaining)
                    else:
                        # Proportional allocation
                        if total_open > 0:
                            alloc_amount = round_half_up(amount * open_amt / total_open)
                        else:
                            alloc_amount = 0

                    if alloc_amount > 0:
                        if member_id not in returned_members:
                            # Cap allocation at open amount for non-last members
                            effective_alloc = alloc_amount
                            if not is_last:
                                effective_alloc = min(alloc_amount, open_amt)
                            open_items, allocs, rem = _allocate_payment_to_items(
                                open_items, member_id, effective_alloc, bid, date, rule, year
                            )
                            all_allocations.extend(allocs)
                            if is_last:
                                # For last member, credit is what _allocate_payment_to_items didn't use
                                if rem > 0:
                                    all_allocations.append({
                                        'booking_id': bid,
                                        'date': date,
                                        'member_id': member_id,
                                        'rule': rule,
                                        'item_year': year,
                                        'item_kind': 'credit',
                                        'amount': round_half_up(rem),
                                    })
                            # Reduce remaining by the effective allocation
                            remaining = round_half_up(remaining - effective_alloc)
                        else:
                            remaining = round_half_up(remaining - alloc_amount)
                    elif not is_last:
                        # Non-last member with 0 allocation - reduce remaining
                        remaining = round_half_up(remaining - alloc_amount)

            elif rule == 'R-41':
                family_mids = mid.split(',')

                if len(family_mids) > 1:
                    # Family payment: allocate to each member's open items
                    # Process members in member_id order (R-46)
                    remaining = amount
                    for member_id in sorted(family_mids):
                        if member_id in returned_members:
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
                            'member_id': sorted(family_mids)[0],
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
            elif rule in ('R-40', 'R-42', 'R-43'):
                # Single member match (R-40, R-42, R-43)
                if mid in returned_members:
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
    # Also include unapplied credits from credits_prev
    for member_id, credit_amount in credits_by_member.items():
        if credit_amount > 0:
            final_credits[member_id] += credit_amount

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
                                x['item_year'], kind_order.get(x['item_kind'], 99), x['item_kind']))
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
