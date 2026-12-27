"""Payment processing module (T07, T08, T09, T10)."""
import re
import sys
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

from clubadmin.data_types import BankLine, Allocation, Unmatched, Credit, OpenItem


def read_and_merge_bank_lines(csv_lines, camt_lines):
    camt_dict = {}
    for line in camt_lines:
        camt_dict[line.booking_id] = line
    seen_ids = set()
    result = []
    for line in csv_lines:
        seen_ids.add(line.booking_id)
        result.append(line)
    for line in camt_lines:
        if line.booking_id in seen_ids:
            for i, existing in enumerate(result):
                if existing.booking_id == line.booking_id:
                    result[i] = line
                    break
        else:
            result.append(line)
    return result


def normalize_name(name):
    name = name.lower()
    name = name.replace(chr(0xe4), "ae").replace(chr(0xf6), "oe").replace(chr(0xfc), "ue").replace(chr(0xdf), "ss")
    import unicodedata
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    name = re.sub(r"[^a-z]", " ", name)
    name = re.sub(r" +", " ", name).strip()
    return name


def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]


def _extract_member_ids_from_reference(reference):
    pattern = r"(?<![a-zA-Z0-9])(?:M[\s-]?\d{1,4})(?![a-zA-Z0-9])"
    matches = re.findall(pattern, reference, re.IGNORECASE)
    member_ids = []
    seen = set()
    for m in matches:
        cleaned = re.sub(r"[\s-]", "", m).upper()
        if cleaned not in seen:
            seen.add(cleaned)
            member_ids.append(cleaned)
    return member_ids


def _find_r41_match(bank_line, members):
    norm_ref = normalize_name(bank_line.reference)
    norm_sender = normalize_name(bank_line.sender)
    family_keywords = ["familie", "family", "fam"]
    family_members = {}  # family_id -> list of member_ids

    def _is_active_on_date(member, date_str):
        """Check if member is active on the given date."""
        if not member.get("left"):
            return True
        return member["left"] > date_str

    all_matching_members = []  # Track all matching members across all keyword iterations
    for keyword in family_keywords:
        escaped_kw = re.escape(keyword)
        pattern = r"(?:^|[^a-z])" + escaped_kw
        for text in [norm_ref, norm_sender]:
            for m in re.finditer(pattern, text):
                start_idx = m.end()
                rest = text[start_idx:]
                rest_stripped = rest.lstrip()
                if rest_stripped:
                    word_match = re.match(r"([a-z\u00e4\u00f6\u00fc\u00df]+)", rest_stripped)
                    if word_match:
                        last_name_match = word_match.group(1)
                        matching_members = []
                        for mm in members:
                            norm_last = normalize_name(mm.get("last_name", ""))
                            if norm_last == last_name_match and mm.get("family_id"):
                                matching_members.append(mm)
                        if len(matching_members) == 1:
                            m = matching_members[0]
                            if _is_active_on_date(m, bank_line.date):
                                return {"matched": True, "member_ids": [m["member_id"]], "family_id": m["family_id"], "rule": "R-41"}
                        if len(matching_members) > 1:
                            # Collect all family_ids from matching members
                            # For each family, add ALL members of that family
                            seen_fids = set()
                            for mm in matching_members:
                                fid = mm["family_id"]
                                if fid not in seen_fids:
                                    seen_fids.add(fid)
                                    if fid not in family_members:
                                        family_members[fid] = []
                                    for m2 in members:
                                        if m2.get("family_id") == fid:
                                            if m2["member_id"] not in family_members[fid]:
                                                family_members[fid].append(m2["member_id"])
                            all_matching_members.extend(matching_members)

    if len(family_members) == 1:
        family_id, member_ids = list(family_members.items())[0]
        return {"matched": True, "member_ids": sorted(member_ids), "family_id": family_id, "rule": "R-41"}
    if len(family_members) > 1:
        family_set = set(family_members.keys())
        # R-42: try IBAN to disambiguate
        if bank_line.sender_iban:
            clean_iban = bank_line.sender_iban.replace(" ", "").upper()
            for m in members:
                member_iban = m.get("iban", "").replace(" ", "").upper()
                if member_iban and member_iban == clean_iban and m.get("family_id") in family_set:
                    fid = m["family_id"]
                    all_members_of_family = sorted(family_members.get(fid, [m["member_id"]]))
                    return {"matched": True, "member_ids": all_members_of_family, "family_id": fid, "rule": "R-41"}
        # R-43: try sender name to disambiguate
        norm_words_sender = norm_sender.split() if norm_sender else []
        best_match = None
        best_dist = 3
        best_seq_len = 0
        for m in members:
            if m.get("family_id") not in family_set:
                continue
            if not _is_active_on_date(m, bank_line.date):
                continue
            fn = normalize_name(m.get("first_name", ""))
            ln = normalize_name(m.get("last_name", ""))
            for name_combination in [[fn, ln], [ln, fn]]:
                if not name_combination[0]:
                    continue
                for seq_len in range(1, len(name_combination) + 1):
                    for i in range(len(name_combination) - seq_len + 1):
                        seq = name_combination[i:i + seq_len]
                        for word_list in [norm_words_sender]:
                            for j in range(len(word_list) - seq_len + 1):
                                wseq = word_list[j:j + seq_len]
                                all_match = True
                                total_dist = 0
                                # Require all words in both sequences to have at least 2 characters
                                if not all(len(w) >= 2 for w in seq) or not all(len(w) >= 2 for w in wseq):
                                    continue
                                for k in range(seq_len):
                                    d = levenshtein_distance(seq[k], wseq[k])
                                    if d > 2:
                                        all_match = False
                                        break
                                    total_dist += d
                                if all_match and (total_dist < best_dist or (total_dist == best_dist and seq_len > best_seq_len)):
                                    best_dist = total_dist
                                    best_seq_len = seq_len
                                    best_match = m["member_id"]
        if best_match:
            matching = [m for m in members if m["member_id"] == best_match and m.get("family_id") in family_set]
            if len(matching) == 1:
                m = matching[0]
                fid = m["family_id"]
                all_members_of_family = sorted(family_members.get(fid, [m["member_id"]]))
                return {"matched": True, "member_ids": all_members_of_family, "family_id": fid, "rule": "R-41"}
    return None


def _find_r42_match(bank_line, members):
    if not bank_line.sender_iban:
        return None
    clean_iban = bank_line.sender_iban.replace(" ", "").upper()
    matching = []
    for m in members:
        member_iban = m.get("iban", "").replace(" ", "").upper()
        if member_iban and member_iban == clean_iban:
            matching.append(m)
    if len(matching) == 1:
        m = matching[0]
        return {"matched": True, "member_ids": [m["member_id"]], "family_id": m.get("family_id"), "rule": "R-42"}
    return None


def _find_r43_match(bank_line, members):
    """R-43 Name matching.
    
    Exactly one member whose normalised "first_name last_name" or "last_name first_name"
    (as of today) has a Levenshtein distance of at most 2 to a sequence of the same
    number of consecutive words in the normalised reference or in the normalised sender.
    """
    norm_ref = normalize_name(bank_line.reference)
    norm_sender = normalize_name(bank_line.sender)
    norm_words_ref = norm_ref.split() if norm_ref else []
    norm_words_sender = norm_sender.split() if norm_sender else []
    
    # R-43 requires at least 2 words in reference OR sender
    # to avoid matching single words like "danke" to "daniel"
    if len(norm_words_ref) < 2 and len(norm_words_sender) < 2:
        return None
    
    # For each member, find the BEST (longest sequence, smallest distance) match
    best = {}  # member_id -> (best_score)
    
    for m in members:
        fn = normalize_name(m.get("first_name", ""))
        ln = normalize_name(m.get("last_name", ""))
        name_parts = [p for p in [fn, ln] if p]
        if not name_parts:
            continue
        
        # Check if sender exactly matches the member's name
        # If so, don't use sender for matching (it's not a "fuzzy" match)
        sender_exact_match = (norm_sender == normalize_name(f"{fn} {ln}") or 
                              norm_sender == normalize_name(f"{ln} {fn}"))
        
        # Try both name orderings
        for name_combination in [[fn, ln], [ln, fn]]:
            non_empty = [p for p in name_combination if p]
            if not non_empty:
                continue
            
            for word_list in [norm_words_ref, norm_words_sender]:
                if not word_list:
                    continue
                # Skip sender if it's an exact match
                if word_list == norm_words_sender and sender_exact_match:
                    continue
                
                for seq_len in range(1, len(non_empty) + 1):
                    for i_seq in range(len(non_empty) - seq_len + 1):
                        seq = non_empty[i_seq:i_seq + seq_len]
                        name_seq = " ".join(seq)
                        for j in range(len(word_list) - seq_len + 1):
                            ref_seq = " ".join(word_list[j:j + seq_len])
                            d = levenshtein_distance(name_seq, ref_seq)
                            if d <= 2:
                                all_long = all(len(w) >= 2 for w in seq)
                                ref_long = all(len(w) >= 2 for w in word_list[j:j + seq_len])
                                if not all_long or not ref_long:
                                    continue
                                mid = m["member_id"]
                                actual_seq_len = len(seq)
                                score = (-actual_seq_len, d)
                                if mid not in best or score < best[mid]:
                                    best[mid] = score
    
    if not best:
        return None
    
    # Find the best score
    best_val = min(best.values())
    best_members = set(mid for mid in best if best[mid] == best_val)
    
    # Check: among members with the best score, only one should have the best sequence length
    best_seq_len = -best_val[0]  # negate to get actual seq_len
    members_with_best_seq = set(mid for mid in best_members 
                                 if -best[mid][0] == best_seq_len)
    
    if len(members_with_best_seq) == 1:
        mid = list(members_with_best_seq)[0]
        matching = [m for m in members if m["member_id"] == mid]
        if len(matching) == 1:
            m = matching[0]
            return {"matched": True, "member_ids": [m["member_id"]], "family_id": m.get("family_id"), "rule": "R-43"}
    return None




def match_payment(bank_line, members, open_items):
    reference = bank_line.reference
    member_ids_in_ref = _extract_member_ids_from_reference(reference)
    if len(member_ids_in_ref) == 1:
        mid = member_ids_in_ref[0]
        member = None
        for m in members:
            if m.get("member_id") == mid:
                member = m
                break
        if member:
            return {"matched": True, "member_ids": [mid], "family_id": member.get("family_id"), "rule": "R-40"}
    if len(member_ids_in_ref) > 1:
        valid_ids = []
        for mid in member_ids_in_ref:
            for m in members:
                if m.get("member_id") == mid:
                    valid_ids.append(mid)
                    break
        if valid_ids:
            return {"matched": True, "member_ids": valid_ids, "family_id": None, "rule": "R-45"}
    r41_result = _find_r41_match(bank_line, members)
    if r41_result:
        return r41_result
    r42_result = _find_r42_match(bank_line, members)
    if r42_result:
        return r42_result
    r43_result = _find_r43_match(bank_line, members)
    if r43_result:
        return r43_result
    return {"matched": False, "member_ids": [], "family_id": None, "rule": None, "reason": "no_match"}


def _sort_open_items_key(oi):
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    return (oi.year, kind_order.get(oi.kind, 99), oi.date)


def _allocate_to_items(bank_line, mid, amount, rule, items, allocations):
    """Allocate amount to a member's open items in R-30 order. Returns allocated amount."""
    allocated = 0.0
    for oi in items:
        if amount <= 0:
            break
        if oi.amount_open > 0:
            pay = min(amount, oi.amount_open)
            pay = round(pay, 2)
            oi.amount_open -= pay
            allocated += pay
            amount -= pay
            allocations.append(Allocation(
                booking_id=bank_line.booking_id,
                date=bank_line.date,
                member_id=mid,
                rule=rule,
                item_year=oi.year,
                item_kind=oi.kind,
                amount=round(pay, 2)
            ))
    return round(allocated, 2)


def allocate_payments(bank_lines, open_items, config, credits_prev, today, year):
    """Allocate bank payments to open items, handling R-46 and R-47.
    
    R-46: Payments pay open items in R-30 order. Family payments pay all
    family members in member_id order. Leftover becomes credit for lowest member_id.
    
    R-47: Credits from credits_prev.csv are used:
    - Before bank lines at date 01-01 of year (first pass)
    - After all bank lines at date today (second pass)
    Credits are never paid out.
    
    Credits from credits_prev are tracked separately and NOT converted to
    OpenItems. They reduce open items but don't become allocatable items themselves.
    """
    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, l.booking_id))
    allocations = []
    unmatched_list = []
    open_items_dict = defaultdict(list)
    for oi in open_items:
        open_items_dict[oi.member_id].append(oi)
    for mid in open_items_dict:
        open_items_dict[mid] = sorted(open_items_dict[mid], key=_sort_open_items_key)

    # R-47 First Pass: Use credits from credits_prev at date 01-01 of year (before bank lines)
    # Track remaining credit per member - do NOT create OpenItems
    credit_balance = {}  # member_id -> remaining credit amount
    for cr in credits_prev:
        mid = cr.get("member_id", "")
        amount = float(cr.get("amount", 0))
        if amount <= 0:
            continue
        remaining = amount
        if mid in open_items_dict:
            for oi in open_items_dict[mid]:
                if remaining <= 0:
                    break
                if oi.amount_open > 0:
                    pay = min(remaining, oi.amount_open)
                    oi.amount_open -= pay
                    remaining -= pay
                    allocations.append(Allocation(
                        booking_id="",
                        date=f"{year}-01-01",
                        member_id=mid,
                        rule="R-47",
                        item_year=oi.year,
                        item_kind=oi.kind,
                        amount=round(pay, 2)
                    ))
        # Track remaining credit - this stays as a credit balance, NOT an OpenItem
        if remaining > 0:
            credit_balance[mid] = credit_balance.get(mid, 0) + remaining

    members = sys.modules["clubadmin.payments"].__dict__.get("_members_for_matching", [])

    for bank_line in sorted_lines:
        if bank_line.amount < 0:
            continue
        if getattr(bank_line, "is_return", False):
            continue
        result = match_payment(bank_line, members, open_items)
        if not result.get("matched", False):
            unmatched_list.append(Unmatched(
                booking_id=bank_line.booking_id,
                date=bank_line.date,
                amount=bank_line.amount,
                sender=bank_line.sender,
                reference=bank_line.reference,
                reason=result.get("reason", "no_match")
            ))
            continue

        rule = result["rule"]
        member_ids = result["member_ids"]
        family_id = result.get("family_id")

        if rule == "R-45":
            remaining_amount = bank_line.amount
            for idx, mid in enumerate(member_ids):
                is_last = (idx == len(member_ids) - 1)
                if mid in open_items_dict:
                    total_open = sum(oi.amount_open for oi in open_items_dict[mid] if oi.amount_open > 0)
                else:
                    total_open = 0
                if is_last:
                    pay = remaining_amount
                elif total_open > 0:
                    pay = min(remaining_amount, total_open)
                else:
                    pay = 0
                if pay > 0 and mid in open_items_dict:
                    pay = _allocate_to_items(bank_line, mid, pay, rule, open_items_dict[mid], allocations)
                    remaining_amount -= pay
            if remaining_amount > 0 and member_ids:
                last_mid = member_ids[-1]
                allocations.append(Allocation(
                    booking_id=bank_line.booking_id,
                    date=bank_line.date,
                    member_id=last_mid,
                    rule=rule,
                    item_year=year,
                    item_kind="credit",
                    amount=round(remaining_amount, 2)
                ))
                credit_balance[last_mid] = credit_balance.get(last_mid, 0) + remaining_amount
        elif rule == "R-41" and family_id:
            # R-46: Family payment - pay all family members in member_id order
            sorted_mids = sorted(member_ids)
            payment_amount = bank_line.amount
            for mid in sorted_mids:
                if mid in open_items_dict:
                    pay = _allocate_to_items(bank_line, mid, payment_amount, rule, open_items_dict[mid], allocations)
                    payment_amount -= pay
            if payment_amount > 0:
                lowest_mid = sorted_mids[0]
                allocations.append(Allocation(
                    booking_id=bank_line.booking_id,
                    date=bank_line.date,
                    member_id=lowest_mid,
                    rule=rule,
                    item_year=year,
                    item_kind="credit",
                    amount=round(payment_amount, 2)
                ))
                credit_balance[lowest_mid] = credit_balance.get(lowest_mid, 0) + payment_amount
        else:
            # R-40, R-42, R-43: single member payment
            mid = member_ids[0]
            had_open_items = mid in open_items_dict and len(open_items_dict[mid]) > 0
            if had_open_items:
                total_open = sum(oi.amount_open for oi in open_items_dict[mid] if oi.amount_open > 0)
                if total_open > 0:
                    pay = _allocate_to_items(bank_line, mid, bank_line.amount, rule, open_items_dict[mid], allocations)
                    bank_line.amount -= pay
            if bank_line.amount > 0:
                # Only create a credit allocation if there were open items that received partial payment.
                # If there were NO open items at all, just add to credit_balance without allocation.
                if had_open_items:
                    # There were open items but payment exceeded them, so leftover is a credit
                    allocations.append(Allocation(
                        booking_id=bank_line.booking_id,
                        date=bank_line.date,
                        member_id=mid,
                        rule=rule,
                        item_year=year,
                        item_kind="credit",
                        amount=round(bank_line.amount, 2)
                    ))
                credit_balance[mid] = credit_balance.get(mid, 0) + bank_line.amount

    # R-47 Second Pass: After all bank lines, use remaining credits at date today
    for cr in credits_prev:
        mid = cr.get("member_id", "")
        amount = float(cr.get("amount", 0))
        if amount <= 0:
            continue
        # Only use credits that have remaining balance (from first pass)
        remaining = credit_balance.get(mid, 0)
        if remaining <= 0:
            continue
        if mid in open_items_dict:
            for oi in open_items_dict[mid]:
                if remaining <= 0:
                    break
                # Skip credit OpenItems - only pay real open items (fee, event, etc.)
                if oi.kind == "credit":
                    continue
                if oi.amount_open > 0:
                    pay = min(remaining, oi.amount_open)
                    oi.amount_open -= pay
                    remaining -= pay
                    allocations.append(Allocation(
                        booking_id="",
                        date=today,
                        member_id=mid,
                        rule="R-47",
                        item_year=oi.year,
                        item_kind=oi.kind,
                        amount=round(pay, 2)
                    ))
        # Update remaining credit balance
        if remaining > 0:
            credit_balance[mid] = remaining
        else:
            credit_balance.pop(mid, None)

    # Build credits list: members with credit > 0
    # Include both remaining credits from credits_prev AND new credits from bank payments
    credits_list = []
    for mid, amount in credit_balance.items():
        if amount > 0:
            credits_list.append(Credit(member_id=mid, amount=round(amount, 2)))
    credits_list.sort(key=lambda c: c.member_id)

    # Build owed list: total open amount per member (excluding credit items)
    owed_list = []
    for mid, items in open_items_dict.items():
        total_open = sum(oi.amount_open for oi in items if oi.amount_open > 0 and oi.kind != "credit")
        if total_open > 0:
            owed_list.append(Owe(member_id=mid, amount=round(total_open, 2)))
    owed_list.sort(key=lambda o: o.member_id)

    return allocations, unmatched_list, credits_list, owed_list


class Owe:
    def __init__(self, member_id, amount):
        self.member_id = member_id
        self.amount = amount


def process_returns(bank_lines, allocations, open_items, unmatched_list, config):
    """R-48: Process returns. A negative bank line or CAMT entry with RvslInd=true
    whose reference contains RETURN followed by a booking_id reverses that payment.
    
    This function:
    1. Filters bank lines to only those with amount < 0 or is_return=True
    2. Extracts the returned booking_id using regex RETURN followed by a booking_id
    3. Validates that the returned booking_id exists in allocations
    4. Tracks which bookings have been returned to avoid duplicates
    5. For known returns: reverses allocations, adds return_fee items
    6. For unknown returns: adds to unmatched_list with reason 'unknown_return'
    
    Returns: (allocations, unmatched_list, open_items)
    """
    booking_allocations = defaultdict(list)
    for alloc in allocations:
        if alloc.rule == "R-48":
            continue  # Skip return allocations
        booking_allocations[alloc.booking_id].append(alloc)

    open_items_lookup = defaultdict(list)
    for oi in open_items:
        open_items_lookup[oi.member_id].append(oi)

    returned_bookings = set()

    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, l.booking_id))

    # Regex pattern to match RETURN followed by a booking_id
    # Handles: RETURN B1, RETURN-B1, RETURNB1, etc.
    return_pattern = re.compile(r'RETURN[-\s]?(\S+)', re.IGNORECASE)

    for bank_line in sorted_lines:
        # Filter: only process lines that are returns (negative amount OR is_return=True)
        if bank_line.amount >= 0 and not getattr(bank_line, "is_return", False):
            continue

        ref = bank_line.reference
        return_match = return_pattern.search(ref)
        if not return_match:
            # No RETURN keyword found - unknown return
            unmatched_list.append(Unmatched(
                booking_id=bank_line.booking_id,
                date=bank_line.date,
                amount=bank_line.amount,
                sender=bank_line.sender,
                reference=bank_line.reference,
                reason="unknown_return"
            ))
            continue

        returned_id = return_match.group(1).upper()

        # Check if the returned booking exists and hasn't been returned yet
        if returned_id not in booking_allocations or returned_id in returned_bookings:
            # Either
            # the booking doesn't exist, was unmatched, or
            # was already returned
            unmatched_list.append(Unmatched(
                booking_id=bank_line.booking_id,
                date=bank_line.date,
                amount=bank_line.amount,
                sender=bank_line.sender,
                reference=bank_line.reference,
                reason="unknown_return"
            ))
            continue

        returned_bookings.add(returned_id)

        original_allocs = booking_allocations[returned_id]

        # Check if the original payment was matched (had allocations)
        is_matched = len(original_allocs) > 0

        if is_matched:
            member_ids = sorted(set(a.member_id for a in original_allocs))
            lowest_mid = member_ids[0]
        else:
            lowest_mid = None

        # Reverse allocations: make items open again
        for alloc in original_allocs:
            for oi in open_items_lookup[alloc.member_id]:
                if oi.year == alloc.item_year and oi.kind == alloc.item_kind:
                    oi.amount_open += alloc.amount
                    break

        # Add return allocations (negative amounts) for each original allocation
        for alloc in original_allocs:
            allocations.append(Allocation(
                booking_id=bank_line.booking_id,
                date=bank_line.date,
                member_id=alloc.member_id,
                rule="R-48",
                item_year=alloc.item_year,
                item_kind=alloc.item_kind,
                amount=-alloc.amount
            ))

        # Add return_fee item only if the original payment was matched (R-48)
        # If the returned payment was unmatched, no fee is added
        if lowest_mid is not None:
            return_fee = config.get("return_fee", 5.0)
            return_date = bank_line.date
            new_oi = OpenItem(
                member_id=lowest_mid,
                year=int(return_date[:4]),
                kind="return_fee",
                date=return_date,
                amount_original=return_fee,
                amount_open=return_fee
            )
            open_items.append(new_oi)
            open_items_lookup[lowest_mid].append(new_oi)

    return allocations, unmatched_list, open_items


_members_for_matching = []

def set_members_for_matching(members):
    global _members_for_matching
    _members_for_matching = members


def _compute_credits_from_allocations(allocations, credits_prev):
    """Compute credits list from allocations and credits_prev.
    
    Credits come from:
    1. credits_prev that weren't fully used (credit_balance remaining)
    2. Bank payments that created credit allocations (item_kind='credit')
       that weren't reversed by returns (R-48)
    
    R-47 allocations from credits_prev reduce open items but don't create
    new credits. Credits from credits_prev that remain after both passes
    are still credits for the member.
    
    R-48 returns reverse original allocations. When a return reverses a credit
    allocation, the credit should be removed. We handle this by summing all
    credit allocations (including R-48 reversals) per member.
    """
    credit_balance = {}
    
    # Track R-47 allocations per member to know how much credit was used
    r47_used = defaultdict(float)  # member_id -> total R-47 amount used
    for alloc in allocations:
        if alloc.rule == "R-47":
            r47_used[alloc.member_id] += alloc.amount
    
    # For each credit_prev, compute remaining = original - used
    for cr in credits_prev:
        mid = cr.get("member_id", "")
        amount = float(cr.get("amount", 0))
        if amount > 0:
            used = r47_used.get(mid, 0)
            remaining = amount - used
            if remaining > 0:
                credit_balance[mid] = credit_balance.get(mid, 0) + remaining
    
    # Track credits from bank payments (item_kind='credit')
    # R-48 allocations have negative amounts and will naturally cancel out
    # reversed credit allocations when summed together
    for alloc in allocations:
        if alloc.rule == "R-47":
            continue  # R-47 allocations are from credits_prev, not new credits
        if alloc.item_kind == "credit":
            mid = alloc.member_id
            credit_balance[mid] = credit_balance.get(mid, 0) + alloc.amount
    
    credits_list = []
    for mid, amount in credit_balance.items():
        if amount > 0:
            credits_list.append(Credit(member_id=mid, amount=round(amount, 2)))
    credits_list.sort(key=lambda c: c.member_id)
    return credits_list


def compute_owed(open_items):
    """Compute owed amounts from open_items."""
    owed_dict = {}
    for oi in open_items:
        if oi.kind != "credit" and oi.amount_open > 0:
            owed_dict[oi.member_id] = owed_dict.get(oi.member_id, 0) + oi.amount_open
    
    owed_list = []
    for mid, amount in owed_dict.items():
        if amount > 0:
            owed_list.append(Owe(member_id=mid, amount=round(amount, 2)))
    owed_list.sort(key=lambda o: o.member_id)
    return owed_list
