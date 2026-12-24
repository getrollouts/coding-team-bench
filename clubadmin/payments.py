"""Payment matching and allocations (F-20, F-21, F-22, F-23)."""
import csv
import os
import re
import unicodedata
from typing import List, Dict, Optional, Tuple, Set

from clubadmin.data_types import (
    Member, Config, BankLine, OpenItem, Allocation, CreditRecord, OwedRecord, UnmatchedRecord
)


class AllocationRecord:
    def __init__(self, booking_id, date, member_id, rule, item_year, item_kind, amount):
        self.booking_id = booking_id
        self.date = date
        self.member_id = member_id
        self.rule = rule
        self.item_year = item_year
        self.item_kind = item_kind
        self.amount = amount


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


def extract_member_ids_from_reference(reference: str) -> List[str]:
    """Extract member IDs from reference. R-40: M followed by 4 digits, with optional space/dash."""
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
    """Sort key for booking_id: numeric IDs sorted numerically, others as strings."""
    if bid.isdigit():
        return (0, int(bid), "")
    return (1, 0, bid)


def _find_single_member_id_in_ref(reference: str, members: List[Member]) -> Optional[str]:
    """R-40: Find exactly one member ID in reference."""
    member_ids_in_ref = extract_member_ids_from_reference(reference)
    if len(member_ids_in_ref) == 1:
        mid = member_ids_in_ref[0]
        if any(m.member_id == mid for m in members):
            return mid
    return None


def _find_families_with_keyword(
    normalized_ref: str, normalized_sender: str, members: List[Member]
) -> List[Tuple[str, List[str]]]:
    """Find families matching R-41."""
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


def _match_by_iban(sender_iban: str, members: List[Member]) -> Optional[str]:
    """R-42: IBAN match."""
    if not sender_iban:
        return None
    clean_iban = sender_iban.replace(' ', '').upper()
    iban_matches = [m for m in members if m.iban and m.iban.replace(' ', '').upper() == clean_iban]
    if len(iban_matches) == 1:
        return iban_matches[0].member_id
    return None


def _get_all_word_sequences(text: str) -> List[str]:
    """Get all word sequences from a normalized text."""
    if not text:
        return []
    words = text.split()
    sequences = []
    for seq_len in range(1, len(words) + 1):
        for i in range(len(words) - seq_len + 1):
            seq = ' '.join(words[i:i + seq_len])
            sequences.append(seq)
    return sequences


def _member_best_distance(member_id, norm_full1, norm_full2, sequences: List[str]) -> int:
    """Find the best (smallest) Levenshtein distance for a member against all sequences."""
    best = 999
    for seq in sequences:
        d1 = levenshtein_distance(seq, norm_full1)
        d2 = levenshtein_distance(seq, norm_full2)
        d = min(d1, d2)
        if d < best:
            best = d
    return best


def _match_by_name(
    normalized_ref: str, normalized_sender: str, members: List[Member]
) -> Optional[str]:
    """R-43: Name matching (Levenshtein <= 2).
    
    R-43: Exactly one member whose normalised 'first_name last_name' or
    'last_name first_name' has Levenshtein distance <= 2 to a sequence of
    the same number of consecutive words in the normalised reference or sender.
    
    Returns member_id if exactly one member matches with the best distance,
    None otherwise.
    """
    member_names = []
    for m in members:
        norm_first = normalize_reference(m.first_name)
        norm_last = normalize_reference(m.last_name)
        norm_full1 = (norm_first + ' ' + norm_last).strip()
        norm_full2 = (norm_last + ' ' + norm_first).strip()
        member_names.append((m.member_id, norm_full1, norm_full2))

    all_sequences = _get_all_word_sequences(normalized_ref) + _get_all_word_sequences(normalized_sender)

    if not all_sequences:
        return None

    member_dists = []
    for member_id, norm_full1, norm_full2 in member_names:
        best_dist = _member_best_distance(member_id, norm_full1, norm_full2, all_sequences)
        member_dists.append((member_id, best_dist))

    matching = [(mid, d) for mid, d in member_dists if d <= 2]
    if len(matching) != 1:
        return None

    return matching[0][0]


def _match_by_name_on_sender_only(
    normalized_sender: str, members: List[Member]
) -> Optional[str]:
    """R-43 applied to sender only. Returns member_id if exactly one matches."""
    norm_sender = normalize_reference(normalized_sender)
    if not norm_sender:
        return None

    member_names = []
    for m in members:
        norm_first = normalize_reference(m.first_name)
        norm_last = normalize_reference(m.last_name)
        norm_full1 = (norm_first + ' ' + norm_last).strip()
        norm_full2 = (norm_last + ' ' + norm_first).strip()
        member_names.append((m.member_id, norm_full1, norm_full2))

    sequences = _get_all_word_sequences(norm_sender)
    if not sequences:
        return None

    member_dists = []
    for member_id, norm_full1, norm_full2 in member_names:
        best_dist = _member_best_distance(member_id, norm_full1, norm_full2, sequences)
        member_dists.append((member_id, best_dist))

    min_dist = min(d for _, d in member_dists)

    if min_dist > 2:
        return None

    matching = [(mid, d) for mid, d in member_dists if d == min_dist]
    if len(matching) != 1:
        return None

    return matching[0][0]


def _match_payment_to_member_with_rule(
    line: BankLine,
    members: List[Member],
    open_items: List[OpenItem],
    config: Config,
) -> Optional[Tuple[str, str, Optional[List[str]]]]:
    """Match a bank line to a member using rules R-40 to R-43."""
    normalized_ref = normalize_reference(line.reference)
    normalized_sender = normalize_reference(line.sender)

    # R-40: Member number in reference
    mid_r40 = _find_single_member_id_in_ref(line.reference, members)
    if mid_r40:
        return (mid_r40, 'R-40', None)

    # R-41: Family matching
    family_candidates = _find_families_with_keyword(normalized_ref, normalized_sender, members)
    if len(family_candidates) == 1:
        return (family_candidates[0][1][0], 'R-41', family_candidates[0][1])
    elif len(family_candidates) > 1:
        if line.sender_iban:
            clean_iban = line.sender_iban.replace(' ', '').upper()
            for fid, mids in family_candidates:
                iban_matches = []
                for mm in members:
                    if mm.member_id in mids and mm.iban and mm.iban.replace(' ', '').upper() == clean_iban:
                        iban_matches.append(mm.member_id)
                if len(iban_matches) == 1:
                    return (iban_matches[0], 'R-41', mids)
        sender_match = _match_by_name_on_sender_only(normalized_sender, members)
        if sender_match:
            for fid, mids in family_candidates:
                if sender_match in mids:
                    return (sender_match, 'R-41', mids)

    # R-42: IBAN match
    iban_match = _match_by_iban(line.sender_iban, members)
    if iban_match:
        return (iban_match, 'R-42', None)

    # R-43: Name matching
    name_match = _match_by_name(normalized_ref, normalized_sender, members)
    if name_match:
        return (name_match, 'R-43', None)

    return None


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
        pay = round(min(remaining, item.amount_open), 2)
        if pay > 0:
            year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
            allocs.append(AllocationRecord(
                booking_id=line.booking_id, date=line.date,
                member_id=member_id, rule=rule,
                item_year=year_str, item_kind=kind_str, amount=pay,
            ))
            item.amount_open = round(item.amount_open - pay, 2)
            remaining = round(remaining - pay, 2)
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
    """Allocate a family payment across all family members' open items."""
    remaining = amount
    allocs = []
    sorted_members = sorted(family_members)
    for mid in sorted_members:
        items = _get_open_items_for_member(mid, open_items)
        for item in items:
            if remaining <= 0:
                break
            pay = round(min(remaining, item.amount_open), 2)
            if pay > 0:
                year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
                allocs.append(AllocationRecord(
                    booking_id=line.booking_id, date=line.date,
                    member_id=mid, rule=rule,
                    item_year=year_str, item_kind=kind_str, amount=pay,
                ))
                item.amount_open = round(item.amount_open - pay, 2)
                remaining = round(remaining - pay, 2)
    if remaining > 0:
        lowest_mid = sorted_members[0] if sorted_members else ''
        allocs.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id=lowest_mid, rule=rule,
            item_year=str(year), item_kind='credit', amount=round(remaining, 2),
        ))
    return allocs


def _allocate_r45(
    line: BankLine, valid_ids: List[str], amount: float,
    open_items: List[OpenItem], year: int
) -> Tuple[List[AllocationRecord], Dict[str, float], List[AllocationRecord]]:
    """R-45: Allocate to multiple member IDs.
    
    R-45: With several member ids (R-40) the amount is allocated to those
    members in the order they first appear in the reference, each up to his
    or her open amount; any rest goes to the last one as credit.
    """
    # Compute open amounts for each member
    member_open = {}
    for mid in valid_ids:
        items = _get_open_items_for_member(mid, open_items)
        member_open[mid] = sum(item.amount_open for item in items)
    total_open = sum(member_open.values())

    remaining = amount
    allocs = []
    member_credits = {}
    allocation_history = []

    if total_open == 0:
        # No open items at all - allocate all as credit to LAST member
        last_mid = valid_ids[-1]
        member_credits[last_mid] = round(member_credits.get(last_mid, 0) + remaining, 2)
        allocs.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id=last_mid, rule='R-45',
            item_year=str(year), item_kind='credit',
            amount=round(remaining, 2),
        ))
        allocation_history.append(allocs[-1])
    else:
        # Allocate in order of appearance, each up to their open amount
        for mid in valid_ids:
            if remaining <= 0:
                break
            if member_open[mid] <= 0:
                continue
            pay = round(min(remaining, member_open[mid]), 2)
            if pay <= 0:
                continue
            allocs_sub = _allocate_to_items(line, mid, pay, open_items, year, 'R-45')
            allocs.extend(allocs_sub)
            allocation_history.extend(allocs_sub)
            item_total = sum(a.amount for a in allocs_sub if a.item_kind != 'credit')
            remaining = round(remaining - item_total, 2)

        # Any remaining goes to the last member as credit
        if remaining > 0 and valid_ids:
            last_mid = valid_ids[-1]
            allocs_sub = _allocate_to_items(line, last_mid, remaining, open_items, year, 'R-45')
            allocs.extend(allocs_sub)
            allocation_history.extend(allocs_sub)
            credit_allocs = [a for a in allocs_sub if a.item_kind == 'credit']
            if credit_allocs:
                member_credits[last_mid] = round(
                    member_credits.get(last_mid, 0) + credit_allocs[0].amount, 2
                )
                allocation_history.append(credit_allocs[0])

    return allocs, member_credits, allocation_history


def _undo_allocations(
    allocation_history: Dict[str, List[AllocationRecord]],
    open_items: List[OpenItem],
    all_allocations: List[AllocationRecord],
    line: BankLine,
    config: Config,
    unmatched: List[UnmatchedRecord],
    member_credits: Optional[Dict[str, float]] = None,
):
    """R-48: Undo allocations for a returned payment."""
    match = re.search(r'RETURN\s+(\S+)', line.reference)
    if not match:
        unmatched.append(UnmatchedRecord(
            booking_id=line.booking_id, date=line.date, amount=line.amount,
            sender=line.sender, reference=line.reference, reason='unknown_return',
        ))
        return

    original_bid = match.group(1)
    if original_bid not in allocation_history:
        unmatched.append(UnmatchedRecord(
            booking_id=line.booking_id, date=line.date, amount=line.amount,
            sender=line.sender, reference=line.reference, reason='unknown_return',
        ))
        return

    original_allocs = allocation_history[original_bid]
    if not original_allocs:
        all_allocations.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id='', rule='R-48',
            item_year='', item_kind='', amount=line.amount,
        ))
        del allocation_history[original_bid]
        return

    # Reverse allocations: add back to open items
    for alloc in original_allocs:
        if alloc.member_id and alloc.item_kind != 'credit':
            for item in open_items:
                if (item.member_id == alloc.member_id and
                    item.year == int(alloc.item_year) and
                    item.kind == alloc.item_kind):
                    item.amount_open = round(item.amount_open + alloc.amount, 2)
                    break
        all_allocations.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date,
            member_id=alloc.member_id, rule='R-48',
            item_year=alloc.item_year, item_kind=alloc.item_kind,
            amount=-alloc.amount,
        ))

    # Remove credits from member_credits that were part of the original allocation
    if member_credits is not None:
        for alloc in original_allocs:
            if alloc.member_id and alloc.item_kind == 'credit':
                member_credits[alloc.member_id] = round(
                    member_credits.get(alloc.member_id, 0) - alloc.amount, 2
                )
                if member_credits[alloc.member_id] <= 0:
                    del member_credits[alloc.member_id]

    # Add return fee to the member with the lowest member_id
    returned_members = set(a.member_id for a in original_allocs if a.member_id)
    if returned_members:
        lowest_member = min(returned_members)
        return_fee = config.return_fee
        existing = None
        for item in open_items:
            if (item.member_id == lowest_member and
                item.kind == 'return_fee' and item.date == line.date):
                existing = item
                break
        if existing:
            existing.amount_open = round(existing.amount_open + return_fee, 2)
            existing.amount_original = round(existing.amount_original + return_fee, 2)
        else:
            open_items.append(OpenItem(
                member_id=lowest_member,
                year=int(line.date[:4]),
                kind='return_fee',
                date=line.date,
                amount_original=return_fee,
                amount_open=return_fee,
            ))

    del allocation_history[original_bid]


def use_credits_prev(
    credits_prev: List[Dict[str, str]],
    open_items: List[OpenItem],
    config: Config,
) -> Tuple[Dict[str, float], List[AllocationRecord]]:
    """Apply previous credits before processing bank lines (R-47, date 01-01)."""
    remaining_credits = {}
    allocations = []

    for row in credits_prev:
        mid = row['member_id']
        amt = float(row['amount'])
        if amt > 0:
            remaining_credits[mid] = amt

    for member_id in sorted(remaining_credits.keys()):
        credit_amt = remaining_credits[member_id]
        if credit_amt <= 0:
            continue
        items = _get_open_items_for_member(member_id, open_items)
        remaining_credit = credit_amt
        for item in items:
            if remaining_credit <= 0:
                break
            use = round(min(remaining_credit, item.amount_open), 2)
            if use > 0:
                item.amount_open = round(item.amount_open - use, 2)
                remaining_credit = round(remaining_credit - use, 2)
                year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
                allocations.append(AllocationRecord(
                    booking_id='', date=f"{config.year}-01-01", member_id=member_id,
                    rule='R-47', item_year=year_str, item_kind=kind_str, amount=use,
                ))
        if remaining_credit > 0:
            remaining_credits[member_id] = round(remaining_credit, 2)
        else:
            del remaining_credits[member_id]

    return remaining_credits, allocations


def process_payments(
    bank_lines: List[BankLine],
    members: List[Member],
    open_items: List[OpenItem],
    config: Config,
    credits_prev: List[Dict[str, str]],
) -> Tuple[List[AllocationRecord], List[UnmatchedRecord], List[CreditRecord], List[OpenItem]]:
    """Process bank lines and returns allocations, unmatched, credits, and modified open_items."""
    # R-47: Use credits_prev BEFORE bank lines (date 01-01 of year)
    remaining_credits, r47_allocs_before = use_credits_prev(credits_prev, open_items, config)

    # Sort bank lines by date, then booking_id
    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, _sort_key_booking_id(l.booking_id)))

    all_allocations = list(r47_allocs_before)
    unmatched = []
    member_credits = {}
    allocation_history = {}

    for line in sorted_lines:
        # R-48: Handle returns
        if line.is_return or line.amount < 0:
            match = re.search(r'RETURN\s+(\S+)', line.reference)
            if match and (line.amount < 0 or line.is_return):
                _undo_allocations(
                    allocation_history, open_items, all_allocations,
                    line, config, unmatched, member_credits
                )
            elif line.amount < 0 and not match:
                unmatched.append(UnmatchedRecord(
                    booking_id=line.booking_id, date=line.date, amount=line.amount,
                    sender=line.sender, reference=line.reference, reason='unknown_return',
                ))
            continue

        # R-45: Multiple member IDs in reference
        member_ids_in_ref = extract_member_ids_from_reference(line.reference)
        if len(member_ids_in_ref) > 1:
            valid_ids = [mid for mid in member_ids_in_ref if any(m.member_id == mid for m in members)]
            if valid_ids:
                allocs, credits, alloc_history = _allocate_r45(
                    line, valid_ids, line.amount, open_items, config.year
                )
                all_allocations.extend(allocs)
                for mid, amt in credits.items():
                    member_credits[mid] = round(member_credits.get(mid, 0) + amt, 2)
                allocation_history[line.booking_id] = alloc_history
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
            # Track credits from allocations
            for alloc in allocs:
                if alloc.item_kind == 'credit':
                    member_credits[alloc.member_id] = round(
                        member_credits.get(alloc.member_id, 0) + alloc.amount, 2
                    )
            allocation_history[line.booking_id] = allocs
        else:
            unmatched.append(UnmatchedRecord(
                booking_id=line.booking_id, date=line.date, amount=line.amount,
                sender=line.sender, reference=line.reference, reason='no_match',
            ))

    # R-47: After all bank lines, use credits again (date = today)
    for mid, amt in member_credits.items():
        if amt > 0:
            remaining_credits[mid] = round(remaining_credits.get(mid, 0) + amt, 2)

    for member_id in sorted(remaining_credits.keys()):
        credit_amt = remaining_credits[member_id]
        if credit_amt <= 0:
            continue
        items = _get_open_items_for_member(member_id, open_items)
        remaining_credit = credit_amt
        for item in items:
            if remaining_credit <= 0:
                break
            use = round(min(remaining_credit, item.amount_open), 2)
            if use > 0:
                item.amount_open = round(item.amount_open - use, 2)
                remaining_credit = round(remaining_credit - use, 2)
                year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
                all_allocations.append(AllocationRecord(
                    booking_id='', date=config.today, member_id=member_id,
                    rule='R-47', item_year=year_str, item_kind=kind_str, amount=use,
                ))
        if remaining_credit > 0:
            remaining_credits[member_id] = round(remaining_credit, 2)
        else:
            del remaining_credits[member_id]

    final_credits = []
    for member_id in sorted(remaining_credits.keys()):
        amt = remaining_credits[member_id]
        if amt > 0:
            final_credits.append(CreditRecord(member_id=member_id, amount=amt))
        
    return all_allocations, unmatched, final_credits, open_items


def write_allocations(allocations: List[AllocationRecord], output_dir: str) -> None:
    """Write allocations to CSV (F-20)."""
    # Sort by date, booking_id, member_id, item_year, item_kind (R-30 order, credit last), rule
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    def alloc_sort_key(a):
        if a.item_kind == 'credit':
            ko = 100
        else:
            ko = kind_order.get(a.item_kind, 99)
        return (a.date, a.booking_id, a.member_id, a.item_year, ko, a.rule)
    allocations.sort(key=alloc_sort_key)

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
