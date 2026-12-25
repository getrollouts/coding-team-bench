"""Module T08: Bank payment processing.

Implements:
- process_payments: Section 6, R-40 to R-46, R-48
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Allocation, BankLine, Config, Member, OpenItem


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def normalize(text: str) -> str:
    """Normalize text for comparison (R-11)."""
    if not text:
        return ""
    text = text.lower()
    text = text.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")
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


def _apply_payment_to_items(allocations: list, line: BankLine, member_id: str, 
                           remaining: float, items: list, config: Config, rule: str):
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


def process_payments(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    members: list[Member],
    config: Config,
) -> tuple[list[Allocation], list[BankLine]]:
    """Match bank payments to open items."""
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

    items_by_member: dict[str, list[OpenItem]] = defaultdict(list)
    for item in open_items:
        items_by_member[item.member_id].append(item)

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

    def item_sort_key(item):
        return (item.year, kind_order.get(item.kind, 99), item.date)

    for member_id in items_by_member:
        items_by_member[member_id].sort(key=item_sort_key)

    allocations: list[Allocation] = []
    unmatched: list[BankLine] = []

    for line in unique_lines:
        if line.is_return or line.amount < 0:
            continue

        amount = line.amount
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
            for mid in member_ids:
                if remaining <= 0:
                    break
                if mid not in items_by_member:
                    continue
                remaining = _apply_payment_to_items(allocations, line, mid, remaining,
                                                   items_by_member[mid], config, "R-45")
            if remaining > 0 and member_ids:
                allocations.append(Allocation(
                    booking_id=line.booking_id, date=line.date, member_id=member_ids[-1],
                    rule="R-45", item_year=config.year, item_kind="credit",
                    amount=round_amount(remaining),
                ))
            continue

        # R-41: Family matching
        normalized_ref = normalize(line.reference)
        normalized_sender = normalize(line.sender)

        family_match_member_id = None
        family_match_family_id = None
        
        for keyword in ["familie", "family", "fam"]:
            if keyword in normalized_ref or keyword in normalized_sender:
                matching_families: dict[str, list[str]] = {}
                for member_id, member in member_lookup.items():
                    if member.family_id and member.last_name:
                        normalized_last = normalize(member.last_name)
                        if normalized_last in normalized_ref or normalized_last in normalized_sender:
                            fid = member.family_id
                            if fid not in matching_families:
                                matching_families[fid] = []
                            matching_families[fid].append(member_id)
                
                if len(matching_families) == 1:
                    fid = list(matching_families.keys())[0]
                    family_match_member_id = matching_families[fid][0]
                    family_match_family_id = fid
                elif len(matching_families) > 1:
                    # Try R-42 (IBAN matching) on the sender
                    if line.sender_iban:
                        iban_normalized = line.sender_iban.replace(" ", "").upper()
                        iban_match_member = None
                        for fid, mids in matching_families.items():
                            for mid in mids:
                                member = member_lookup.get(mid)
                                if member and member.iban and member.iban.replace(" ", "").upper() == iban_normalized:
                                    if iban_match_member is None:
                                        iban_match_member = mid
                                    else:
                                        iban_match_member = None
                                        break
                            if iban_match_member is None:
                                break
                        if iban_match_member:
                            family_match_member_id = iban_match_member
                            family_match_family_id = member_lookup[iban_match_member].family_id
                    
                    # If IBAN didn't narrow it down, try R-43 on sender
                    if family_match_member_id is None:
                        sender_words = normalized_sender.split() if normalized_sender else []
                        best_match = None
                        best_distance = 3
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
                                            if dist <= 2 and dist < best_distance:
                                                best_distance = dist
                                                best_match = mid
                                            if dist == 0:
                                                best_match = mid
                                                best_distance = 0
                                                break
                                        if best_distance == 0:
                                            break
                                if best_distance == 0:
                                    break
                            if best_distance == 0:
                                break
                        if best_match and best_distance <= 2:
                            family_match_member_id = best_match
                            family_match_family_id = member_lookup[best_match].family_id
                
                break

        if family_match_member_id and family_match_family_id:
            family_member_ids = sorted([m for m in member_lookup if member_lookup[m].family_id == family_match_family_id])
            if not family_member_ids:
                family_member_ids = [family_match_member_id]
            
            remaining = amount
            for mid in family_member_ids:
                if remaining <= 0:
                    break
                if mid not in items_by_member:
                    continue
                remaining = _apply_payment_to_items(allocations, line, mid, remaining,
                                                   items_by_member[mid], config, "R-41")
            
            if remaining > 0 and family_member_ids:
                allocations.append(Allocation(
                    booking_id=line.booking_id, date=line.date,
                    member_id=family_member_ids[0], rule="R-41",
                    item_year=config.year, item_kind="credit",
                    amount=round_amount(remaining),
                ))
            continue

        # R-42: IBAN matching
        if line.sender_iban:
            iban_normalized = line.sender_iban.replace(" ", "").upper()
            iban_matches = []
            for member_id, member in member_lookup.items():
                if member.iban and member.iban.replace(" ", "").upper() == iban_normalized:
                    if member_id in items_by_member and items_by_member[member_id]:
                        iban_matches.append(member_id)
            
            if len(iban_matches) == 1:
                mid = iban_matches[0]
                remaining = _apply_payment_to_items(allocations, line, mid, amount,
                                                   items_by_member[mid], config, "R-42")
                if remaining > 0:
                    allocations.append(Allocation(
                        booking_id=line.booking_id, date=line.date, member_id=mid,
                        rule="R-42", item_year=config.year, item_kind="credit",
                        amount=round_amount(remaining),
                    ))
                continue

        # R-43: Name matching
        if normalized_ref or normalized_sender:
            ref_words = normalized_ref.split() if normalized_ref else []
            sender_words = normalized_sender.split() if normalized_sender else []
            
            best_match = None
            best_distance = 3
            
            for member_id, member in member_lookup.items():
                if member_id not in items_by_member or not items_by_member[member_id]:
                    continue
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
                            if dist <= 2 and dist < best_distance:
                                best_distance = dist
                                best_match = member_id
                            if dist == 0:
                                best_match = member_id
                                best_distance = 0
                                break
                        if best_distance == 0:
                            break
                    if best_distance == 0:
                        break
                if best_distance == 0:
                    break
            
            if best_match:
                mid = best_match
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

    return allocations, unmatched
