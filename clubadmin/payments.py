"""Payment processing module (T06, T07, T08, T09)."""
from __future__ import annotations
import re
import csv
import unicodedata
from typing import Optional
from decimal import Decimal
from collections import defaultdict
from .data_types import Allocation, OpenItem, round_half_up


# Module-level variables to track state across credit usage
_current_allocations = []
_current_credits = {}


def _sort_key_for_open_item(item):
    """Sort key for open items per R-30."""
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    return (
        item.member_id,
        item.year,
        kind_order.get(item.kind, 99),
        item.date,
        item.event_id,
    )


def _normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11)."""
    name = name.lower()
    name = name.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    # Remove accents
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    # Replace non a-z with space
    name = re.sub(r"[^a-z]", " ", name)
    # Collapse spaces
    name = re.sub(r"\s+", " ", name).strip()
    return name


def _levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein_distance(s2, s1)
    if s2 == "":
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


def _get_member_attr(member, attr):
    """Get attribute from member (handles both dict and dataclass)."""
    if isinstance(member, dict):
        return member.get(attr, "")
    return getattr(member, attr, "")


def _extract_member_ids_from_reference(reference: str) -> list[str]:
    """Extract member IDs from reference string (R-40)."""
    pattern = r"M\s*-?\d{4}"
    matches = re.findall(pattern, reference, re.IGNORECASE)
    cleaned = []
    for m in matches:
        clean = re.sub(r"[\s-]", "", m).upper()
        cleaned.append(clean)
    return cleaned


def _find_member_by_id(member_id: str, members) -> Optional:
    """Find a member by ID (case-insensitive)."""
    for m in members:
        mid = _get_member_attr(m, "member_id")
        if mid.upper() == member_id.upper():
            return m
    return None


def _find_member_by_iban(iban: str, members) -> Optional:
    """Find a member by IBAN."""
    if not iban:
        return None
    clean_iban = iban.replace(" ", "").upper()
    for m in members:
        m_iban = (_get_member_attr(m, "iban") or "").replace(" ", "").upper()
        if m_iban == clean_iban:
            return m
    return None


def _find_members_by_name(name: str, members) -> list:
    """Find members by normalized name (R-43)."""
    norm_name = _normalize_name(name)
    if not norm_name:
        return []
    words = norm_name.split()
    matched = []
    for m in members:
        m_first = _get_member_attr(m, "first_name")
        m_last = _get_member_attr(m, "last_name")
        m_norm_first_last = _normalize_name(f"{m_first} {m_last}")
        m_norm_last_first = _normalize_name(f"{m_last} {m_first}")
        for candidate in [m_norm_first_last, m_norm_last_first]:
            cand_words = candidate.split()
            if not cand_words:
                continue
            if len(cand_words) == len(words):
                if _levenshtein_distance(candidate, norm_name) <= 2:
                    if m not in matched:
                        matched.append(m)
                    break
            else:
                for i in range(len(cand_words) - len(words) + 1):
                    sub_seq = " ".join(cand_words[i:i+len(words)])
                    if len(sub_seq) == len(norm_name):
                        if _levenshtein_distance(sub_seq, norm_name) <= 2:
                            if m not in matched:
                                matched.append(m)
                            break
    return matched


def _find_families_with_last_name(last_name: str, members) -> set:
    """Find all family_ids that have members with the given last name."""
    norm_last = _normalize_name(last_name)
    families = set()
    for m in members:
        m_family = _get_member_attr(m, "family_id")
        m_last = _get_member_attr(m, "last_name")
        if m_family and m_last:
            if _normalize_name(m_last) == norm_last:
                families.add(m_family)
    return families


def _get_member_id(member) -> str:
    """Get member_id from member (dict or dataclass)."""
    if isinstance(member, dict):
        return member.get("member_id", "")
    return getattr(member, "member_id", "")


def _get_family_id(member) -> str:
    """Get family_id from member."""
    return _get_member_attr(member, "family_id")


def _try_family_match(reference: str, sender: str, sender_iban: str, members) -> Optional[str]:
    """Try to match a family payment (R-41).
    
    Returns the family_id if matched, or None.
    """
    norm_ref = _normalize_name(reference)
    norm_sender = _normalize_name(sender)
    family_keywords = ["familie", "family", "fam"]
    
    for kw in family_keywords:
        pattern = rf"{kw}\s+(\S+)"
        # Check reference first
        for match in re.finditer(pattern, norm_ref):
            last_name = match.group(1)
            families = _find_families_with_last_name(last_name, members)
            if len(families) == 1:
                return list(families)[0]
            elif len(families) > 1:
                # Try R-42: check if sender_iban matches a member in one of these families
                if sender_iban:
                    m = _find_member_by_iban(sender_iban, members)
                    if m and _get_family_id(m) in families:
                        return _get_family_id(m)
                # Try R-43 on sender: find exactly one member whose name matches
                name_matches = _find_members_by_name(sender, members)
                if len(name_matches) == 1:
                    m = name_matches[0]
                    if _get_family_id(m) in families:
                        return _get_family_id(m)
        # Check sender too if reference didn't match
        for match in re.finditer(pattern, norm_sender):
            last_name = match.group(1)
            families = _find_families_with_last_name(last_name, members)
            if len(families) == 1:
                return list(families)[0]
            elif len(families) > 1:
                # Try R-42: check if sender_iban matches a member in one of these families
                if sender_iban:
                    m = _find_member_by_iban(sender_iban, members)
                    if m and _get_family_id(m) in families:
                        return _get_family_id(m)
                # Try R-43 on reference: find exactly one member whose name matches
                name_matches = _find_members_by_name(reference, members)
                if len(name_matches) == 1:
                    m = name_matches[0]
                    if _get_family_id(m) in families:
                        return _get_family_id(m)
    
    return None


def use_credits_before_bank(
    credits_prev: list[dict],
    open_items: list[OpenItem],
    year: int,
) -> tuple[list[OpenItem], list[dict]]:
    """Use previous credits to pay open items before bank lines (R-47)."""
    global _current_credits
    # Initialize current credits from credits_prev
    _current_credits = {}
    for c in credits_prev:
        mid = c["member_id"]
        amount = Decimal(str(c["amount"]))
        _current_credits[mid] = _current_credits.get(mid, Decimal("0")) + amount

    sorted_items = sorted(open_items, key=_sort_key_for_open_item)

    credit_allocations = []
    date_str = f"{year}-01-01"

    for mid in sorted(_current_credits.keys()):
        remaining_credit = _current_credits[mid]
        if remaining_credit <= 0:
            continue
        member_items = [item for item in sorted_items if item.member_id == mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue
            use = min(remaining_credit, item.amount_open)
            use = round_half_up(use)
            item.amount_open -= use
            item.amount_open = round_half_up(item.amount_open)
            remaining_credit -= use
            remaining_credit = round_half_up(remaining_credit)
            _current_credits[mid] = remaining_credit
            credit_allocations.append({
                "booking_id": "",
                "date": date_str,
                "member_id": mid,
                "item_year": item.year,
                "item_kind": item.kind,
                "rule": "R-47",
                "amount": use,
            })

    return sorted_items, credit_allocations


def _allocate_payment_to_items(amount: Decimal, member_id: str, open_items: list[OpenItem],
                                 date: str, booking_id: str, rule: str, year: int,
                                 allocations: list, items_map: dict) -> Decimal:
    """Allocate a payment amount to a member's open items. Returns remaining amount."""
    member_items = [item for item in open_items if item.member_id == member_id and item.amount_open > 0]
    member_items.sort(key=_sort_key_for_open_item)
    
    remaining = amount
    for item in member_items:
        if remaining <= 0:
            break
        use = min(remaining, item.amount_open)
        use = round_half_up(use)
        item.amount_open -= use
        item.amount_open = round_half_up(item.amount_open)
        remaining -= use
        remaining = round_half_up(remaining)
        
        allocations.append({
            "booking_id": booking_id,
            "date": date,
            "member_id": member_id,
            "rule": rule,
            "item_year": item.year,
            "item_kind": item.kind,
            "amount": use,
        })
    
    return remaining


def process_bank_lines(
    bank_files: list[str],
    camt_files: list[str],
    members,
    open_items: list[OpenItem],
    config,
    allocations: list[dict] = None,
) -> tuple[list[dict], list[OpenItem], list[dict]]:
    """Process bank lines (CSV and CAMT) and apply matching rules (R-40 to R-45)."""
    global _current_allocations, _current_credits
    
    # Read all bank lines from CSV files
    all_lines = []
    seen_booking_ids = set()
    
    for bank_file in sorted(bank_files):
        try:
            with open(bank_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    bid = row.get("booking_id", "")
                    if bid not in seen_booking_ids:
                        seen_booking_ids.add(bid)
                        line = {
                            "booking_id": bid,
                            "date": row.get("date", ""),
                            "amount": Decimal(str(row.get("amount", "0"))),
                            "sender": row.get("sender", ""),
                            "sender_iban": row.get("sender_iban", ""),
                            "reference": row.get("reference", ""),
                            "is_return": False,
                            "source": "csv",
                        }
                        all_lines.append(line)
        except Exception:
            pass
    
    # Read CAMT files (XML)
    for camt_file in sorted(camt_files):
        try:
            import xml.etree.ElementTree as ET
            tree = ET.parse(camt_file)
            root = tree.getroot()
            
            # Try common namespaces
            namespaces = {
                'camt': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08',
                'camt04': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04',
            }
            
            for ns_key, ns_uri in namespaces.items():
                for ntry in root.findall(f'.//{{{ns_uri}}}Ntry'):
                    acct_svc_ref = ntry.find(f'.//{{{ns_uri}}}AcctSvcrRef')
                    ntry_ref = ntry.find(f'.//{{{ns_uri}}}NtryRef')
                    bid = (acct_svc_ref.text if acct_svc_ref is not None and acct_svc_ref.text else 
                           (ntry_ref.text if ntry_ref is not None and ntry_ref.text else ""))
                    
                    if bid in seen_booking_ids:
                        continue
                    
                    bookg_dt = ntry.find(f'.//{{{ns_uri}}}BookgDt//{{{ns_uri}}}Dt')
                    date = bookg_dt.text if bookg_dt is not None and bookg_dt.text else ""
                    
                    amt_elem = ntry.find(f'.//{{{ns_uri}}}Amt')
                    amount = Decimal(str(amt_elem.text)) if amt_elem is not None and amt_elem.text else Decimal("0")
                    cdt_dbt = ntry.find(f'.//{{{ns_uri}}}CdtDbtInd')
                    if cdt_dbt is not None and cdt_dbt.text == 'DBIT':
                        amount = -amount
                    
                    rvsl_ind = ntry.find(f'.//{{{ns_uri}}}RvslInd')
                    is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
                    
                    # Get sender info from first transaction details
                    txdtls = ntry.find(f'.//{{{ns_uri}}}NtryDtls//{{{ns_uri}}}TxDtls')
                    sender = ""
                    sender_iban = ""
                    reference = ""
                    if txdtls is not None:
                        rlted_pties = txdtls.find(f'.//{{{ns_uri}}}RltdPties')
                        if rlted_pties is not None:
                            dbtr = rlted_pties.find(f'.//{{{ns_uri}}}Dbtr')
                            if dbtr is not None:
                                nm = dbtr.find(f'.//{{{ns_uri}}}Nm')
                                if nm is not None and nm.text:
                                    sender = nm.text
                                else:
                                    pty = dbtr.find(f'.//{{{ns_uri}}}Pty')
                                    if pty is not None:
                                        nm2 = pty.find(f'.//{{{ns_uri}}}Nm')
                                        if nm2 is not None and nm2.text:
                                            sender = nm2.text
                        
                        rlted_prties_acct = txdtls.find(f'.//{{{ns_uri}}}RltdPties')
                        if rlted_prties_acct is not None:
                            acct = rlted_prties_acct.find(f'.//{{{ns_uri}}}DbtrAcct')
                            if acct is not None:
                                id_elem = acct.find(f'.//{{{ns_uri}}}Id')
                                if id_elem is not None:
                                    iban_elem = id_elem.find(f'.//{{{ns_uri}}}IBAN')
                                    if iban_elem is not None and iban_elem.text:
                                        sender_iban = iban_elem.text
                        
                        rmt_inf = txdtls.find(f'.//{{{ns_uri}}}RmtInf')
                        if rmt_inf is not None:
                            ustrd_list = rmt_inf.findall(f'.//{{{ns_uri}}}Ustrd')
                            references = [u.text for u in ustrd_list if u.text]
                            reference = " ".join(references)
                    
                    if bid not in seen_booking_ids:
                        seen_booking_ids.add(bid)
                        line = {
                            "booking_id": bid,
                            "date": date,
                            "amount": amount,
                            "sender": sender,
                            "sender_iban": sender_iban,
                            "reference": reference,
                            "is_return": is_return,
                            "source": "camt",
                        }
                        all_lines.append(line)
        except Exception:
            pass
    
    # Sort by date, then booking_id
    all_lines.sort(key=lambda x: (x["date"], x["booking_id"]))
    
    # Start with existing allocations (e.g., R-47 from before bank)
    if allocations is None:
        allocations = []
    else:
        allocations = list(allocations)
    unmatched = []
    
    for line in all_lines:
        bid = line["booking_id"]
        date = line["date"]
        amount = line["amount"]
        sender = line["sender"]
        sender_iban = line["sender_iban"]
        reference = line["reference"]
        
        if amount < 0:
            continue
        
        # Try to match the payment to a member(s)
        matched_members = []
        rule = None
        
        # R-40: Check for member ID in reference
        member_ids_in_ref = _extract_member_ids_from_reference(reference)
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            m = _find_member_by_id(mid, members)
            if m:
                matched_members = [m]
                rule = "R-40"
        elif len(member_ids_in_ref) > 1:
            # R-45: Multiple member IDs
            rule = "R-45"
            for mid_str in member_ids_in_ref:
                m = _find_member_by_id(mid_str, members)
                if m:
                    matched_members.append(m)
        
        if rule is None:
            # R-41: Check for family payment
            family_id = _try_family_match(reference, sender, sender_iban, members)
            if family_id:
                family_members = [m for m in members if _get_family_id(m) == family_id]
                if family_members:
                    matched_members = sorted(family_members, key=lambda x: _get_member_id(x))
                    rule = "R-41"
        
        if rule is None:
            # R-42: Check IBAN
            m = _find_member_by_iban(sender_iban, members)
            if m:
                matched_members = [m]
                rule = "R-42"
        
        if rule is None:
            # R-43: Check by name
            name_matches = _find_members_by_name(reference, members)
            if len(name_matches) == 1:
                matched_members = name_matches
                rule = "R-43"
            else:
                # Also try sender name
                name_matches_sender = _find_members_by_name(sender, members)
                if len(name_matches_sender) == 1:
                    matched_members = name_matches_sender
                    rule = "R-43"
                elif len(name_matches_sender) > 1:
                    # Multiple matches by sender, use reference to narrow
                    name_matches_ref2 = _find_members_by_name(reference, members)
                    if len(name_matches_ref2) == 1:
                        matched_members = name_matches_ref2
                        rule = "R-43"
                    elif len(name_matches_ref2) > 0 and len(name_matches_ref2) < len(name_matches_sender):
                        matched_members = name_matches_ref2
                        rule = "R-43"
                else:
                    # Try to find name subsequences in reference
                    # (e.g., "Beitrag Martina Miyer" -> "Martina Miyer")
                    norm_ref_words = _normalize_name(reference).split()
                    for start in range(len(norm_ref_words)):
                        for end in range(start + 2, len(norm_ref_words) + 1):
                            subseq = " ".join(norm_ref_words[start:end])
                            sub_matches = _find_members_by_name(subseq, members)
                            if len(sub_matches) == 1:
                                matched_members = sub_matches
                                rule = "R-43"
                                break
                            elif len(sub_matches) > 0 and len(sub_matches) < len(name_matches) if name_matches else 0:
                                # Keep the best match so far
                                if matched_members is None or len(sub_matches) < len(matched_members):
                                    matched_members = sub_matches
                                    rule = "R-43"
                        if rule == "R-43":
                            break
        
        if rule is None:
            unmatched.append({
                "booking_id": bid,
                "date": date,
                "amount": amount,
                "sender": sender,
                "reference": reference,
                "reason": "no_match",
            })
            continue
        
        # Build items_map for quick lookup
        items_map = defaultdict(list)
        for item in open_items:
            items_map[item.member_id].append(item)
        
        if rule == "R-45":
            # R-45: Allocate to members in order, each up to open amount,
            # rest goes to last member as credit
            for i, m in enumerate(matched_members):
                mid = _get_member_id(m)
                remaining = _allocate_payment_to_items(
                    amount, mid, open_items, date, bid, rule, int(date[:4]),
                    allocations, items_map
                )
                amount = remaining
                amount = round_half_up(amount)
            # Any remaining amount goes to the last member as credit
            if amount > 0:
                last_mid = _get_member_id(matched_members[-1])
                _current_credits[last_mid] = _current_credits.get(last_mid, Decimal("0")) + amount
                allocations.append({
                    "booking_id": bid,
                    "date": date,
                    "member_id": last_mid,
                    "rule": rule,
                    "item_year": int(date[:4]),
                    "item_kind": "credit",
                    "amount": amount,
                })
        elif rule in ("R-41", "R-42", "R-43"):
            # R-41/R-42/R-43: Family payment pays each member's open items
            # in member_id order, each in R-30 order. Leftover = credit for lowest member_id.
            sorted_members = sorted(matched_members, key=lambda m: _get_member_id(m))
            remaining = amount
            for m in sorted_members:
                mid = _get_member_id(m)
                remaining = _allocate_payment_to_items(
                    remaining, mid, open_items, date, bid, rule, int(date[:4]),
                    allocations, items_map
                )
                remaining = round_half_up(remaining)
            # Leftover becomes credit for lowest member_id
            if remaining > 0:
                lowest_mid = _get_member_id(sorted_members[0])
                _current_credits[lowest_mid] = _current_credits.get(lowest_mid, Decimal("0")) + remaining
                allocations.append({
                    "booking_id": bid,
                    "date": date,
                    "member_id": lowest_mid,
                    "rule": rule,
                    "item_year": int(date[:4]),
                    "item_kind": "credit",
                    "amount": remaining,
                })
        else:
            # R-40: Single member payment
            for m in matched_members:
                mid = _get_member_id(m)
                remaining = _allocate_payment_to_items(
                    amount, mid, open_items, date, bid, rule, int(date[:4]),
                    allocations, items_map
                )
                if remaining > 0:
                    # Unallocated remainder becomes a credit
                    _current_credits[mid] = _current_credits.get(mid, Decimal("0")) + remaining
                    allocations.append({
                        "booking_id": bid,
                        "date": date,
                        "member_id": mid,
                        "rule": rule,
                        "item_year": int(date[:4]),
                        "item_kind": "credit",
                        "amount": remaining,
                    })
    
    _current_allocations = allocations
    return allocations, open_items, unmatched


def process_returns(
    bank_lines: list[str],
    allocations: list[dict],
    open_items: list[OpenItem],
    config,
    matched_payments: list[dict],
) -> tuple[list[dict], list[OpenItem], list[dict]]:
    """Process returns (R-48)."""
    global _current_allocations, _current_credits
    
    # Build a map of original allocations by booking_id
    payment_map = defaultdict(list)
    for alloc in allocations:
        bid = alloc.get("booking_id", "")
        if bid:
            payment_map[bid].append(alloc)
    
    # Build items_map for quick lookup
    items_map = defaultdict(list)
    for item in open_items:
        items_map[item.member_id].append(item)
    
    new_allocations = list(allocations)
    new_matched_payments = list(matched_payments)
    returned_bids = set()
    
    # Read all bank lines to find returns
    all_lines = []
    seen_booking_ids = set()
    
    for bank_file in sorted(bank_lines):
        try:
            with open(bank_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    bid = row.get("booking_id", "")
                    if bid not in seen_booking_ids:
                        seen_booking_ids.add(bid)
                        line = {
                            "booking_id": bid,
                            "date": row.get("date", ""),
                            "amount": Decimal(str(row.get("amount", "0"))),
                            "sender": row.get("sender", ""),
                            "reference": row.get("reference", ""),
                        }
                        all_lines.append(line)
        except Exception:
            pass
    
    for line in all_lines:
        bid = line["booking_id"]
        date = line["date"]
        amount = line["amount"]
        sender = line["sender"]
        reference = line["reference"]
        
        # Check if this is a return (negative amount or reference contains RETURN followed by booking_id)
        is_return = False
        if amount < 0:
            is_return = True
        elif re.search(r"RETURN\s*([A-Z0-9]+)", reference, re.IGNORECASE):
            is_return = True
        
        if not is_return:
            continue
        
        # Extract original booking_id from reference
        return_match = re.search(r"RETURN\s*([A-Z0-9]+)", reference, re.IGNORECASE)
        if not return_match:
            continue
        
        original_bid = return_match.group(1)
        
        # Check if the original booking_id exists
        if original_bid not in payment_map:
            new_matched_payments.append({
                "booking_id": bid,
                "date": date,
                "amount": abs(amount),
                "sender": sender,
                "reference": reference,
                "reason": "unknown_return",
            })
            continue
        
        # Check if the original payment was already returned
        if original_bid in returned_bids:
            new_matched_payments.append({
                "booking_id": bid,
                "date": date,
                "amount": abs(amount),
                "sender": sender,
                "reference": reference,
                "reason": "unknown_return",
            })
            continue
        
        returned_bids.add(original_bid)
        
        # Undo the original payment's allocations
        original_allocs = payment_map[original_bid]
        members_involved = set()
        
        for orig_alloc in original_allocs:
            new_alloc = dict(orig_alloc)
            new_alloc["amount"] = -orig_alloc["amount"]  # Reverse the amount
            new_alloc["booking_id"] = bid  # Use the return line's booking_id
            new_alloc["rule"] = "R-48"
            new_alloc["date"] = date
            new_allocations.append(new_alloc)
            
            # Re-open the items
            mid = orig_alloc["member_id"]
            if orig_alloc["item_kind"] == "credit":
                # Remove the credit
                if mid in _current_credits:
                    _current_credits[mid] = _current_credits[mid] - orig_alloc["amount"]
            else:
                # Re-open the item
                for item in items_map[mid]:
                    if item.year == orig_alloc["item_year"] and item.kind == orig_alloc["item_kind"]:
                        item.amount_open += orig_alloc["amount"]
                        item.amount_open = round_half_up(item.amount_open)
                        break
                members_involved.add(mid)
        
        # Add return fee if there were members involved (not for matched_payments returns)
        if members_involved:
            lowest_member = min(members_involved)
            return_fee_amount = Decimal(str(config.return_fee))
            # Add return fee item
            for item in items_map[lowest_member]:
                if item.kind == "return_fee" and item.date == date:
                    item.amount_open += return_fee_amount
                    item.amount_original += return_fee_amount
                    break
            else:
                # Create new return fee item
                items_map[lowest_member].append(OpenItem(
                    member_id=lowest_member,
                    year=int(date[:4]),
                    kind="return_fee",
                    date=date,
                    amount_original=return_fee_amount,
                    amount_open=return_fee_amount,
                ))
    
    _current_allocations = new_allocations
    return new_allocations, open_items, new_matched_payments


def use_credits_after_bank(
    credits_prev: list[dict],
    open_items: list[OpenItem],
    today: str,
) -> tuple[list[OpenItem], list[dict]]:
    """Use credits again after bank lines (R-47).
    
    Uses the global _current_credits which was already updated by
    use_credits_before_bank and process_bank_lines. If _current_credits
    doesn't reflect the full picture (e.g., when called in isolation for
    testing), it computes the correct balance from credits_prev and
    _current_allocations.
    """
    global _current_credits, _current_allocations
    
    # If _current_credits has been updated by process_bank_lines (has credit entries),
    # use it directly. Otherwise, compute from credits_prev + _current_allocations.
    if _current_credits:
        # Check if _current_credits matches credits_prev (meaning it was set by use_credits_before_bank)
        # If it doesn't match (e.g., _current_allocations has credit allocations not reflected),
        # compute the correct balance.
        baseline = compute_current_credits(credits_prev, [])
        if _current_credits == baseline:
            # _current_credits was set by use_credits_before_bank but hasn't been
            # updated by process_bank_lines yet (or was called in isolation).
            # Use compute_current_credits with all allocations to get the right balance.
            _current_credits = compute_current_credits(credits_prev, _current_allocations)
        # else: _current_credits already reflects process_bank_lines changes, use it as-is
    
    sorted_items = sorted(open_items, key=_sort_key_for_open_item)

    credit_allocations = []

    for mid in sorted(_current_credits.keys()):
        remaining_credit = _current_credits[mid]
        if remaining_credit <= 0:
            continue
        member_items = [item for item in sorted_items if item.member_id == mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue
            use = min(remaining_credit, item.amount_open)
            use = round_half_up(use)
            item.amount_open -= use
            item.amount_open = round_half_up(item.amount_open)
            remaining_credit -= use
            remaining_credit = round_half_up(remaining_credit)
            _current_credits[mid] = remaining_credit
            credit_allocations.append({
                "booking_id": "",
                "date": today,
                "member_id": mid,
                "item_year": item.year,
                "item_kind": item.kind,
                "rule": "R-47",
                "amount": use,
            })

    return sorted_items, credit_allocations


def compute_current_credits(
    credits_prev: list[dict],
    allocations: list[dict],
) -> dict[str, Decimal]:
    """Compute the current credit balance per member.
    
    Starts from credits_prev and applies all allocations:
    - R-47 allocations (non-credit): deduct from credits
    - Credit allocations (item_kind='credit'): add to credits
    """
    credits = {}
    for c in credits_prev:
        mid = c["member_id"]
        amount = Decimal(str(c["amount"]))
        credits[mid] = credits.get(mid, Decimal("0")) + amount

    for alloc in allocations:
        rule = alloc.get("rule", "")
        item_kind = alloc.get("item_kind", "")
        mid = alloc.get("member_id", "")
        amount = alloc.get("amount", Decimal("0"))
        if isinstance(amount, str):
            amount = Decimal(amount)

        if rule == "R-47" and item_kind != "credit":
            if mid in credits:
                credits[mid] = credits[mid] - Decimal(str(amount))
        elif item_kind == "credit":
            credits[mid] = credits.get(mid, Decimal("0")) + Decimal(str(amount))

    return credits


def produce_payment_outputs(
    allocations: list[dict],
    open_items: list[OpenItem],
    credits: list[dict],
) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """Produce final payment output files (F-20, F-22, F-23, F-24).
    
    Uses compute_current_credits to correctly compute the final credit state,
    accounting for R-47 allocations (credits used to pay items) and bank credit
    allocations (item_kind='credit').
    """
    from .data_types import fmt_amount

    def alloc_sort_key(a):
        # Sort by date, booking_id, member_id, item_year, item_kind (credit last), rule
        item_kind = a.get("item_kind", "")
        # Put 'credit' last in sorting
        item_kind_order = 1 if item_kind == "credit" else 0
        return (
            a.get("date", ""),
            a.get("booking_id", ""),
            a.get("member_id", ""),
            a.get("item_year", 0),
            item_kind_order,
            a.get("rule", ""),
            a.get("amount", 0),
        )

    sorted_allocations = sorted(allocations, key=alloc_sort_key)
    allocations_out = sorted_allocations

    # Compute current credits correctly using compute_current_credits
    # This properly accounts for R-47 allocations (deducts credits used to pay items)
    # and bank credit allocations (adds credits from unmatched payments)
    current_credits = compute_current_credits(credits, allocations)

    # Now use credits after bank (simulate the final credit usage)
    # Open items have already been reduced by R-47 allocations before bank,
    # and by bank payments. We use remaining credits to pay any remaining open items.
    # Use the original open_items list (not a copy) so that modifications by
    # process_reminders (adding reminder_fee items) are reflected.
    sorted_items = sorted(open_items, key=_sort_key_for_open_item)

    for mid in sorted(current_credits.keys()):
        remaining_credit = current_credits[mid]
        if remaining_credit <= 0:
            continue
        member_items = [item for item in sorted_items if item.member_id == mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue
            use = min(remaining_credit, item.amount_open)
            use = round_half_up(use)
            item.amount_open -= use
            item.amount_open = round_half_up(item.amount_open)
            remaining_credit -= use
            remaining_credit = round_half_up(remaining_credit)
            current_credits[mid] = remaining_credit

    # The credits_out should reflect the remaining credits after use_credits_after_bank
    credits_out = []
    for mid in sorted(current_credits.keys()):
        amount = current_credits[mid]
        if amount > 0:
            credits_out.append({
                "member_id": mid,
                "amount": amount,
            })

    owed_map = {}
    for item in open_items:
        if item.amount_open > 0:
            mid = item.member_id
            owed_map[mid] = owed_map.get(mid, Decimal("0")) + item.amount_open

    owed_out = []
    for mid in sorted(owed_map.keys()):
        owed_out.append({
            "member_id": mid,
            "amount": owed_map[mid],
        })

    open_items_out = [item for item in open_items if item.amount_open > 0]
    open_items_out.sort(key=_sort_key_for_open_item)

    return allocations_out, credits_out, owed_out, open_items_out


