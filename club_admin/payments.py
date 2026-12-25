"""Module T08: Bank payment processing.

Implements:
- process_payments: Section 6, R-40 to R-46, R-48
- donations detection (R-39)
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Allocation, BankLine, Config, Donation, Member, OpenItem


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def normalize(text: str) -> str:
    """Normalize text for comparison (R-11)."""
    if not text:
        return ""
    text = text.lower()
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.category(c).startswith("M"))
    text = re.sub(r"[^a-z ]", " ", text)
    text = re.sub(r" +", " ", text).strip()
    return text


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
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


def extract_member_ids(reference: str) -> list[str]:
    """Extract member IDs from reference (R-40)."""
    if not reference:
        return []
    pattern = r"[mM]\s*[-]?\s*(\d{4})\b"
    matches = re.findall(pattern, reference)
    return [f"M{int(m):04d}" for m in matches]


def is_donation(reference: str, sender: str) -> bool:
    """Check if a payment is a donation (R-39).
    
    R-39: A received payment whose normalised reference or normalised sender
    (R-11) contains the word  or  is a donation.
    
    The word must be an exact word match (word boundaries), not a substring.
    For example, 'Spender' normalizes to 'spende' which is an exact word match.
    But 'M0001 Spender' normalizes to 'm0001 spender' where 'spende' is NOT a word.
    """
    normalized_ref = normalize(reference)
    normalized_sender = normalize(sender)
    for keyword in ["spende", "donation"]:
        ref_words = normalized_ref.split() if normalized_ref else []
        sender_words = normalized_sender.split() if normalized_sender else []
        if keyword in ref_words or keyword in sender_words:
            return True
    return False


def _apply_payment_to_items(allocations, line, member_id, remaining, items, config, rule):
    """Apply a payment to open items and return remaining amount."""
    for item in items:
        if remaining <= 0:
            break
        if item.amount_open <= 0:
            continue
        alloc_amount = min(remaining, item.amount_open)
        allocations.append(Allocation(
            booking_id=line.booking_id,
            date=line.date,
            member_id=member_id,
            rule=rule,
            item_year=item.year,
            item_kind=item.kind,
            amount=round_amount(alloc_amount),
        ))
        item.amount_open = round_amount(item.amount_open - alloc_amount)
        remaining = round_amount(remaining - alloc_amount)
    return remaining


def _find_family_match(member_lookup, normalized_ref, normalized_sender, sender_iban, items_by_member):
    """Find family match per R-41. Returns (family_member_ids, rule) or None if no match."""
    family_match_member_id = None
    family_match_family_id = None
    
    for keyword in ["familie", "family", "fam"]:
        if keyword in normalized_ref or keyword in normalized_sender:
            matching_families = {}
            for member_id, member in member_lookup.items():
                if member.family_id and member.last_name:
                    normalized_last = normalize(member.last_name)
                    if normalized_last in normalized_ref or normalized_last in normalized_sender:
                        fid = member.family_id
                        if fid not in matching_families:
                            matching_families[fid] = []
                        matching_families[fid].append(member_id)
            
            if len(matching_families) == 1:
                # Exactly one family - R-41
                fid = list(matching_families.keys())[0]
                family_match_member_id = matching_families[fid][0]
                family_match_family_id = fid
                break
            elif len(matching_families) > 1:
                # Multiple families - try to narrow down
                # R-42: IBAN matching within families
                if sender_iban:
                    iban_normalized = sender_iban.replace(" ", "").upper()
                    for fid, mids in matching_families.items():
                        for mid in mids:
                            member = member_lookup.get(mid)
                            if member and member.iban and member.iban.replace(" ", "").upper() == iban_normalized:
                                family_match_member_id = mid
                                family_match_family_id = member_lookup[mid].family_id
                                break
                        if family_match_member_id:
                            break
                
                # If IBAN didn't narrow it down, try name matching within families
                # We need to find ALL members with dist <= 2, then check if exactly one
                if family_match_member_id is None:
                    sender_words = normalized_sender.split() if normalized_sender else []
                    all_matches = []  # list of (member_id, distance)
                    for fid, mids in matching_families.items():
                        for mid in mids:
                            member = member_lookup.get(mid)
                            if member and member.first_name and member.last_name:
                                names_to_check = [
                                    normalize(f"{member.first_name} {member.last_name}"),
                                    normalize(f"{member.last_name} {member.first_name}")
                                ]
                                for name in names_to_check:
                                    name_words = name.split()
                                    for i in range(len(sender_words) - len(name_words) + 1):
                                        seq = " ".join(sender_words[i:i+len(name_words)])
                                        dist = levenshtein_distance(name, seq)
                                        if dist <= 2:
                                            all_matches.append((mid, dist))
                                            break
                                    if any(m[0] == mid for m in all_matches):
                                        break
                    
                    # Check if exactly one member matches
                    if len(all_matches) == 1:
                        family_match_member_id = all_matches[0][0]
                        family_match_family_id = member_lookup[family_match_member_id].family_id
                        break
                    # If multiple or zero matches, R-41 fails
                
                # If we found a match within families, use it
                if family_match_member_id:
                    break
                # Otherwise, R-41 fails - fall through to R-44
                break
            else:
                break
    
    if family_match_member_id and family_match_family_id:
        family_member_ids = sorted([m for m in member_lookup if member_lookup[m].family_id == family_match_family_id])
        if not family_member_ids:
            family_member_ids = [family_match_member_id]
        return family_member_ids, "R-41"
    
    return None, None


def process_payments(
    bank_lines,
    open_items,
    members,
    config,
):
    """Match bank payments to open items. Returns allocations, unmatched lines, and donations."""
    def sort_key(line):
        return (line.date, line.booking_id)

    sorted_lines = sorted(bank_lines, key=sort_key)

    seen_ids = set()
    unique_lines = []
    for line in sorted_lines:
        if line.booking_id not in seen_ids:
            seen_ids.add(line.booking_id)
            unique_lines.append(line)

    member_lookup = {m.member_id: m for m in members}

    items_by_member = defaultdict(list)
    for item in open_items:
        items_by_member[item.member_id].append(item)

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

    def item_sort_key(item):
        return (item.year, kind_order.get(item.kind, 99), item.date)

    for member_id in items_by_member:
        items_by_member[member_id].sort(key=item_sort_key)

    allocations = []
    unmatched = []
    donations = []

    # Two-pass approach: first identify all returns, then process
    # Pass 1: Identify returns and their types
    returns_info = {}  # booking_id -> {"type": "donation"|"payment"|"credit"|"unmatched", "orig_booking_id": ...}
    for line in unique_lines:
        if line.is_return or line.amount < 0:
            if line.reference:
                ref_words = line.reference.split()
                for i, word in enumerate(ref_words):
                    if word == "RETURN" and i + 1 < len(ref_words):
                        orig_booking_id = ref_words[i + 1]
                        returns_info[line.booking_id] = {
                            "type": "return",
                            "orig_booking_id": orig_booking_id,
                            "date": line.date,
                        }
                        break

    # Pass 2: Process all lines
    for line in unique_lines:
        if line.is_return or line.amount < 0:
            continue

        amount = line.amount

        # R-39: Check for donations first
        if is_donation(line.reference, line.sender):
            donations.append(Donation(
                booking_id=line.booking_id,
                date=line.date,
                amount=amount,
                sender=line.sender,
            ))
            continue

        member_ids = extract_member_ids(line.reference)

        # R-40: Exactly one member ID in reference
        if len(member_ids) == 1:
            mid = member_ids[0]
            if mid in items_by_member and items_by_member[mid]:
                remaining = _apply_payment_to_items(allocations, line, mid, amount, 
                                                   items_by_member[mid], config, "R-40")
                if remaining > 0:
                    allocations.append(Allocation(
                        booking_id=line.booking_id, date=line.date, member_id=mid,
                        rule="R-40", item_year=config.year, item_kind="credit",
                        amount=round_amount(remaining),
                    ))
                continue

        # R-45: Multiple member IDs in reference
        if len(member_ids) > 1:
            remaining = amount
            last_mid = member_ids[-1]
            for mid in member_ids:
                if remaining <= 0:
                    break
                if mid not in items_by_member:
                    continue
                remaining = _apply_payment_to_items(allocations, line, mid, remaining,
                                                   items_by_member[mid], config, "R-45")
            if remaining > 0:
                allocations.append(Allocation(
                    booking_id=line.booking_id, date=line.date, member_id=last_mid,
                    rule="R-45", item_year=config.year, item_kind="credit",
                    amount=round_amount(remaining),
                ))
            continue

        # R-41: Family matching
        normalized_ref = normalize(line.reference)
        normalized_sender = normalize(line.sender)
        
        family_result, rule = _find_family_match(
            member_lookup, normalized_ref, normalized_sender, line.sender_iban, items_by_member
        )
        
        if family_result:
            family_member_ids = family_result
            remaining = amount
            credit_member_id = family_member_ids[0] if family_member_ids else None
            
            for mid in family_member_ids:
                if remaining <= 0:
                    break
                if mid not in items_by_member:
                    continue
                remaining = _apply_payment_to_items(allocations, line, mid, remaining,
                                                   items_by_member[mid], config, rule)
                if remaining > 0 and credit_member_id is None:
                    credit_member_id = mid
            
            if remaining > 0 and credit_member_id:
                allocations.append(Allocation(
                    booking_id=line.booking_id, date=line.date,
                    member_id=credit_member_id, rule=rule,
                    item_year=config.year, item_kind="credit",
                    amount=round_amount(remaining),
                ))
            continue

        # R-42: IBAN matching (non-family)
        if line.sender_iban:
            iban_normalized = line.sender_iban.replace(" ", "").upper()
            iban_matches = []
            for member_id, member in member_lookup.items():
                if member.iban and member.iban.replace(" ", "").upper() == iban_normalized:
                    iban_matches.append(member_id)
            
            if len(iban_matches) == 1:
                mid = iban_matches[0]
                if mid in items_by_member and items_by_member[mid]:
                    remaining = _apply_payment_to_items(allocations, line, mid, amount,
                                                       items_by_member[mid], config, "R-42")
                    if remaining > 0:
                        allocations.append(Allocation(
                            booking_id=line.booking_id, date=line.date, member_id=mid,
                            rule="R-42", item_year=config.year, item_kind="credit",
                            amount=round_amount(remaining),
                        ))
                else:
                    # No open items - entire payment is credit
                    allocations.append(Allocation(
                        booking_id=line.booking_id, date=line.date, member_id=mid,
                        rule="R-42", item_year=config.year, item_kind="credit",
                        amount=round_amount(amount),
                    ))
                continue

        # R-43: Name matching (non-family) - must find exactly one member among ALL members
        if normalized_ref or normalized_sender:
            ref_words = normalized_ref.split() if normalized_ref else []
            sender_words = normalized_sender.split() if normalized_sender else []
            
            # Find all members with dist <= 2 (among ALL members, not just those with open items)
            all_name_matches = []
            for member_id, member in member_lookup.items():
                names_to_check = []
                if member.first_name and member.last_name:
                    names_to_check.append(normalize(f"{member.first_name} {member.last_name}"))
                    names_to_check.append(normalize(f"{member.last_name} {member.first_name}"))
                
                for name in names_to_check:
                    name_words = name.split()
                    for words in [ref_words, sender_words]:
                        for i in range(len(words) - len(name_words) + 1):
                            seq = " ".join(words[i:i+len(name_words)])
                            dist = levenshtein_distance(name, seq)
                            if dist <= 2:
                                if member_id not in all_name_matches:
                                    all_name_matches.append(member_id)
                                break
                        if member_id in all_name_matches:
                            break
                    if member_id in all_name_matches:
                        break
            
            # R-43 requires exactly one member to match
            if len(all_name_matches) == 1:
                mid = all_name_matches[0]
                # Check if this member has open items
                if mid in items_by_member and items_by_member[mid]:
                    remaining = _apply_payment_to_items(allocations, line, mid, amount,
                                                       items_by_member[mid], config, "R-43")
                    if remaining > 0:
                        allocations.append(Allocation(
                            booking_id=line.booking_id, date=line.date, member_id=mid,
                            rule="R-43", item_year=config.year, item_kind="credit",
                            amount=round_amount(remaining),
                        ))
                continue

        # R-44: Unmatched
        unmatched.append(line)

    # R-48: Filter out donations that were returned
    # returns_info maps return_booking_id -> {orig_booking_id, ...}
    # We need to find which original booking_ids were returned
    returned_orig_ids = set()
    for info in returns_info.values():
        if 'orig_booking_id' in info:
            returned_orig_ids.add(info['orig_booking_id'])
    
    # Keep original donations (including returned ones) for bookkeeping
    all_donations = list(donations)
    
    # Filter out returned donations for donations.csv output
    donations = [d for d in donations if d.booking_id not in returned_orig_ids]
    
    return allocations, unmatched, donations, all_donations
