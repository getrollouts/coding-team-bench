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
    pattern = r'(?<![a-zA-Z0-9])m[ -]?\d{4}(?![a-zA-Z0-9])'
    matches = re.findall(pattern, reference, re.IGNORECASE)
    member_ids = []
    for m in matches:
        normalized = re.sub(r'[ -]', '', m).upper()
        if normalized[0] == 'M' and len(normalized) == 5 and normalized[1:].isdigit():
            member_ids.append(normalized)
    return member_ids


def _make_item_key(item: OpenItem) -> str:
    return f"{item.year}-{item.kind}-{item.date}"


def _parse_item_key(item_key: str):
    parts = item_key.split('-', 2)
    return parts[0], parts[1] if len(parts) > 1 else '', parts[2] if len(parts) > 2 else ''


def _get_open_items_for_member(member_id: str, open_items: List[OpenItem]) -> List[OpenItem]:
    items = [item for item in open_items if item.member_id == member_id and item.amount_open > 0]
    kind_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
    items.sort(key=lambda x: (x.year, kind_order.get(x.kind, 99), x.date, x.event_id or ''))
    return items


def _sort_key_booking_id(bid: str):
    if bid.isdigit():
        return (0, int(bid), "")
    return (1, 0, bid)


def _member_name_normalized(member: Member) -> str:
    return normalize_reference(f"{member.first_name} {member.last_name}")


def _member_name_last_first_normalized(member: Member) -> str:
    return normalize_reference(f"{member.last_name} {member.first_name}")


def _levenshtein_match_ref_sender(normalized_ref: str, normalized_sender: str, members: List[Member]) -> Optional[str]:
    ref_words = normalized_ref.split() if normalized_ref else []
    sender_words = normalized_sender.split() if normalized_sender else []
    best_match = None
    best_count = 0
    for m in members:
        name_words = _member_name_normalized(m).split()
        lf_words = _member_name_last_first_normalized(m).split()
        for word_list in [ref_words, sender_words]:
            for name_words_list in [name_words, lf_words]:
                for i in range(len(name_words_list)):
                    for j in range(i + 1, len(name_words_list) + 1):
                        seq = ' '.join(name_words_list[i:j])
                        if seq == '':
                            continue
                        for k in range(len(word_list) - (j - i) + 1):
                            subseq = ' '.join(word_list[k:k + (j - i)])
                            if subseq == seq:
                                if j - i > best_count:
                                    best_count = j - i
                                    best_match = m.member_id
                                break
    return best_match


def _find_families_with_keyword(normalized_ref: str, normalized_sender: str, members: List[Member]) -> List[Tuple[str, List[str]]]:
    family_candidates = []
    seen_families = set()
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
        for norm_text in [normalized_ref, normalized_sender]:
            words = norm_text.split()
            for i, word in enumerate(words):
                if word in ('familie', 'family', 'fam') and i + 1 < len(words) and words[i + 1] == normalized_last:
                    family_candidates.append((m.family_id, [mm.member_id for mm in family_members]))
                    break
            if family_candidates and family_candidates[-1][0] == m.family_id:
                break
    return family_candidates


def _allocate_family_payment(line: BankLine, family_members: List[str], amount: float, open_items: List[OpenItem], year: int, rule: str) -> List[AllocationRecord]:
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
        all_candidate_ids = set()
        for _, ids in family_candidates:
            all_candidate_ids.update(ids)
        if line.sender_iban:
            clean_iban = line.sender_iban.replace(' ', '').upper()
            for fid, mids in family_candidates:
                iban_matches = [m for m in mids if any(mm.member_id == m and mm.iban and mm.iban.replace(' ', '').upper() == clean_iban for mm in members)]
                if len(iban_matches) == 1:
                    return (iban_matches[0], 'R-41', mids)
        sender_match = _levenshtein_match_ref_sender('', normalized_sender, members)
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

    # R-43: Name matching
    name_match = _levenshtein_match_ref_sender(normalized_ref, normalized_sender, members)
    if name_match:
        return (name_match, 'R-43', None)

    return None


def _allocate_to_items(line: BankLine, member_id: str, amount: float, open_items: List[OpenItem], year: int, rule: str) -> List[AllocationRecord]:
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
                booking_id=line.booking_id, date=line.date, member_id=member_id,
                rule=rule, item_year=year_str, item_kind=kind_str, amount=pay,
            ))
            item.amount_open -= pay
            item.amount_open = round(item.amount_open, 2)
            remaining -= pay
            remaining = round(remaining, 2)
    if remaining > 0:
        allocs.append(AllocationRecord(
            booking_id=line.booking_id, date=line.date, member_id=member_id,
            rule=rule, item_year=str(year), item_kind='credit', amount=round(remaining, 2),
        ))
    return allocs


def allocate_payment(
    line: BankLine, member_id: str, open_items: List[OpenItem], config: Config,
) -> List[Allocation]:
    allocs = _allocate_to_items(line, member_id, line.amount, open_items, config.year, 'R-46')
    return [Allocation(booking_id=a.booking_id, member_id=a.member_id,
                       item_key=f"{a.item_year}-{a.item_kind}-{a.date}", amount=a.amount)
            for a in allocs]


def use_credits_prev(
    credits_prev: List[Dict[str, str]], open_items: List[OpenItem], config: Config,
) -> tuple:
    credits_by_member = defaultdict(float)
    for c in credits_prev:
        credits_by_member[c['member_id']] += float(c['amount'])
    credit_records = []
    credit_allocations = []
    
    for member_id in sorted(credits_by_member.keys()):
        credit_amount = credits_by_member[member_id]
        if credit_amount <= 0:
            continue
        items = _get_open_items_for_member(member_id, open_items)
        remaining_credit = credit_amount
        for item in items:
            if remaining_credit <= 0:
                break
            use = min(remaining_credit, item.amount_open)
            use = round(use, 2)
            item.amount_open -= use
            item.amount_open = round(item.amount_open, 2)
            remaining_credit -= use
            remaining_credit = round(remaining_credit, 2)
            credit_records.append(CreditRecord(member_id=member_id, amount=use))
            year_str, kind_str, _ = _parse_item_key(_make_item_key(item))
            credit_allocations.append(AllocationRecord(
                booking_id='', date='2026-01-01', member_id=member_id,
                rule='R-47', item_year=year_str, item_kind=kind_str, amount=use,
            ))
        if remaining_credit > 0:
            credit_records.append(CreditRecord(member_id=member_id, amount=round(remaining_credit, 2)))
    return open_items, credit_records, credit_allocations


def process_payments(
    bank_lines: List[BankLine], members: List[Member], open_items: List[OpenItem],
    config: Config, credits_prev: List[Dict[str, str]],
) -> tuple:
    # R-47: Use credits before bank lines (date 01-01)
    open_items, credits, initial_credit_allocations = use_credits_prev(credits_prev, open_items, config)

    bank_lines.sort(key=lambda x: (x.date, _sort_key_booking_id(x.booking_id)))

    allocations: List[AllocationRecord] = []
    allocations.extend(initial_credit_allocations)
    
    unmatched: List[UnmatchedRecord] = []
    member_credits = defaultdict(float)
    returned_bookings = set()
    allocation_history = {}

    for line in bank_lines:
        if line.is_return:
            match = re.search(r'RETURN\s+(\S+)', line.reference)
            if match:
                original_bid = match.group(1)
                if original_bid in allocation_history and original_bid not in returned_bookings:
                    for alloc in allocation_history[original_bid]:
                        for item in open_items:
                            if item.member_id == alloc.member_id and _make_item_key(item) == f"{alloc.item_year}-{alloc.item_kind}-{alloc.date}":
                                item.amount_open += alloc.amount
                                item.amount_open = round(item.amount_open, 2)
                                break
                        allocations.append(AllocationRecord(
                            booking_id=line.booking_id, date=line.date,
                            member_id=alloc.member_id, rule='R-48',
                            item_year=alloc.item_year, item_kind=alloc.item_kind,
                            amount=-alloc.amount,
                        ))
                    returned_members = set(a.member_id for a in allocation_history[original_bid])
                    lowest_member = min(returned_members) if returned_members else None
                    if lowest_member:
                        existing = False
                        for item in open_items:
                            if item.member_id == lowest_member and item.kind == 'return_fee' and item.date == line.date:
                                item.amount_open += config['return_fee']
                                item.amount_original += config['return_fee']
                                existing = True
                                break
                        if not existing:
                            open_items.append(OpenItem(
                                member_id=lowest_member, year=int(line.date[:4]),
                                kind='return_fee', date=line.date,
                                amount_original=config['return_fee'], amount_open=config['return_fee'],
                            ))
                    returned_bookings.add(original_bid)
                    del allocation_history[original_bid]
                else:
                    unmatched.append(UnmatchedRecord(
                        booking_id=line.booking_id, amount=line.amount,
                        sender=line.sender, reason='unknown_return',
                    ))
            else:
                unmatched.append(UnmatchedRecord(
                    booking_id=line.booking_id, amount=line.amount,
                    sender=line.sender, reason='unknown_return',
                ))
            continue

        member_ids_in_ref = extract_member_ids_from_reference(line.reference)
        if len(member_ids_in_ref) > 1:
            valid_ids = [mid for mid in member_ids_in_ref if any(m.member_id == mid for m in members)]
            if valid_ids:
                remaining = line.amount
                family_allocations = []
                for i, mid in enumerate(valid_ids):
                    if i == len(valid_ids) - 1:
                        allocs = _allocate_to_items(line, mid, remaining, open_items, config.year, 'R-45')
                        item_allocs = [a for a in allocs if a.item_kind != 'credit']
                        credit_allocs = [a for a in allocs if a.item_kind == 'credit']
                        if item_allocs:
                            family_allocations.extend(item_allocs)
                            if credit_allocs:
                                remaining = credit_allocs[0].amount
                                member_credits[mid] += round(remaining, 2)
                                allocations.extend(item_allocs)
                                allocations.append(AllocationRecord(
                                    booking_id=line.booking_id, date=line.date,
                                    member_id=mid, rule='R-45',
                                    item_year=str(config.year), item_kind='credit',
                                    amount=round(remaining, 2),
                                ))
                                family_allocations.append(allocations[-1])
                            else:
                                remaining = 0
                                allocations.extend(item_allocs)
                        else:
                            member_credits[mid] += round(remaining, 2)
                            allocations.append(AllocationRecord(
                                booking_id=line.booking_id, date=line.date,
                                member_id=mid, rule='R-45',
                                item_year=str(config.year), item_kind='credit',
                                amount=round(remaining, 2),
                            ))
                            family_allocations.append(allocations[-1])
                    else:
                        allocs = _allocate_to_items(line, mid, remaining, open_items, config.year, 'R-45')
                        item_allocs = [a for a in allocs if a.item_kind != 'credit']
                        credit_allocs = [a for a in allocs if a.item_kind == 'credit']
                        if item_allocs:
                            if credit_allocs:
                                remaining += credit_allocs[0].amount
                                family_allocations.extend(item_allocs)
                            else:
                                family_allocations.extend(allocs)
                            remaining = round(remaining, 2)
                            allocations.extend(item_allocs)
                        else:
                            family_allocations.extend(allocs)
                
                allocation_history[line.booking_id] = family_allocations
                continue

        result = _match_payment_to_member_with_rule(line, members, open_items, config)
        if result:
            member_id, rule, family_members = result
            if family_members:
                allocs = _allocate_family_payment(line, family_members, line.amount, open_items, config.year, rule)
            else:
                allocs = _allocate_to_items(line, member_id, line.amount, open_items, config.year, rule)
            allocations.extend(allocs)
            allocation_history[line.booking_id] = allocs
        else:
            unmatched.append(UnmatchedRecord(
                booking_id=line.booking_id, amount=line.amount,
                sender=line.sender, reason='no_match',
            ))

    # R-47: After all bank lines, use credits again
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
            allocations.append(AllocationRecord(
                booking_id='', date='2026-01-01', member_id=member_id,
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

    return allocations, unmatched, final_credits, open_items


def write_allocations(allocations: List[AllocationRecord], output_dir: str) -> None:
    output_path = os.path.join(output_dir, 'allocations.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount'])
        for alloc in allocations:
            writer.writerow([alloc.booking_id, alloc.date, alloc.member_id, alloc.rule,
                            alloc.item_year, alloc.item_kind, f"{alloc.amount:.2f}"])


def write_unmatched(unmatched: List[UnmatchedRecord], output_dir: str) -> None:
    output_path = os.path.join(output_dir, 'unmatched.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['booking_id', 'date', 'amount', 'sender', 'reference', 'reason'])
        for record in unmatched:
            writer.writerow([record.booking_id, '', f"{record.amount:.2f}",
                            record.sender, '', record.reason])


def write_credits(credits: List[CreditRecord], output_dir: str) -> None:
    output_path = os.path.join(output_dir, 'credits.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'amount'])
        for credit in credits:
            writer.writerow([credit.member_id, f"{credit.amount:.2f}"])


def write_owed(owed: List[OwedRecord], output_dir: str) -> None:
    output_path = os.path.join(output_dir, 'owed.csv')
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'amount'])
        for record in owed:
            writer.writerow([record.member_id, f"{record.total_owed:.2f}"])
