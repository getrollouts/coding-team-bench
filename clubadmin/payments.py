"""Payment matching and allocations (F-20, F-21, F-22, F-23)."""
import csv
import os
import unicodedata
import re
from typing import List, Dict, Optional, Tuple, Set, NamedTuple
from collections import defaultdict
from clubadmin.data_types import (
    Member, Config, BankLine, OpenItem, Allocation, CreditRecord, OwedRecord, UnmatchedRecord
)


class AllocationRecord(NamedTuple):
    booking_id: str
    date: str
    member_id: str
    rule: str
    item_year: str
    item_kind: str
    amount: float


def normalize_reference(text: str) -> str:
    """Normalize reference text for matching (R-11)."""
    if not text:
        return ""
    text = text.lower()
    text = text.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = ''.join(c if c in 'abcdefghijklmnopqrstuvwxyz ' else ' ' for c in text)
    text = re.sub(r' +', ' ', text).strip()
    return text


def extract_member_ids_from_reference(reference: str) -> List[str]:
    """Extract member IDs from reference. R-40: M followed by 4 digits, with optional space/dash.
    Must not be part of a longer word/number."""
    pattern = r'(?<![a-zA-Z0-9])m[ -]?\d{4}(?![a-zA-Z0-9])'
    matches = re.findall(pattern, reference, re.IGNORECASE)
    member_ids = []
    seen = set()
    for m in matches:
        normalized = re.sub(r'[ -]', '', m).upper()
        if normalized[0] == 'M' and len(normalized) == 5 and normalized[1:].isdigit():
            if normalized not in seen:
                member_ids.append(normalized)
                seen.add(normalized)
    return member_ids


def _make_item_key(item: OpenItem) -> str:
    return f"{item.year}-{item.kind}-{item.date}"


def _parse_item_key(item_key: str):
    parts = item_key.split('-', 2)
    return parts[0], parts[1] if len(parts) > 1 else '', parts[2] if len(parts) > 2 else ''


def _get_open_items_for_member(member_id: str, open_items: List[OpenItem]) -> List[OpenItem]:
    """Get open items for a member, sorted by R-30 order."""
    items = [item for item in open_items if item.member_id == member_id and item.amount_open > 0]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x.year, kind_order.get(x.kind, 99), x.date, x.event_id or ''))
    return items


def _sort_key_booking_id(bid: str):
    if bid.isdigit():
        return (0, int(bid), "")
    return (1, 0, bid)


def _levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein_distance(s2, s1)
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


def _levenshtein_match_ref_sender(
    normalized_ref: str, normalized_sender: str, members: List[Member]
) -> Optional[str]:
    """Find a member whose name matches the reference or sender with Levenshtein <= 2.
    
    R-43: The normalized reference or sender contains a substring with Levenshtein
    distance <= 2 from the normalized first name or last name of a member.
    
    We find the member with the best (smallest) Levenshtein distance. Ties are broken
    by member_id ascending.
    """
    best_member = None
    best_dist = 999

    for m in members:
        first_name = normalize_reference(m.first_name)
        last_name = normalize_reference(m.last_name)
        member_best_dist = 999

        # Check reference against name words
        if normalized_ref:
            ref_words = normalized_ref.split()
            for rw in ref_words:
                d_first = _levenshtein_distance(rw, first_name)
                d_last = _levenshtein_distance(rw, last_name)
                d = min(d_first, d_last)
                if d < member_best_dist:
                    member_best_dist = d

        # Check sender against name words
        if normalized_sender:
            sender_words = normalized_sender.split()
            for sw in sender_words:
                d_first = _levenshtein_distance(sw, first_name)
                d_last = _levenshtein_distance(sw, last_name)
                d = min(d_first, d_last)
                if d < member_best_dist:
                    member_best_dist = d

        if member_best_dist <= 2:
            if member_best_dist < best_dist:
                best_dist = member_best_dist
                best_member = m.member_id
            elif member_best_dist == best_dist and m.member_id < best_member:
                best_member = m.member_id

    return best_member


# Helper for family disambiguation - returns (best_member, best_total_dist)
def _find_best_member_by_sender(
    normalized_sender: str, members: List[Member]
) -> Optional[str]:
    """Find the member whose name best matches the sender name.
    Returns the member_id with the best overall match (lowest total distance)."""
    best_member = None
    best_total = 999999

    for m in members:
        first_name = normalize_reference(m.first_name)
        last_name = normalize_reference(m.last_name)
        total_dist = 0
        matched_words = 0

        if normalized_sender:
            sender_words = normalized_sender.split()
            for sw in sender_words:
                d_first = _levenshtein_distance(sw, first_name)
                d_last = _levenshtein_distance(sw, last_name)
                d = min(d_first, d_last)
                total_dist += d
                if d <= 2:
                    matched_words += 1

        if matched_words > 0 and total_dist < best_total:
            best_total = total_dist
            best_member = m.member_id
        elif matched_words > 0 and total_dist == best_total and m.member_id < best_member:
            best_member = m.member_id

    return best_member


def _find_families_with_keyword(
    normalized_ref: str, normalized_sender: str, members: List[Member]
) -> List[Tuple[str, List[str]]]:
    """Find families where the reference or sender contains 'familie'/'family'/'fam' followed by the member's last name.
    
    R-41: If exactly one family matches, the payment belongs to that family.
    If multiple families match, try IBAN or name matching to disambiguate.
    """
    family_candidates = []
    seen_families = set()
    family_keywords = ('familie', 'family', 'fam')

    for m in members:
        if not m.family_id or m.family_id in seen_families:
            continue
        seen_families.add(m.family_id)
        family_members = [mm for mm in members if mm.family_id == m.family_id and mm.last_name]
        if not family_members:
            continue
        normalized_last = normalize_reference(family_members[0].last_name)
        if not normalized_last:
            continue

        matched = False
        for norm_text in [normalized_ref, normalized_sender]:
            words = norm_text.split()
            for i, word in enumerate(words):
                if word in family_keywords and i + 1 < len(words) and words[i + 1] == normalized_last:
                    family_candidates.append((m.family_id, [mm.member_id for mm in family_members]))
                    matched = True
                    break
            if matched:
                break

    return family_candidates


def _allocate_to_items(
    line: BankLine, member_id: str, amount: float, open_items: List[OpenItem],
    year: int, rule: str
) -> List[AllocationRecord]:
    """Allocate a payment to a member's open items in R-30 order."""
    items = _get_open_items_for_member(member_id, open_items)
    remaining = amount
    allocs = []
    for item in items:
        if remaining <= 0:
            break
        pay = min(remaining, item.amount_open)
        pay = round(pay, 2)
        if pay > 0:
            year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
            allocs.append(AllocationRecord(
                booking_id=line.booking_id, date=line.date,
                member_id=member_id, rule=rule,
                item_year=year_str, item_kind=kind_str, amount=pay,
            ))
            item.amount_open -= pay
            item.amount_open = round(item.amount_open, 2)
            remaining -= pay
            remaining = round(remaining, 2)
    if remaining > 0:
        allocs.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id=member_id, rule=rule,
            item_year=str(year), item_kind='credit', amount=round(remaining, 2),
        ))
    return allocs


def _allocate_family_payment(
    line: BankLine, family_members: List[str], amount: float,
    open_items: List[OpenItem], year: int, rule: str
) -> List[AllocationRecord]:
    """Allocate a family payment across all family members' open items.
    R-46: family payments pay all family members' items."""
    remaining = amount
    allocs = []
    sorted_members = sorted(family_members)
    for mid in sorted_members:
        items = _get_open_items_for_member(mid, open_items)
        for item in items:
            if remaining <= 0:
                break
            pay = min(remaining, item.amount_open)
            pay = round(pay, 2)
            if pay > 0:
                year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
                allocs.append(AllocationRecord(
                    booking_id=line.booking_id, date=line.date,
                    member_id=mid, rule=rule,
                    item_year=year_str, item_kind=kind_str, amount=pay,
                ))
                item.amount_open -= pay
                item.amount_open = round(item.amount_open, 2)
                remaining -= pay
                remaining = round(remaining, 2)
    if remaining > 0:
        lowest_mid = sorted_members[0] if sorted_members else ''
        allocs.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id=lowest_mid, rule=rule,
            item_year=str(year), item_kind='credit', amount=round(remaining, 2),
        ))
    return allocs


def _match_payment_to_member_with_rule(
    line: BankLine,
    members: List[Member],
    open_items: List[OpenItem],
    config: Config,
) -> Optional[Tuple[str, str, Optional[List[str]]]]:
    """Match a bank line to a member using rules R-40 to R-43.
    Returns (member_id, rule, family_members) or None."""
    normalized_ref = normalize_reference(line.reference)
    normalized_sender = normalize_reference(line.sender)

    # R-40: Member number in reference
    member_ids_in_ref = extract_member_ids_from_reference(line.reference)
    if len(member_ids_in_ref) == 1:
        mid = member_ids_in_ref[0]
        if any(m.member_id == mid for m in members):
            return (mid, 'R-40', None)

    # R-41: Family matching
    family_candidates = _find_families_with_keyword(normalized_ref, normalized_sender, members)
    if len(family_candidates) == 1:
        return (family_candidates[0][1][0], 'R-41', family_candidates[0][1])
    elif len(family_candidates) > 1:
        # Multiple families matched - try IBAN or name matching
        all_candidate_ids = set()
        for _, ids in family_candidates:
            all_candidate_ids.update(ids)
        if line.sender_iban:
            clean_iban = line.sender_iban.replace(' ', '').upper()
            for fid, mids in family_candidates:
                iban_matches = []
                for mm in members:
                    if mm.member_id in mids and mm.iban and mm.iban.replace(' ', '').upper() == clean_iban:
                        iban_matches.append(mm.member_id)
                if len(iban_matches) == 1:
                    return (iban_matches[0], 'R-41', mids)
        # Try name matching on sender to find the specific member
        sender_match = _find_best_member_by_sender(normalized_sender, members)
        if sender_match and sender_match in all_candidate_ids:
            for fid, mids in family_candidates:
                if sender_match in mids:
                    return (sender_match, 'R-41', mids)

    # R-42: IBAN match
    if line.sender_iban:
        clean_iban = line.sender_iban.replace(' ', '').upper()
        iban_matches = [m for m in members if m.iban and m.iban.replace(' ', '').upper() == clean_iban]
        if len(iban_matches) == 1:
            return (iban_matches[0].member_id, 'R-42', None)

    # R-43: Name matching (Levenshtein <= 2)
    name_match = _levenshtein_match_ref_sender(normalized_ref, normalized_sender, members)
    if name_match:
        return (name_match, 'R-43', None)

    return None


def match_payment_to_member(
    line: BankLine, members: List[Member], open_items: List[OpenItem], config: Config,
) -> Optional[str]:
    """Match a bank line to a member. Returns member_id or None (R-40 to R-43)."""
    result = _match_payment_to_member_with_rule(line, members, open_items, config)
    if result:
        return result[0]
    return None


def allocate_payment(
    line: BankLine, member_id: str, open_items: List[OpenItem], config: Config,
) -> List[Allocation]:
    """Allocate a payment to a member's open items (R-46)."""
    allocs = _allocate_to_items(line, member_id, line.amount, open_items, config.year, 'R-46')
    return [Allocation(
        booking_id=a.booking_id, member_id=a.member_id,
        item_key=f"{a.item_year}-{a.item_kind}-{a.date}", amount=a.amount
    ) for a in allocs]


def use_credits_prev(
    credits_prev: List[Dict[str, str]], open_items: List[OpenItem], config: Config,
) -> Tuple[List[CreditRecord], List[AllocationRecord]]:
    """Apply previous credits before processing bank lines (R-47, first pass, date 01-01)."""
    credits_map = {}
    for cr in credits_prev:
        mid = cr['member_id']
        amt = float(cr['amount'])
        credits_map[mid] = credits_map.get(mid, 0) + amt

    r47_allocs = []
    remaining_credits = {}

    for member_id in sorted(credits_map.keys()):
        credit_amt = credits_map[member_id]
        if credit_amt <= 0:
            continue
        items = _get_open_items_for_member(member_id, open_items)
        remaining_credit = credit_amt
        for item in items:
            if remaining_credit <= 0:
                break
            use = min(remaining_credit, item.amount_open)
            use = round(use, 2)
            item.amount_open -= use
            item.amount_open = round(item.amount_open, 2)
            remaining_credit -= use
            remaining_credit = round(remaining_credit, 2)
            year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
            r47_allocs.append(AllocationRecord(
                booking_id='', date=f"{config.year}-01-01", member_id=member_id,
                rule='R-47', item_year=year_str, item_kind=kind_str, amount=use,
            ))
        if remaining_credit > 0:
            remaining_credits[member_id] = round(remaining_credit, 2)
        else:
            remaining_credits[member_id] = 0.0

    final_credits = []
    for member_id in sorted(remaining_credits.keys()):
        amt = remaining_credits[member_id]
        if amt > 0:
            final_credits.append(CreditRecord(member_id=member_id, amount=amt))

    return final_credits, r47_allocs


def process_payments(
    bank_lines: List[BankLine],
    members: List[Member],
    open_items: List[OpenItem],
    config: Config,
    credits_prev: List[Dict[str, str]],
) -> Tuple[List[AllocationRecord], List[UnmatchedRecord], List[CreditRecord], List[OpenItem]]:
    """Process bank lines and returns allocations, unmatched, credits, and modified open_items.
    
    R-47: Credits from credits_prev.csv are used before bank lines (date 01-01),
    and after bank lines (date today).
    """
    # R-47: Use credits_prev BEFORE bank lines (date 01-01 of year)
    prev_credits, r47_allocs_before = use_credits_prev(credits_prev, open_items, config)

    # Sort bank lines by date, then booking_id
    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, _sort_key_booking_id(l.booking_id)))

    all_allocations = r47_allocs_before[:]
    unmatched = []
    member_credits = {}  # Track credits from R-45 (overpayment) or R-47 after bank lines
    allocation_history = {}  # Track allocations by booking_id for returns

    for line in sorted_lines:
        # R-48: Handle returns
        if line.is_return:
            if line.amount < 0:
                # Look for the original booking_id in reference
                match = re.search(r'RETURN\s+(\S+)', line.reference)
                if match:
                    original_bid = match.group(1)
                    if original_bid in allocation_history:
                        for alloc in allocation_history[original_bid]:
                            # Reverse the allocation: add back to open items
                            for item in open_items:
                                if (item.member_id == alloc.member_id and
                                    _make_item_key(item) == f"{alloc.item_year}-{alloc.item_kind}-{alloc.date}"):
                                    item.amount_open += alloc.amount
                                    item.amount_open = round(item.amount_open, 2)
                                    break
                            all_allocations.append(AllocationRecord(
                                booking_id=line.booking_id, date=line.date,
                                member_id=alloc.member_id, rule='R-48',
                                item_year=alloc.item_year, item_kind=alloc.item_kind,
                                amount=-alloc.amount,
                            ))
                        # Add return fee to the member with the lowest member_id
                        returned_members = set(a.member_id for a in allocation_history[original_bid])
                        lowest_member = min(returned_members) if returned_members else None
                        if lowest_member:
                            existing = False
                            for item in open_items:
                                if (item.member_id == lowest_member and
                                    item.kind == 'return_fee' and item.date == line.date):
                                    item.amount_open += config['return_fee']
                                    item.amount_original += config['return_fee']
                                    existing = True
                                    break
                            if not existing:
                                open_items.append(OpenItem(
                                    member_id=lowest_member, year=int(line.date[:4]),
                                    kind='return_fee', date=line.date,
                                    amount_original=config['return_fee'],
                                    amount_open=config['return_fee'],
                                ))
                        del allocation_history[original_bid]
                    else:
                        unmatched.append(UnmatchedRecord(
                            booking_id=line.booking_id, date=line.date, amount=line.amount,
                            sender=line.sender, reference=line.reference, reason='unknown_return',
                        ))
                else:
                    unmatched.append(UnmatchedRecord(
                        booking_id=line.booking_id, date=line.date, amount=line.amount,
                        sender=line.sender, reference=line.reference, reason='unknown_return',
                    ))
            else:
                unmatched.append(UnmatchedRecord(
                    booking_id=line.booking_id, date=line.date, amount=line.amount,
                    sender=line.sender, reference=line.reference, reason='no_match',
                ))
            continue

        # R-45: Multiple member IDs in reference
        member_ids_in_ref = extract_member_ids_from_reference(line.reference)
        if len(member_ids_in_ref) > 1:
            valid_ids = [mid for mid in member_ids_in_ref if any(m.member_id == mid for m in members)]
            if valid_ids:
                # R-45: allocate proportionally based on open items
                member_open = {}
                total_open = 0
                for mid in valid_ids:
                    items = _get_open_items_for_member(mid, open_items)
                    open_amt = sum(item.amount_open for item in items)
                    member_open[mid] = open_amt
                    total_open += open_amt

                remaining = line.amount
                family_allocations = []

                if total_open == 0:
                    # No open items at all - allocate all as credit to first member
                    first_mid = sorted(valid_ids)[0]
                    member_credits[first_mid] = round(member_credits.get(first_mid, 0) + remaining, 2)
                    all_allocations.append(AllocationRecord(
                        booking_id=line.booking_id, date=line.date,
                        member_id=first_mid, rule='R-45',
                        item_year=str(config.year), item_kind='credit',
                        amount=round(remaining, 2),
                    ))
                else:
                    # Allocate proportionally based on open items
                    for mid in sorted(valid_ids):
                        if remaining <= 0:
                            break
                        if member_open[mid] == 0:
                            continue
                        # Proportional share based on open items
                        share = round((member_open[mid] / total_open) * line.amount, 2)
                        # Don't allocate more than the member's open items
                        share = min(share, member_open[mid])
                        share = round(share, 2)
                        if share <= 0:
                            continue
                        allocs = _allocate_to_items(line, mid, share, open_items, config.year, 'R-45')
                        item_allocs = [a for a in allocs if a.item_kind != 'credit']
                        credit_allocs = [a for a in allocs if a.item_kind == 'credit']
                        if item_allocs:
                            all_allocations.extend(item_allocs)
                            family_allocations.extend(item_allocs)
                            if credit_allocs:
                                remaining += credit_allocs[0].amount
                                remaining = round(remaining, 2)
                        else:
                            if credit_allocs:
                                member_credits[mid] = round(
                                    member_credits.get(mid, 0) + credit_allocs[0].amount, 2
                                )
                                all_allocations.append(AllocationRecord(
                                    booking_id=line.booking_id, date=line.date,
                                    member_id=mid, rule='R-45',
                                    item_year=str(config.year), item_kind='credit',
                                    amount=credit_allocs[0].amount,
                                ))
                                family_allocations.append(all_allocations[-1])
                        remaining = round(remaining, 2)

                    # Handle remaining amount - give to first member with open items
                    if remaining > 0:
                        for mid in sorted(valid_ids):
                            if member_open.get(mid, 0) > 0:
                                allocs = _allocate_to_items(
                                    line, mid, remaining, open_items, config.year, 'R-45'
                                )
                                item_allocs = [a for a in allocs if a.item_kind != 'credit']
                                credit_allocs = [a for a in allocs if a.item_kind == 'credit']
                                if item_allocs:
                                    all_allocations.extend(item_allocs)
                                    family_allocations.extend(item_allocs)
                                if credit_allocs:
                                    member_credits[mid] = round(
                                        member_credits.get(mid, 0) + credit_allocs[0].amount, 2
                                    )
                                    all_allocations.append(AllocationRecord(
                                        booking_id=line.booking_id, date=line.date,
                                        member_id=mid, rule='R-45',
                                        item_year=str(config.year), item_kind='credit',
                                        amount=credit_allocs[0].amount,
                                    ))
                                    family_allocations.append(all_allocations[-1])
                                break

                allocation_history[line.booking_id] = family_allocations
                continue

        # Standard matching: R-40, R-41, R-42, R-43
        result = _match_payment_to_member_with_rule(line, members, open_items, config)
        if result:
            member_id, rule, family_members = result
            if family_members:
                allocs = _allocate_family_payment(
                    line, family_members, line.amount, open_items, config.year, rule
                )
            else:
                allocs = _allocate_to_items(
                    line, member_id, line.amount, open_items, config.year, rule
                )
            all_allocations.extend(allocs)
            allocation_history[line.booking_id] = allocs
        else:
            unmatched.append(UnmatchedRecord(
                booking_id=line.booking_id, date=line.date, amount=line.amount,
                sender=line.sender, reference=line.reference, reason='no_match',
            ))

    # R-47: After all bank lines, use credits again (date = today)
    for member_id in sorted(member_credits.keys()):
        credit_amt = member_credits[member_id]
        if credit_amt <= 0:
            continue
        items = _get_open_items_for_member(member_id, open_items)
        remaining_credit = credit_amt
        for item in items:
            if remaining_credit <= 0:
                break
            use = min(remaining_credit, item.amount_open)
            use = round(use, 2)
            item.amount_open -= use
            item.amount_open = round(item.amount_open, 2)
            remaining_credit -= use
            remaining_credit = round(remaining_credit, 2)
            year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
            all_allocations.append(AllocationRecord(
                booking_id='', date=config['today'], member_id=member_id,
                rule='R-47', item_year=year_str, item_kind=kind_str, amount=use,
            ))
        if remaining_credit > 0:
            member_credits[member_id] = round(remaining_credit, 2)
        else:
            del member_credits[member_id]

    final_credits = []
    for member_id in sorted(member_credits.keys()):
        amt = member_credits[member_id]
        if amt > 0:
            final_credits.append(CreditRecord(member_id=member_id, amount=amt))

    return all_allocations, unmatched, final_credits, open_items


def write_allocations(allocations: List[AllocationRecord], output_dir: str) -> None:
    """Write allocations to CSV (F-20)."""
    output_path = os.path.join(output_dir, 'allocations.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
        for alloc in allocations:
            writer.writerow([
                alloc.booking_id, alloc.date, alloc.member_id, alloc.rule,
                alloc.item_year, alloc.item_kind, f"{alloc.amount:.2f}"
            ])


def write_unmatched(unmatched: List[UnmatchedRecord], output_dir: str) -> None:
    """Write unmatched bank lines to CSV (F-21)."""
    output_path = os.path.join(output_dir, 'unmatched.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
        for record in unmatched:
            writer.writerow([
                record.booking_id, record.date, f"{record.amount:.2f}",
                record.sender, record.reference, record.reason
            ])


def write_credits(credits: List[CreditRecord], output_dir: str) -> None:
    """Write credits to CSV (F-22)."""
    output_path = os.path.join(output_dir, 'credits.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'amount'])
        for credit in credits:
            writer.writerow([credit.member_id, f"{credit.amount:.2f}"])


def write_owed(owed: List[OwedRecord], output_dir: str) -> None:
    """Write owed amounts to CSV (F-23)."""
    output_path = os.path.join(output_dir, 'owed.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'amount'])
        for record in owed:
            writer.writerow([record.member_id, f"{record.total_owed:.2f}"])
