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
    previous_row = list(range(len(s2) + 1))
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


def _is_donation(bank_line):
    """R-39: Check if a payment is a donation.

    A received payment (amount > 0) is a donation if its normalised reference
    or normalised sender (R-11) contains the word 'spende' or 'donation'.
    """
    if bank_line.amount <= 0:
        return False
    norm_ref = normalize_name(bank_line.reference)
    norm_sender = normalize_name(bank_line.sender)

    # Check for word 'spende' in normalised reference or sender
    if re.search(r'\bspende\b', norm_ref) or re.search(r'\bspende\b', norm_sender):
        return True
    # Check for word 'donation' in normalised reference or sender
    if re.search(r'\bdonation\b', norm_ref) or re.search(r'\bdonation\b', norm_sender):
        return True
    return False


def _find_r41_match(bank_line, members):
    norm_ref = normalize_name(bank_line.reference)
    norm_sender = normalize_name(bank_line.sender)
    family_keywords = ["familie", "family", "fam"]
    family_members = {}

    def _is_active_on_date(member, date_str):
        if not member.get("left"):
            return True
        return member["left"] > date_str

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
                            m2 = matching_members[0]
                            if _is_active_on_date(m2, bank_line.date):
                                return {"matched": True, "member_ids": [m2["member_id"]], "family_id": m2["family_id"], "rule": "R-41"}
                        if len(matching_members) > 1:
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
                        # If no exact match, try Levenshtein matching
                        if not matching_members:
                            best_fid = None
                            best_count = 0
                            for mm in members:
                                norm_last = normalize_name(mm.get("last_name", ""))
                                if mm.get("family_id") and mm.get("last_name"):
                                    d = levenshtein_distance(last_name_match, norm_last)
                                    if d <= 2:
                                        fid = mm["family_id"]
                                        if fid not in family_members:
                                            family_members[fid] = []
                                        for m2 in members:
                                            if m2.get("family_id") == fid:
                                                if m2["member_id"] not in family_members[fid]:
                                                    family_members[fid].append(m2["member_id"])
                                        if len(family_members[fid]) > best_count:
                                            best_count = len(family_members[fid])
                                            best_fid = fid
                            if best_fid and len(family_members[best_fid]) == 1:
                                m2 = [m for m in members if m["member_id"] == family_members[best_fid][0]][0]
                                if _is_active_on_date(m2, bank_line.date):
                                    return {"matched": True, "member_ids": [m2["member_id"]], "family_id": best_fid, "rule": "R-41"}

    if len(family_members) == 1:
        fid = list(family_members.keys())[0]
        all_members_of_family = sorted(family_members[fid])
        return {"matched": True, "member_ids": all_members_of_family, "family_id": fid, "rule": "R-41"}

    if len(family_members) > 1:
        # Multiple families have the same last name.
        # If more than 2 families, no_match (can't disambiguate)
        if len(family_members) > 2:
            return None
        # Exactly 2 families: try sender name disambiguation
        if norm_sender:
            norm_words_sender = norm_sender.split() if norm_sender else []
            best_score = None
            best_fids = set()
            for m in members:
                if m.get("family_id") not in family_members:
                    continue
                fn = normalize_name(m.get("first_name", ""))
                ln = normalize_name(m.get("last_name", ""))
                for name_combination in [[fn, ln], [ln, fn]]:
                    if not name_combination[0]:
                        continue
                    for seq_len in range(1, len(name_combination) + 1):
                        for i in range(len(name_combination) - seq_len + 1):
                            seq = name_combination[i:i + seq_len]
                            for j in range(len(norm_words_sender) - seq_len + 1):
                                wseq = norm_words_sender[j:j + seq_len]
                                total_dist = 0
                                if not all(len(w) >= 2 for w in seq) or not all(len(w) >= 2 for w in wseq):
                                    continue
                                for k in range(seq_len):
                                    d = levenshtein_distance(seq[k], wseq[k])
                                    if d > 2:
                                        total_dist = 3
                                        break
                                    total_dist += d
                                if total_dist < 3:
                                    actual_seq_len = len(seq)
                                    score = (-actual_seq_len, total_dist)
                                    if best_score is None or score < best_score:
                                        best_score = score
                                        best_fids = {m["family_id"]}  # Reset on new best
                                    elif score == best_score:
                                        best_fids.add(m["family_id"])
            if best_score and len(best_fids) == 1:
                fid = list(best_fids)[0]
                all_members_of_family = sorted(family_members.get(fid, []))
                if all_members_of_family:
                    return {"matched": True, "member_ids": all_members_of_family, "family_id": fid, "rule": "R-41"}
        # Check if IBAN uniquely identifies one family
        if bank_line.sender_iban:
            clean_iban = bank_line.sender_iban.replace(" ", "").upper()
            family_set = set(family_members.keys())
            for m in members:
                member_iban = m.get("iban", "").replace(" ", "").upper()
                if member_iban and member_iban == clean_iban and m.get("family_id") in family_set:
                    fid = m["family_id"]
                    all_members_of_family = sorted(family_members.get(fid, [m["member_id"]]))
                    return {"matched": True, "member_ids": all_members_of_family, "family_id": fid, "rule": "R-41"}
        # Multiple families, no disambiguation possible
        return None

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
    """R-43: Find exactly one member whose name matches a sequence in reference or sender.

    Returns None if no member matches or if more than one member matches.
    """
    norm_ref = normalize_name(bank_line.reference)
    norm_sender = normalize_name(bank_line.sender)
    norm_words_ref = norm_ref.split() if norm_ref else []
    norm_words_sender = norm_sender.split() if norm_sender else []
    family_keywords = ["familie", "family", "fam"]
    for kw in family_keywords:
        if kw in norm_ref:
            return None
    if len(norm_words_ref) < 2 and len(norm_words_sender) < 2:
        return None

    # Find all members that have at least one match with distance <= 2
    # Track each member's best score
    member_scores = {}

    for m in members:
        fn = normalize_name(m.get("first_name", ""))
        ln = normalize_name(m.get("last_name", ""))
        name_parts = [p for p in [fn, ln] if p]
        if not name_parts:
            continue
        member_best_score = None
        for name_combination in [[fn, ln], [ln, fn]]:
            non_empty = [p for p in name_combination if p]
            if len(non_empty) != 2:
                continue
            for word_list in [norm_words_ref, norm_words_sender]:
                if not word_list:
                    continue
                for j in range(len(word_list) - 2 + 1):
                    ref_seq = " ".join(word_list[j:j+2])
                    name_seq = " ".join(non_empty)
                    d = levenshtein_distance(name_seq, ref_seq)
                    if d <= 2:
                        all_long = all(len(w) >= 2 for w in non_empty)
                        ref_long = all(len(w) >= 2 for w in word_list[j:j+2])
                        if not all_long or not ref_long:
                            continue
                        score = (-2, d)
                        if member_best_score is None or score < member_best_score:
                            member_best_score = score
                        break  # Found best match for this word_list
                if member_best_score is not None:
                    break  # Found a match in this word_list
            if member_best_score is not None:
                break  # Found a match in this name_combination
        if member_best_score is not None:
            member_scores[m["member_id"]] = member_best_score

    if not member_scores:
        return None

    # If more than one member matches with distance <= 2, return no_match
    if len(member_scores) != 1:
        return None

    # Exactly one member matches
    mid = list(member_scores.keys())[0]
    m = [m for m in members if m["member_id"] == mid][0]
    return {"matched": True, "member_ids": [m["member_id"]], "family_id": m.get("family_id"), "rule": "R-43"}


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
    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, l.booking_id))
    global _current_donations
    _current_donations.clear()
    allocations = []
    unmatched_list = []
    open_items_dict = defaultdict(list)
    for oi in open_items:
        open_items_dict[oi.member_id].append(oi)
    for mid in open_items_dict:
        open_items_dict[mid] = sorted(open_items_dict[mid], key=_sort_open_items_key)

    credit_balance = {}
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
        if remaining > 0:
            credit_balance[mid] = credit_balance.get(mid, 0) + remaining

    members = sys.modules["clubadmin.payments"].__dict__.get("_members_for_matching", [])

    for bank_line in sorted_lines:
        if bank_line.amount < 0:
            continue
        if getattr(bank_line, "is_return", False):
            continue

        # R-39: Check for donations BEFORE R-40 matching
        if _is_donation(bank_line):
            _current_donations.append({
                "booking_id": bank_line.booking_id,
                "date": bank_line.date,
                "amount": bank_line.amount,
                "sender": bank_line.sender,
            })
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
            mid = member_ids[0]
            expand_to_family = False
            if rule == "R-42" and family_id:
                norm_ref = normalize_name(bank_line.reference)
                family_keywords = ["familie", "family", "fam"]
                if any(kw in norm_ref for kw in family_keywords):
                    expand_to_family = True
                    family_members = [m for m in members if m.get("family_id") == family_id]
                    if family_members:
                        has_open = any(m["member_id"] in open_items_dict for m in family_members)
                        if has_open:
                            all_family_mids = sorted([m["member_id"] for m in family_members])
                            remaining_amount = bank_line.amount
                            for family_mid in all_family_mids:
                                if family_mid in open_items_dict:
                                    pay = _allocate_to_items(bank_line, family_mid, remaining_amount, "R-41", open_items_dict[family_mid], allocations)
                                    remaining_amount -= pay
                            if remaining_amount > 0:
                                allocations.append(Allocation(
                                    booking_id=bank_line.booking_id,
                                    date=bank_line.date,
                                    member_id=all_family_mids[0],
                                    rule=rule,
                                    item_year=year,
                                    item_kind="credit",
                                    amount=round(remaining_amount, 2)
                                ))
                                credit_balance[all_family_mids[0]] = credit_balance.get(all_family_mids[0], 0) + remaining_amount
                            continue
            had_open_items = mid in open_items_dict and len(open_items_dict[mid]) > 0
            if had_open_items:
                total_open = sum(oi.amount_open for oi in open_items_dict[mid] if oi.amount_open > 0)
                if total_open > 0:
                    pay = _allocate_to_items(bank_line, mid, bank_line.amount, rule, open_items_dict[mid], allocations)
                    bank_line.amount -= pay
            if bank_line.amount > 0:
                if had_open_items:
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

    for cr in credits_prev:
        mid = cr.get("member_id", "")
        amount = float(cr.get("amount", 0))
        if amount <= 0:
            continue
        remaining = credit_balance.get(mid, 0)
        if remaining <= 0:
            continue
        if mid in open_items_dict:
            for oi in open_items_dict[mid]:
                if remaining <= 0:
                    break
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
        if remaining > 0:
            credit_balance[mid] = remaining
        else:
            credit_balance.pop(mid, None)

    credits_list = []
    for mid, amount in credit_balance.items():
        if amount > 0:
            credits_list.append(Credit(member_id=mid, amount=round(amount, 2)))
    credits_list.sort(key=lambda c: c.member_id)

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


def _get_donations():
    """R-39, F-25: Get donations detected during allocate_payments."""
    return list(_current_donations)


def process_returns(bank_lines, allocations, open_items, unmatched_list, config):
    """R-48: Process returns - undo allocations of returned payments.

    For each known return, undo the allocations of the returned payment:
    1. Find the corresponding open items and restore their amount_open
    2. Remove credit allocations created by the returned payment
    3. Track which members received credit from the returned payment

    The key fix is to match open items by member_id AND (year, kind) uniquely,
    not just by (year, kind) which may match multiple items.
    """
    booking_allocations = defaultdict(list)
    for alloc in allocations:
        if alloc.rule == "R-48":
            continue
        booking_allocations[alloc.booking_id].append(alloc)

    known_booking_ids = set()
    for bank_line in bank_lines:
        known_booking_ids.add(bank_line.booking_id)

    # Build open items lookup by member_id
    open_items_lookup = defaultdict(list)
    for oi in open_items:
        open_items_lookup[oi.member_id].append(oi)

    returned_bookings = set()

    sorted_lines = sorted(bank_lines, key=lambda l: (l.date, l.booking_id))

    return_pattern = re.compile(r'RETURN[-\s]?([A-Za-z0-9]+)', re.IGNORECASE)

    for bank_line in sorted_lines:
        if bank_line.amount >= 0 and not getattr(bank_line, "is_return", False):
            continue

        ref = bank_line.reference
        return_match = return_pattern.search(ref)
        if not return_match:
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

        if returned_id not in known_booking_ids or returned_id in returned_bookings:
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

        original_allocs = booking_allocations.get(returned_id, [])
        is_matched = len(original_allocs) > 0

        if is_matched:
            member_ids = sorted(set(a.member_id for a in original_allocs))
            lowest_mid = member_ids[0]
        else:
            lowest_mid = None

        # For each allocation of the returned booking, find the corresponding
        # open item for that specific member and restore amount_open
        # Key fix: match by member_id AND (year, kind), not just (year, kind)
        restored_members = set()
        for alloc in original_allocs:
            mid = alloc.member_id
            if mid in open_items_lookup:
                for oi in open_items_lookup[mid]:
                    if oi.year == alloc.item_year and oi.kind == alloc.item_kind:
                        oi.amount_open += alloc.amount
                        restored_members.add(mid)
                        break

        # Remove credit allocations created by the returned payment
        # Track which members received credit
        credit_members = set()
        new_allocs = []
        for alloc in allocations:
            if alloc.rule == "R-48":
                continue
            if alloc.booking_id == returned_id:
                if alloc.item_kind == "credit":
                    credit_members.add(alloc.member_id)
                # Skip this allocation (it's being undone)
                continue
            new_allocs.append(alloc)
        allocations.clear()
        allocations.extend(new_allocs)

        # Add return allocations (R-48) for each original allocation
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

        # If the returned payment was matched, add a return_fee item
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
_current_donations = []

def set_members_for_matching(members):
    global _members_for_matching
    _members_for_matching = members


def _compute_credits_from_allocations(allocations, credits_prev):
    credit_balance = {}
    r47_used = defaultdict(float)
    for alloc in allocations:
        if alloc.rule == "R-47":
            r47_used[alloc.member_id] += alloc.amount
    for cr in credits_prev:
        mid = cr.get("member_id", "")
        amount = float(cr.get("amount", 0))
        if amount > 0:
            used = r47_used.get(mid, 0)
            remaining = amount - used
            if remaining > 0:
                credit_balance[mid] = credit_balance.get(mid, 0) + remaining
    for alloc in allocations:
        if alloc.rule == "R-47":
            continue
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
